from django.db import migrations

DESCRIPTIONS = {
    "accueil": (
        1,
        "Formation, emploi et droits des jeunes de Niaguis, Coubalan et Ziguinchor. Projet PyD cofinancé par l'AECID.",
        "Formación, empleo y derechos de los jóvenes de Niaguis, Coubalan y Ziguinchor. Proyecto de PyD cofinanciado por la AECID.",
    ),
    "projet": (
        2,
        "Les quatre résultats attendus du projet d'inclusion socioéconomique des jeunes ruraux de Ziguinchor.",
        "Los cuatro resultados esperados del proyecto de inclusión socioeconómica de los jóvenes rurales de Ziguinchor.",
    ),
}


def remplir(apps, schema_editor):
    Page = apps.get_model("site_bsa", "Page")
    for slug, (ordre, fr, es) in DESCRIPTIONS.items():
        Page.objects.filter(slug=slug, description_fr="").update(description_fr=fr, ordre=ordre)
        Page.objects.filter(slug=slug, description_es="").update(description_es=es)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0003_pages_meta_formations")]
    operations = [migrations.RunPython(remplir, migrations.RunPython.noop)]
