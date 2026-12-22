from django.db import migrations

# Les trois vidéos hébergées sur le site sont désormais publiées sur la chaîne YouTube
# de Brand Stage Africa : on renseigne leur lien (le fichier MP4 est retiré de static/video/,
# l'image .jpg reste et sert d'affiche avant le clic).
CHAINE = "Brandstage Africa"
LIENS = {
    "niaguis-intervention-1er-adjoint": "v4O9CZeQ0TA",
    "reportage-journee-2026-12-08": "vbneXtP1VUs",
    "enampor-atelier-temoignages": "KCqQwUcrvhI",
}

# Nouvelle vidéo : séance du 21/12 de la formation Niaguis – Coubalan (titre identique sur YouTube)
SLUG_FORMATION = "niaguis-coubalan-sante-travail-2026-12-21"
NOUVELLE = {
    "youtube": "oNpFwkgjXZM", "source": CHAINE, "ordre": 10,
    "titre_fr": "Les sources du droit de la santé et de la sécurité au travail",
    "titre_es": "Las fuentes del derecho de la seguridad y la salud en el trabajo",
}


def passer_sur_youtube(apps, schema_editor):
    Video = apps.get_model("site_bsa", "VideoCompteRendu")
    for fichier, ident in LIENS.items():
        Video.objects.filter(fichier=fichier, youtube="").update(youtube=ident, source=CHAINE)
    cr = apps.get_model("site_bsa", "CompteRendu").objects.filter(slug=SLUG_FORMATION).first()
    if cr:
        Video.objects.get_or_create(compte_rendu=cr, youtube=NOUVELLE["youtube"],
                                    defaults={k: v for k, v in NOUVELLE.items() if k != "youtube"})


def revenir(apps, schema_editor):
    Video = apps.get_model("site_bsa", "VideoCompteRendu")
    for fichier, ident in LIENS.items():
        Video.objects.filter(fichier=fichier, youtube=ident).update(youtube="", source="")
    Video.objects.filter(compte_rendu__slug=SLUG_FORMATION, youtube=NOUVELLE["youtube"]).delete()


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0038_cr_sante_travail_photos_participants")]
    operations = [migrations.RunPython(passer_sur_youtube, revenir)]
