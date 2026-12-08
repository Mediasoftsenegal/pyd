import datetime

from django.db import migrations

FICHIERS = ["niaguis-salle-reunion", "niaguis-presentation", "niaguis-parcours-resultat"]


def deplacer(apps, schema_editor):
    """Les 3 photos ajoutées par erreur au compte rendu du 05/12 appartiennent à l'activité du 08/12.
    Le compte rendu du 08/12 est créé non publié : lieu et thème à compléter dans l'admin."""
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr, _ = CompteRendu.objects.get_or_create(slug="activite-2026-12-08", defaults={
        "date": datetime.date(2026, 12, 8), "commune": "Autre", "publie": False,
        "titre_fr": "Atelier du 8 décembre 2026", "titre_es": "Taller del 8 de diciembre de 2026",
        "resume_fr": "Le 8 décembre 2026, les participants se sont réunis en salle pour un atelier du projet, "
                     "avec une présentation du parcours du Résultat 3.",
        "resume_es": "El 8 de diciembre de 2026, los participantes se reunieron en sala para un taller del proyecto, "
                     "con una presentación del recorrido del Resultado 3.",
    })
    for i, f in enumerate(FICHIERS):
        Photo.objects.filter(fichier=f).update(compte_rendu=cr, ordre=(i + 1) * 10)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0010_photos_niaguis_atelier")]
    operations = [migrations.RunPython(deplacer, migrations.RunPython.noop)]
