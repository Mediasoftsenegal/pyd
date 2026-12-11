import datetime

from django.db import migrations

# (fichier, légende FR, légende ES, dans le carrousel)
PHOTOS = [
    ("enampor-atelier-groupe", "Les participantes et participants réunis autour de la table de travail",
     "Las y los participantes reunidos alrededor de la mesa de trabajo", True),
    ("enampor-salle-presentation", "Présentation devant les participants dans la salle de l'atelier",
     "Presentación ante los participantes en la sala del taller", False),
    ("enampor-echanges-table", "Échanges entre participants autour de la table",
     "Intercambios entre participantes alrededor de la mesa", False),
    ("enampor-redaction", "Une participante rédige pendant que sa voisine écoute",
     "Una participante escribe mientras su vecina escucha", False),
    ("enampor-participantes-trio", "Trois participantes pendant l'atelier",
     "Tres participantes durante el taller", False),
    ("enampor-femmes-jeunes", "Femmes et jeunes à l'écoute",
     "Mujeres y jóvenes atentas", False),
    ("enampor-participantes-duo", "Deux participantes attentives aux échanges",
     "Dos participantes atentas a los intercambios", False),
    ("enampor-prise-de-notes", "Deux participants prennent des notes",
     "Dos participantes toman notas", False),
    ("enampor-jeune-participante", "Une jeune participante suit les échanges",
     "Una joven participante sigue los intercambios", False),
    ("enampor-participant", "Un participant suit l'atelier",
     "Un participante sigue el taller", False),
    ("enampor-notes-ordinateur", "Une participante prend des notes sur ordinateur",
     "Una participante toma notas en el ordenador", False),
]


def creer(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr, _ = CompteRendu.objects.get_or_create(slug="enampor-production-durable-2026-12-11", defaults={
        "date": datetime.date(2026, 12, 11), "commune": "Enampor", "publie": True,
        "titre_fr": "Atelier consacré à la production durable",
        "titre_es": "Taller dedicado a la producción sostenible",
        "resume_fr": "La commune d’Enampor a accueilli un atelier consacré à la production durable, avec pour objectif "
                     "de renforcer l’autonomisation des femmes et des jeunes, de promouvoir leurs droits socio-économiques "
                     "et de lutter contre les violences basées sur le genre dans les zones rurales du département de Ziguinchor.\n\n"
                     "Cette initiative, coordonnée par l’ONG Paix et Développement, vise à faire de la production durable "
                     "un levier d’autonomisation, d’inclusion sociale et de protection des droits des femmes et des jeunes.",
        "resume_es": "La comuna de Enampor acogió un taller dedicado a la producción sostenible, con el objetivo de reforzar "
                     "el empoderamiento de las mujeres y de los jóvenes, promover sus derechos socioeconómicos y luchar "
                     "contra la violencia de género en las zonas rurales del departamento de Ziguinchor.\n\n"
                     "Esta iniciativa, coordinada por la ONG Paz y Desarrollo, busca hacer de la producción sostenible "
                     "una palanca de empoderamiento, inclusión social y protección de los derechos de las mujeres y de los jóvenes.",
    })
    # Idempotent : complète les photos manquantes et rétablit le choix du carrousel si la migration est rejouée.
    for i, (f, fr, es, car) in enumerate(PHOTOS):
        Photo.objects.update_or_create(compte_rendu=cr, fichier=f, defaults={
            "legende_fr": fr, "legende_es": es, "ordre": (i + 1) * 10, "carrousel": car})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0022_photo_carrousel_commune_enampor")]
    operations = [migrations.RunPython(creer, migrations.RunPython.noop)]
