from django.core.management.base import BaseCommand

from catalog import search


class Command(BaseCommand):
    help = "Rebuild the Elasticsearch products index from the database."

    def handle(self, *args, **options):
        if not search.get_client():
            self.stderr.write("Elasticsearch is not reachable. Check ELASTICSEARCH_URL.")
            return
        self.stdout.write(self.style.SUCCESS(f"Indexed {search.reindex_all()} products."))
