import datetime

from django.db import migrations

COMPTES_RENDUS = [
    {
        "slug": "niaguis-2026-12-05", "date": datetime.date(2026, 12, 5), "commune": "Niaguis",
        "titre_fr": "Séance de travail avec les jeunes de Niaguis",
        "titre_es": "Sesión de trabajo con los jóvenes de Niaguis",
        "resume_fr": "Le 5 décembre 2026, des jeunes femmes et hommes de Niaguis se sont réunis en salle pour une séance de travail du projet.\n\n"
                     "Autour de la table, documents en main, les participants ont suivi et animé les échanges. "
                     "La séance s'est conclue par un bilan collectif : ce qui a bien fonctionné et ce qui reste à améliorer.",
        "resume_es": "El 5 de diciembre de 2026, mujeres y hombres jóvenes de Niaguis se reunieron en sala para una sesión de trabajo del proyecto.\n\n"
                     "Alrededor de la mesa, con los documentos en la mano, los participantes siguieron y animaron los intercambios. "
                     "La sesión terminó con un balance colectivo: lo que funcionó bien y lo que queda por mejorar.",
        "photos": [
            ("niaguis-salle", "Les participants en salle", "Los participantes en la sala"),
            ("niaguis-participants", "Échanges autour de la table", "Intercambios alrededor de la mesa"),
            ("niaguis-bilan", "Le bilan de la séance", "El balance de la sesión"),
        ],
    },
    {
        "slug": "coubalan-2026-11-18", "date": datetime.date(2026, 11, 18), "commune": "Coubalan",
        "titre_fr": "Atelier avec les jeunes de Coubalan",
        "titre_es": "Taller con los jóvenes de Coubalan",
        "resume_fr": "Le 18 novembre 2026, les jeunes de Coubalan ont pris part à un atelier du projet, en plein air puis dans la salle du bâtiment communal.\n\n"
                     "Après une séance plénière, les participants ont travaillé en petits groupes. "
                     "Chaque groupe a ensuite présenté ses conclusions à l'ensemble des participants.",
        "resume_es": "El 18 de noviembre de 2026, los jóvenes de Coubalan participaron en un taller del proyecto, al aire libre y luego en la sala del edificio municipal.\n\n"
                     "Tras una sesión plenaria, los participantes trabajaron en pequeños grupos. "
                     "Después, cada grupo presentó sus conclusiones al conjunto de los participantes.",
        "photos": [
            ("coubalan-atelier-plein-air", "Atelier en plein air", "Taller al aire libre"),
            ("coubalan-pleniere", "Séance plénière", "Sesión plenaria"),
            ("coubalan-travaux-de-groupe", "Travaux de groupe", "Trabajo en grupo"),
            ("coubalan-restitution", "Restitution des groupes", "Presentación de los grupos"),
            ("coubalan-batiment-communal", "Le bâtiment communal", "El edificio municipal"),
        ],
    },
]


def creer(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    for d in COMPTES_RENDUS:
        d = dict(d)
        photos = d.pop("photos")
        cr, cree = CompteRendu.objects.get_or_create(slug=d["slug"], defaults=d)
        if cree:
            for i, (f, fr, es) in enumerate(photos):
                Photo.objects.create(compte_rendu=cr, fichier=f, legende_fr=fr, legende_es=es, ordre=(i + 1) * 10)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0005_comptes_rendus")]
    operations = [migrations.RunPython(creer, migrations.RunPython.noop)]
