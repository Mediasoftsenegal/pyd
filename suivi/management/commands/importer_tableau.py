from django.core.management.base import BaseCommand, CommandError

from suivi.importer import ClasseurInvalide, importer_classeur


class Command(BaseCommand):
    help = "Importe le tableau de bord Excel (Tableau_de_bord_BSA_AECID.xlsx) dans la base."

    def add_arguments(self, parser):
        parser.add_argument("fichier", help="Chemin du fichier .xlsx")

    def handle(self, *args, **options):
        try:
            with open(options["fichier"], "rb") as f:
                resume = importer_classeur(f)
        except FileNotFoundError:
            raise CommandError(f"Fichier introuvable : {options['fichier']}")
        except ClasseurInvalide as e:
            raise CommandError(str(e))
        self.stdout.write(self.style.SUCCESS(f"Import terminé : {resume}"))
