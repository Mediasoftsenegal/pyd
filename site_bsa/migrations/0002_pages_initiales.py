from django.db import migrations

ACCUEIL_FR = ("Ce projet vise à lever les obstacles d'accès des jeunes des communes rurales de "
              "Niaguis, Coubalan et Ziguinchor aux droits socioéconomiques.\n\n"
              "Il est cofinancé par l'Agence espagnole de coopération internationale pour le "
              "développement (AECID) et mis en œuvre par Paz y Desarrollo, le COSEF et l'ANCAR.")
ACCUEIL_ES = ("Este proyecto busca eliminar los obstáculos que impiden a los jóvenes de las comunas "
              "rurales de Niaguis, Coubalan y Ziguinchor acceder a sus derechos socioeconómicos.\n\n"
              "Está cofinanciado por la Agencia Española de Cooperación Internacional para el "
              "Desarrollo (AECID) y ejecutado por Paz y Desarrollo, el COSEF y la ANCAR.")

PROJET_FR = ("Résultat 1 : les jeunes en formation technique et humaine définissent des projets de vie "
             "dans leur territoire.\n"
             "Résultat 2 : les jeunes dirigent des entreprises durables et des initiatives d'inclusion professionnelle.\n"
             "Résultat 3 : les jeunes conscients de leurs droits favorisent une gouvernance inclusive et durable.\n"
             "Résultat 4 : une alliance pour la mise en œuvre et la diffusion selon des critères d'inclusion, "
             "d'égalité et de durabilité.")
PROJET_ES = ("Resultado 1: los jóvenes en formación técnica y humana definen proyectos de vida en su territorio.\n"
             "Resultado 2: los jóvenes dirigen empresas sostenibles e iniciativas de inclusión profesional.\n"
             "Resultado 3: los jóvenes conscientes de sus derechos impulsan una gobernanza inclusiva y sostenible.\n"
             "Resultado 4: una alianza para la ejecución y la difusión con criterios de inclusión, igualdad "
             "y sostenibilidad.")


def seed(apps, schema_editor):
    Page = apps.get_model("site_bsa", "Page")
    Page.objects.get_or_create(slug="accueil", defaults={
        "titre_fr": "Inclusion socioéconomique des jeunes ruraux de Ziguinchor",
        "titre_es": "Inclusión socioeconómica de los jóvenes rurales de Ziguinchor",
        "contenu_fr": ACCUEIL_FR, "contenu_es": ACCUEIL_ES,
    })
    Page.objects.get_or_create(slug="projet", defaults={
        "titre_fr": "Le projet et ses résultats",
        "titre_es": "El proyecto y sus resultados",
        "contenu_fr": PROJET_FR, "contenu_es": PROJET_ES,
    })


def unseed(apps, schema_editor):
    apps.get_model("site_bsa", "Page").objects.filter(slug__in=["accueil", "projet"]).delete()


class Migration(migrations.Migration):

    dependencies = [("site_bsa", "0001_initial")]

    operations = [migrations.RunPython(seed, unseed)]
