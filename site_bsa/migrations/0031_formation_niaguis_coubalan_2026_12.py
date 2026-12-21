import datetime

from django.db import migrations

TITRE_FR = "Formation aux compétences professionnelles et aux mécanismes de santé au travail"
DEBUT = datetime.date(2026, 12, 17)


def ajouter(apps, schema_editor):
    Formation = apps.get_model("site_bsa", "Formation")
    # Si l'équipe l'a déjà saisie dans l'admin, on garde sa version (même en double).
    if Formation.objects.filter(titre_fr=TITRE_FR, date_debut=DEBUT).exists():
        return
    Formation.objects.create(
        titre_fr=TITRE_FR, date_debut=DEBUT,
        titre_es="Formación en competencias profesionales y en mecanismos de salud laboral",
        date_fin=datetime.date(2026, 12, 24),
        lieu="Niaguis – Coubalan",
        commune="Autre",
        publiee=True)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0030_videos_youtube_enampor_vbg")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
