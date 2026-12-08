import datetime

from django.db import migrations

PHOTOS = [
    ("fanda-cfp-classe", "Rencontre avec les apprenants en classe", "Encuentro con los aprendices en el aula"),
    ("fanda-cfp-atelier", "La salle de formation du CFP", "El aula de formación del CFP"),
]


def creer(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr, cree = CompteRendu.objects.get_or_create(slug="fanda-cfp-2026-12-08", defaults={
        "date": datetime.date(2026, 12, 8), "commune": "Fanda", "publie": True,
        "titre_fr": "Visite du centre de formation professionnelle (CFP) de Fanda",
        "titre_es": "Visita al centro de formación profesional (CFP) de Fanda",
        "resume_fr": "Le 8 décembre 2026, une délégation du projet a visité le centre de formation professionnelle (CFP) de Fanda.\n\n"
                     "La délégation a rencontré les apprenants dans leur salle de classe, pendant le module de câblage industriel.",
        "resume_es": "El 8 de diciembre de 2026, una delegación del proyecto visitó el centro de formación profesional (CFP) de Fanda.\n\n"
                     "La delegación se reunió con los aprendices en su aula, durante el módulo de cableado industrial.",
    })
    if cree:
        for i, (f, fr, es) in enumerate(PHOTOS):
            Photo.objects.create(compte_rendu=cr, fichier=f, legende_fr=fr, legende_es=es, ordre=(i + 1) * 10)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0012_commune_fanda")]
    operations = [migrations.RunPython(creer, migrations.RunPython.noop)]
