from django.db import migrations

SLUG = "enampor-production-durable-2026-12-11"
VIDEOS = [
    {"youtube": "jwPMOsdcpcE", "source": "Wack News Women", "ordre": 20,
     "titre_fr": "Lutte contre les VBG à Enampore : des comités communautaires pour protéger et alerter",
     "titre_es": "Lucha contra la VBG en Enampore: comités comunitarios para proteger y alertar"},
    {"youtube": "CwUAauyLzUs", "source": "casa24 tv", "ordre": 21,
     "titre_fr": "Enampore : des comités communautaires contre les VBG",
     "titre_es": "Enampore: comités comunitarios contra la VBG"},
]


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    VideoCompteRendu = apps.get_model("site_bsa", "VideoCompteRendu")
    cr = CompteRendu.objects.filter(slug=SLUG).first()
    if cr:
        for v in VIDEOS:
            VideoCompteRendu.objects.get_or_create(
                compte_rendu=cr, youtube=v["youtube"],
                defaults={k: val for k, val in v.items() if k != "youtube"})


def retirer(apps, schema_editor):
    apps.get_model("site_bsa", "VideoCompteRendu").objects.filter(
        compte_rendu__slug=SLUG, youtube__in=[v["youtube"] for v in VIDEOS]).delete()


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0029_video_youtube")]
    operations = [migrations.RunPython(ajouter, retirer)]
