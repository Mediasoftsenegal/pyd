import datetime

from django.db import migrations

SLUG = "niaguis-coubalan-sante-travail-2026-12-21"
# (fichier, légende FR, légende ES, dans le carrousel)
PHOTOS = [
    ("formation-niaguis-coubalan-oit",
     "Présentation des conventions fondamentales de l'OIT sur la santé et la sécurité au travail",
     "Presentación de los convenios fundamentales de la OIT sobre seguridad y salud en el trabajo", True),
    ("formation-niaguis-coubalan-salle",
     "Les jeunes participantes et participants suivent la séance en salle",
     "Las y los jóvenes participantes siguen la sesión en la sala", False),
]


def creer(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr, _ = CompteRendu.objects.get_or_create(slug=SLUG, defaults={
        "date": datetime.date(2026, 12, 21), "commune": "Niaguis – Coubalan", "publie": True,
        "titre_fr": "Les sources du droit de la santé et de la sécurité au travail : OIT, normes communautaires et nationales",
        "titre_es": "Las fuentes del derecho de la seguridad y la salud en el trabajo: OIT, normas comunitarias y nacionales",
        "resume_fr": "Dans le cadre de la formation aux compétences professionnelles et aux mécanismes de santé au travail, "
                     "organisée du 17 au 24 décembre 2026 pour les jeunes des communes de Niaguis et de Coubalan, "
                     "la séance du jour a porté sur les sources du droit du travail relatives à la santé et à la sécurité au travail.\n\n"
                     "Le formateur a présenté les instruments pertinents de l'Organisation internationale du Travail (OIT), "
                     "à commencer par ses conventions fondamentales sur la santé et la sécurité au travail, "
                     "puis les normes communautaires et nationales qui s'appliquent au Sénégal. Réunis en salle, "
                     "les participantes et participants ont suivi la présentation et pris des notes.",
        "resume_es": "En el marco de la formación en competencias profesionales y en mecanismos de salud laboral, "
                     "organizada del 17 al 24 de diciembre de 2026 para los jóvenes de las comunas de Niaguis y Coubalan, "
                     "la sesión del día trató sobre las fuentes del derecho laboral relativas a la seguridad y la salud en el trabajo.\n\n"
                     "El formador presentó los instrumentos pertinentes de la Organización Internacional del Trabajo (OIT), "
                     "empezando por sus convenios fundamentales sobre seguridad y salud en el trabajo, "
                     "y después las normas comunitarias y nacionales aplicables en Senegal. Reunidos en la sala, "
                     "las y los participantes siguieron la presentación y tomaron notas.",
    })
    for i, (f, fr, es, car) in enumerate(PHOTOS):
        Photo.objects.get_or_create(compte_rendu=cr, fichier=f, defaults={
            "legende_fr": fr, "legende_es": es, "ordre": (i + 1) * 10, "carrousel": car})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0036_commune_niaguis_coubalan")]
    operations = [migrations.RunPython(creer, migrations.RunPython.noop, atomic=True)]
