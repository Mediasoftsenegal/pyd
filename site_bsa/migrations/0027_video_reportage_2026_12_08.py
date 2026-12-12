from django.db import migrations


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    VideoCompteRendu = apps.get_model("site_bsa", "VideoCompteRendu")
    cr = CompteRendu.objects.filter(slug="niaguis-rencontre-2026-12-08").first()
    if cr:
        VideoCompteRendu.objects.get_or_create(compte_rendu=cr, fichier="reportage-journee-2026-12-08", defaults={
            "titre_fr": "Reportage de la journée du 8 décembre : Niaguis et CFP de Fanda",
            "titre_es": "Reportaje de la jornada del 8 de diciembre: Niaguis y el CFP de Fanda",
            "duree": "5 min 10",
            "ordre": 5,
        })


def retirer(apps, schema_editor):
    # Ne retire que la ligne ajoutée ici : ce fichier, sur ce compte rendu, avec le titre d'origine
    apps.get_model("site_bsa", "VideoCompteRendu").objects.filter(
        compte_rendu__slug="niaguis-rencontre-2026-12-08", fichier="reportage-journee-2026-12-08",
        titre_fr="Reportage de la journée du 8 décembre : Niaguis et CFP de Fanda").delete()


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0026_enampor_conclusion")]
    operations = [migrations.RunPython(ajouter, retirer)]
