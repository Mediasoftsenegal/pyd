from django.db import migrations

PHOTOS = [
    ("fanda-cfp-panneau", "Le centre de formation professionnelle de Fanda", "El centro de formación profesional de Fanda", 5),
    ("fanda-cfp-echange", "Séance d'échange au CFP", "Sesión de intercambio en el CFP", 70),
    ("fanda-cfp-echange-2", "Séance d'échange avec l'équipe du centre", "Sesión de intercambio con el equipo del centro", 80),
    ("fanda-cfp-papayers", "Papayers du centre (filière horticulture)", "Papayos del centro (rama de horticultura)", 90),
]


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr = CompteRendu.objects.filter(slug="fanda-cfp-2026-12-08").first()
    if cr:
        for f, fr, es, o in PHOTOS:
            Photo.objects.get_or_create(compte_rendu=cr, fichier=f,
                                        defaults={"legende_fr": fr, "legende_es": es, "ordre": o})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0015_fanda_photo_coiffure")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
