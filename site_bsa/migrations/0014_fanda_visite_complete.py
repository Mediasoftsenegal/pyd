from django.db import migrations

RENOMMER = {
    "niaguis-salle-reunion": "fanda-salle-reunion",
    "niaguis-presentation": "fanda-presentation",
    "niaguis-parcours-resultat": "fanda-parcours-resultat",
}
LEGENDES = {
    "fanda-salle-reunion": ("Séance de travail en salle", "Sesión de trabajo en sala", 10),
    "fanda-presentation": ("Présentation en séance", "Presentación en la sesión", 20),
    "fanda-parcours-resultat": ("Présentation du parcours du Résultat 3", "Presentación del recorrido del Resultado 3", 30),
    "fanda-cfp-classe": ("Rencontre avec les apprenants en classe", "Encuentro con los aprendices en el aula", 40),
    "fanda-cfp-atelier": ("La salle de formation du CFP", "El aula de formación del CFP", 50),
}


def fusionner(apps, schema_editor):
    """Visite de terrain du 08/12/2026 au CFP de Fanda : séance en salle puis visite des classes.
    Les photos de la séance (ex-« activite-2026-12-08 ») rejoignent le compte rendu de Fanda."""
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    cr = CompteRendu.objects.filter(slug="fanda-cfp-2026-12-08").first()
    if not cr:
        return
    for ancien, nouveau in RENOMMER.items():
        Photo.objects.filter(fichier=ancien).update(fichier=nouveau, compte_rendu=cr)
    for f, (fr, es, o) in LEGENDES.items():
        Photo.objects.filter(compte_rendu=cr, fichier=f).update(legende_fr=fr, legende_es=es, ordre=o)
    CompteRendu.objects.filter(slug="activite-2026-12-08", photos__isnull=True).delete()
    CompteRendu.objects.filter(pk=cr.pk, resume_fr__startswith="Le 8 décembre 2026, une délégation du projet a visité").update(
        titre_fr="Visite de terrain au centre de formation professionnelle (CFP) de Fanda",
        titre_es="Visita de terreno al centro de formación profesional (CFP) de Fanda",
        resume_fr="Le 8 décembre 2026, une délégation du projet a effectué une visite de terrain au centre de formation professionnelle (CFP) de Fanda.\n\n"
                  "La journée a commencé par une séance de travail en salle, avec la présentation du parcours du Résultat 3. "
                  "La délégation a ensuite rencontré les apprenants dans leur salle de classe, pendant le module de câblage industriel.",
        resume_es="El 8 de diciembre de 2026, una delegación del proyecto realizó una visita de terreno al centro de formación profesional (CFP) de Fanda.\n\n"
                  "La jornada comenzó con una sesión de trabajo en sala, con la presentación del recorrido del Resultado 3. "
                  "Después, la delegación se reunió con los aprendices en su aula, durante el módulo de cableado industrial.",
    )


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0013_visite_cfp_fanda")]
    operations = [migrations.RunPython(fusionner, migrations.RunPython.noop)]
