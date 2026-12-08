from django.db import migrations

PHOTOS = [
    ("niaguis-salle-reunion", "Les participants autour de la table", "Los participantes alrededor de la mesa"),
    ("niaguis-presentation", "Présentation en séance", "Presentación en la sesión"),
    ("niaguis-parcours-resultat", "Présentation du parcours du Résultat 3", "Presentación del recorrido del Resultado 3"),
]


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr = CompteRendu.objects.filter(slug="niaguis-2026-12-05").first()
    if not cr:
        return
    for i, (f, fr, es) in enumerate(PHOTOS):
        Photo.objects.get_or_create(compte_rendu=cr, fichier=f,
                                    defaults={"legende_fr": fr, "legende_es": es, "ordre": 100 + i * 10})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0009_coubalan_theme")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
