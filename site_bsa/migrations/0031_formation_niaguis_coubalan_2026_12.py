import datetime

from django.db import migrations

TITRE_FR = "Formation aux compétences professionnelles et aux mécanismes de santé au travail"
DEBUT = datetime.date(2026, 12, 17)


def ajouter(apps, schema_editor):
    Formation = apps.get_model("site_bsa", "Formation")
    Formation.objects.get_or_create(
        titre_fr=TITRE_FR, date_debut=DEBUT,
        defaults={
            "titre_es": "Formación en competencias profesionales y en mecanismos de salud laboral",
            "date_fin": datetime.date(2026, 12, 24),
            "lieu": "Niaguis – Coubalan",
            "commune": "Autre",
            "publiee": True,
        })


def retirer(apps, schema_editor):
    apps.get_model("site_bsa", "Formation").objects.filter(titre_fr=TITRE_FR, date_debut=DEBUT).delete()


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0030_videos_youtube_enampor_vbg")]
    operations = [migrations.RunPython(ajouter, retirer)]
