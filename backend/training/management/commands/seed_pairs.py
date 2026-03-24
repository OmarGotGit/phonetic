from django.core.management.base import BaseCommand

from training.models import MinimalPair

PAIRS = [
    ("Park", "Bark"),
    ("Paar", "Bar"),
    ("Pass", "Bass"),
    ("Pein", "Bein"),
    ("Pall", "Ball"),
    ("Pracht", "Bracht"),
    ("Preis", "Breis"),
    ("Prise", "Brise"),
    ("packen", "backen"),
    ("Puppe", "Buppe"),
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
