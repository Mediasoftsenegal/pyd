from django.db import migrations

SLUG = "enampor-production-durable-2026-12-11"
FICHIER = "enampor-atelier-temoignages"
TITRE_FR = "Atelier sur la production durable à Enampor : témoignages"


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    VideoCompteRendu = apps.get_model("site_bsa", "VideoCompteRendu")
    cr = CompteRendu.objects.filter(slug=SLUG).first()
    if cr:
        VideoCompteRendu.objects.get_or_create(compte_rendu=cr, fichier=FICHIER, defaults={
            "titre_fr": TITRE_FR,
            "titre_es": "Taller sobre producción sostenible en Enampor: testimonios",
            "duree": "2 min 09",
        })


def retirer(apps, schema_editor):
    apps.get_model("site_bsa", "VideoCompteRendu").objects.filter(
        compte_rendu__slug=SLUG, fichier=FICHIER, titre_fr=TITRE_FR).delete()


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0027_video_reportage_2026_12_08")]
    operations = [migrations.RunPython(ajouter, retirer)]
