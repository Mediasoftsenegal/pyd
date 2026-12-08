import datetime

from django.db import migrations

PHOTOS = {
    "fanda-salle-reunion": ("niaguis-rencontre-salle-reunion", "Les participants de la rencontre", "Los participantes del encuentro", 10),
    "fanda-presentation": ("niaguis-rencontre-presentation", "Présentation en séance", "Presentación en la sesión", 20),
    "fanda-parcours-resultat": ("niaguis-rencontre-parcours-resultat", "Présentation du parcours du Résultat 3", "Presentación del recorrido del Resultado 3", 30),
}


def separer(apps, schema_editor):
    """1re activité du 08/12/2026 : rencontre à Niaguis (photos d'abord rangées par erreur dans la visite du CFP de Fanda)."""
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr, _ = CompteRendu.objects.get_or_create(slug="niaguis-rencontre-2026-12-08", defaults={
        "date": datetime.date(2026, 12, 8), "commune": "Niaguis", "publie": True,
        "titre_fr": "Rencontre entre les ASC, la mairie de Niaguis et la Directrice de PyD",
        "titre_es": "Encuentro entre las ASC, el ayuntamiento de Niaguis y la Directora de PyD",
        "resume_fr": "Le 8 décembre 2026, une rencontre a réuni à Niaguis les associations sportives et culturelles (ASC), "
                     "la mairie de Niaguis et la Directrice de Paz y Desarrollo (PyD).\n\n"
                     "La séance de travail en salle a notamment porté sur la présentation du parcours du Résultat 3.",
        "resume_es": "El 8 de diciembre de 2026, un encuentro reunió en Niaguis a las asociaciones deportivas y culturales (ASC), "
                     "el ayuntamiento de Niaguis y la Directora de Paz y Desarrollo (PyD).\n\n"
                     "La sesión de trabajo en sala trató en particular la presentación del recorrido del Resultado 3.",
    })
    for ancien, (nouveau, fr, es, o) in PHOTOS.items():
        Photo.objects.filter(fichier=ancien).update(compte_rendu=cr, fichier=nouveau, legende_fr=fr, legende_es=es, ordre=o)
    for f, o in (("fanda-cfp-echange", 10), ("fanda-cfp-echange-2", 20)):
        Photo.objects.filter(fichier=f).update(ordre=o)
    CompteRendu.objects.filter(slug="fanda-cfp-2026-12-08", resume_fr__contains="parcours du Résultat 3").update(
        titre_fr="Visite de terrain au centre de formation professionnelle (CFP) de Fanda",
        titre_es="Visita de terreno al centro de formación profesional (CFP) de Fanda",
        resume_fr="Le 8 décembre 2026, une délégation du projet a effectué une visite de terrain au centre de formation professionnelle (CFP) de Fanda.\n\n"
                  "Après une séance d'échange avec l'équipe du centre, la délégation a visité les salles de formation "
                  "et rencontré les apprenants, notamment pendant le module de câblage industriel et en salle de coiffure.",
        resume_es="El 8 de diciembre de 2026, una delegación del proyecto realizó una visita de terreno al centro de formación profesional (CFP) de Fanda.\n\n"
                  "Tras una sesión de intercambio con el equipo del centro, la delegación visitó las aulas de formación "
                  "y se reunió con los aprendices, en particular durante el módulo de cableado industrial y en el aula de peluquería.",
    )


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0016_fanda_photos_echange")]
    operations = [migrations.RunPython(separer, migrations.RunPython.noop)]
