"""
Download pronunciation audio (.ogg) for all seeded nouns via Wikimedia Commons API.

Uses the official MediaWiki API (no scraping, no robots.txt issues):
  commons.wikimedia.org/w/api.php?action=query&prop=imageinfo

Resolves File:De-{Word}.ogg in batches of 50, then downloads each OGG.
Files are saved as {word}.ogg (lowercase) into media/audio/cases/.
"""

import random
import time
from pathlib import Path

import requests
from django.conf import settings
from django.core.management.base import BaseCommand

from cases.models import Noun

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "PhoneticTrainer/1.0 (educational; omar@phonetic-trainer)"}
BATCH_SIZE = 50
DELAY_MIN = 4
DELAY_MAX = 8
MAX_RETRIES = 3
RETRY_WAIT = 30


class Command(BaseCommand):
    help = "Download pronunciation audio from Wikimedia Commons for all nouns."

    def add_arguments(self, parser):
        parser.add_argument(
            "--out",
            type=str,
            default=str(Path(settings.BASE_DIR) / "media" / "audio" / "cases"),
            help="Output directory for audio files.",
        )
        parser.add_argument(
            "--overwrite",
            action="store_true",
            help="Re-download files that already exist.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show which files would be downloaded without downloading.",
        )

    def handle(self, *args, **options):
        out_dir = Path(options["out"])
        out_dir.mkdir(parents=True, exist_ok=True)
        overwrite = options["overwrite"]
        dry_run = options["dry_run"]

        nouns = list(Noun.objects.values_list("word", flat=True).order_by("word"))
        if not nouns:
            self.stderr.write(self.style.ERROR("No nouns in DB. Run seed_nouns first."))
            return

        # Filter out already-downloaded words
        if not overwrite:
            to_download = [w for w in nouns if not (out_dir / f"{w.lower()}.ogg").exists()]
            skipped = len(nouns) - len(to_download)
        else:
            to_download = nouns
            skipped = 0

        self.stdout.write(
            f"Downloading audio for {len(to_download)} nouns -> {out_dir}"
            f" ({skipped} already exist)"
        )

        if not to_download:
            return

        # Step 1: Resolve all download URLs via API in batches
        self.stdout.write("Resolving URLs via Wikimedia Commons API...")
        session = requests.Session()
        session.headers.update(HEADERS)

        url_map = {}  # word -> download URL
        for i in range(0, len(to_download), BATCH_SIZE):
            batch = to_download[i : i + BATCH_SIZE]
            titles = "|".join(f"File:De-{w}.ogg" for w in batch)
            resp = session.get(
                COMMONS_API,
                params={
                    "action": "query",
                    "titles": titles,
                    "prop": "imageinfo",
                    "iiprop": "url",
                    "format": "json",
                },
                timeout=30,
            )
            resp.raise_for_status()
            pages = resp.json().get("query", {}).get("pages", {})
            for page in pages.values():
                if "missing" in page:
                    continue
                title = page["title"]  # "File:De-Tisch.ogg"
                word = title.removeprefix("File:De-").removesuffix(".ogg")
                info = page.get("imageinfo", [{}])[0]
                if url := info.get("url"):
                    url_map[word] = url

            time.sleep(1)

        self.stdout.write(f"  Found {len(url_map)}/{len(to_download)} audio files")

        # Step 2: Download each file
        downloaded, missing = 0, []
        for word in to_download:
            url = url_map.get(word)
            if not url:
                missing.append(word)
                self.stdout.write(self.style.WARNING(f"  MISS {word}"))
                continue

            dest = out_dir / f"{word.lower()}.ogg"

            if dry_run:
                self.stdout.write(f"  DRY {word}: {url}")
                downloaded += 1
                continue

            ok = False
            for attempt in range(MAX_RETRIES):
                try:
                    resp = session.get(url, timeout=30, stream=True)
                    if resp.status_code == 429:
                        wait = RETRY_WAIT * (attempt + 1)
                        self.stdout.write(f"  429 {word} - waiting {wait}s (attempt {attempt + 1}/{MAX_RETRIES})...")
                        time.sleep(wait)
                        continue
                    resp.raise_for_status()
                    with open(dest, "wb") as f:
                        for chunk in resp.iter_content(8192):
                            f.write(chunk)
                    downloaded += 1
                    self.stdout.write(self.style.SUCCESS(f"  OK {word} -> {dest.name}"))
                    ok = True
                    break
                except Exception as exc:
                    if attempt < MAX_RETRIES - 1:
                        wait = RETRY_WAIT * (attempt + 1)
                        self.stdout.write(f"  ERR {word} - waiting {wait}s...")
                        time.sleep(wait)
                    else:
                        missing.append(word)
                        self.stdout.write(self.style.WARNING(f"  FAIL {word}: {exc}"))
            if not ok and word not in missing:
                missing.append(word)

            time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {downloaded} downloaded, {skipped} skipped, {len(missing)} missing."
            )
        )
        if missing:
            self.stdout.write(self.style.WARNING(f"Missing: {', '.join(missing)}"))
