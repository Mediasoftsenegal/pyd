from django.db import migrations

SLUG = "niaguis-coubalan-sante-travail-2026-12-21"
# (fichier, légende FR, légende ES, ordre)
PHOTOS = [
    ("formation-niaguis-coubalan-participantes", "Les participantes suivent la séance, documents de formation en main",
     "Las participantes siguen la sesión con los documentos de formación", 30),
    ("formation-niaguis-coubalan-jeunes-table", "Des jeunes participants attentifs à la présentation",
     "Jóvenes participantes atentos a la presentación", 40),
    ("formation-niaguis-coubalan-ecoute", "Participantes et participants à l'écoute, carnet de notes sur les genoux",
     "Participantes atentos, con su cuaderno de notas", 50),
]


def ajouter(apps, schema_editor):
    cr = apps.get_model("site_bsa", "CompteRendu").objects.filter(slug=SLUG).first()
    if cr:
        Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
        for f, fr, es, ordre in PHOTOS:
            Photo.objects.get_or_create(compte_rendu=cr, fichier=f, defaults={
                "legende_fr": fr, "legende_es": es, "ordre": ordre, "carrousel": False})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0037_cr_formation_sante_travail_2026_12_21")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop, atomic=True)]
