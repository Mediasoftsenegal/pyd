import datetime

from django.db import migrations

TITRE_FR = "Formation aux compétences professionnelles et aux mécanismes de santé au travail"


def ajouter(apps, schema_editor):
    apps.get_model("site_bsa", "Formation").objects.filter(
        titre_fr=TITRE_FR, date_debut=datetime.date(2026, 12, 17), photo="",
    ).update(photo="formation-niaguis-coubalan-salle")


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0032_formation_photo")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
