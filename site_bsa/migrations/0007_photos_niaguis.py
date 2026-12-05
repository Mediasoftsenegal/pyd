from django.db import migrations

PHOTOS = [
    ("niaguis-animation", "Animation de la séance", "Animación de la sesión"),
    ("niaguis-ecoute", "À l'écoute des échanges", "Escuchando los intercambios"),
    ("niaguis-travail-ecrit", "Travail en petit groupe", "Trabajo en pequeño grupo"),
    ("niaguis-participantes", "Participantes de la séance", "Participantes de la sesión"),
    ("niaguis-jeunes", "Les jeunes de Niaguis", "Los jóvenes de Niaguis"),
]


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr = CompteRendu.objects.filter(slug="niaguis-2026-12-05").first()
    if not cr:
        return
    for i, (f, fr, es) in enumerate(PHOTOS):
        Photo.objects.get_or_create(compte_rendu=cr, fichier=f,
                                    defaults={"legende_fr": fr, "legende_es": es, "ordre": 40 + i * 10})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0006_comptes_rendus_initiaux")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
