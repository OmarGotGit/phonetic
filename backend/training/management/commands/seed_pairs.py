from django.core.management.base import BaseCommand

from training.models import MinimalPair

# /p/ vs /b/ minimal pairs for perception training.
# word_a always carries /p/, word_b carries /b/.
# At least one side is a real German word; the other follows
# German phonotactics so TTS produces a natural contrast.

PAIRS = [
    # === Word-initial /p/ vs /b/ (10) ===
    ("Park", "Bark"),
    ("Paar", "Bar"),
    ("Pass", "Bass"),
    ("Pein", "Bein"),
    ("Pier", "Bier"),
    ("Pest", "Best"),
    ("Pall", "Ball"),
    ("Prise", "Brise"),
    ("Platt", "Blatt"),
    ("Praun", "Braun"),
    # === Intervocalic /p/ vs /b/ (15) ===
    ("Lippe", "Libbe"),
    ("Kappe", "Kabbe"),
    ("Rippe", "Ribbe"),
    ("Suppe", "Subbe"),
    ("Mappe", "Mabbe"),
    ("Knappe", "Knabbe"),
    ("Kuppe", "Kubbe"),
    ("Sippe", "Sibbe"),
    ("Kippen", "Kibben"),
    ("Tippen", "Tibben"),
    ("Raupen", "Rauben"),
    ("Kneipen", "Kneiben"),
    ("Stoppen", "Stobben"),
    ("Klappen", "Klabben"),
    ("Schuppen", "Schubben"),
    # === Post-nasal: /mp/ vs /mb/ (10) ===
    ("Lampe", "Lambe"),
    ("Rampe", "Rambe"),
    ("Pumpe", "Pumbe"),
    ("Stumpen", "Stumben"),
    ("Kampe", "Kambe"),
    ("Stampen", "Stamben"),
    ("Klempen", "Klemben"),
    ("Schimper", "Schimber"),
    ("Hamper", "Hamber"),
    ("Dumpf", "Dumbf"),
    # === Post-liquid: /rp/ vs /rb/ and /lp/ vs /lb/ (10) ===
    ("Harpe", "Harbe"),
    ("Karpen", "Karben"),
    ("Werpen", "Werben"),
    ("Scherpe", "Scherbe"),
    ("Korpen", "Korben"),
    ("Welpe", "Welbe"),
    ("Talpen", "Talben"),
    ("Kalpe", "Kalbe"),
    ("Schmelpen", "Schmelben"),
    ("Gulpen", "Gulben"),
    # === Post-sibilant: /sp/ vs /sb/ (5) ===
    ("Wespe", "Wesbe"),
    ("Kasper", "Kasber"),
    ("Raspel", "Rasbel"),
    ("Knisper", "Knisber"),
    ("Lispen", "Lisben"),
]


class Command(BaseCommand):
    help = "Seed the database with /p/ vs /b/ minimal pairs."

    def handle(self, *args, **options):
        created = 0
        for word_a, word_b in PAIRS:
            _, was_created = MinimalPair.objects.get_or_create(
                word_a=word_a, word_b=word_b,
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new minimal pairs ({MinimalPair.objects.count()} total)."))
