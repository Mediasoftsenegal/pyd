from django.db import migrations


def maj(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    CompteRendu.objects.filter(slug="niaguis-rencontre-2026-12-08", titre_fr__endswith="Directrice de PyD").update(
        titre_fr="Rencontre entre les ASC, la mairie de Niaguis et la Directrice du P&D",
        titre_es="Encuentro entre las ASC, el ayuntamiento de Niaguis y la Directora de P&D",
    )


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0018_ordre_comptes_rendus")]
    operations = [migrations.RunPython(maj, migrations.RunPython.noop)]
