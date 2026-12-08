from django.db import migrations


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr = CompteRendu.objects.filter(slug="fanda-cfp-2026-12-08").first()
    if cr:
        Photo.objects.get_or_create(compte_rendu=cr, fichier="fanda-cfp-coiffure", defaults={
            "legende_fr": "Visite de la salle de coiffure", "legende_es": "Visita al aula de peluquería", "ordre": 60})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0014_fanda_visite_complete")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
