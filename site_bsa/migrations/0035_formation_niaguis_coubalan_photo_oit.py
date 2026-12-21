import datetime

from django.db import migrations

TITRE_FR = "Formation aux compétences professionnelles et aux mécanismes de santé au travail"
NOM = "formation-niaguis-coubalan-oit"


def ajouter(apps, schema_editor):
    for f in apps.get_model("site_bsa", "Formation").objects.filter(
            titre_fr=TITRE_FR, date_debut=datetime.date(2026, 12, 17)):
        noms = [n.strip() for n in f.photo.split(",") if n.strip()]
        if NOM not in noms:
            f.photo = ",".join(noms + [NOM])
            f.save(update_fields=["photo"])


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0034_alter_formation_photo")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
