from django.db import migrations

NOUVEAU = {
    "titre_fr": "Coubalan : formation des jeunes aux compétences de vie et à la résilience communautaire",
    "titre_es": "Coubalan: formación de los jóvenes en habilidades para la vida y resiliencia comunitaria",
    "resume_fr": "Le 18 novembre 2026, 37 jeunes de Coubalan ont pris part à une séance du processus de formation "
                 "de 30 heures consacré aux compétences de vie et à la résilience communautaire, "
                 "en plein air puis dans la salle du bâtiment communal.\n\n"
                 "Après une séance plénière, les participants ont travaillé en petits groupes. "
                 "Chaque groupe a ensuite présenté ses conclusions à l'ensemble des participants.",
    "resume_es": "El 18 de noviembre de 2026, 37 jóvenes de Coubalan participaron en una sesión del proceso de formación "
                 "de 30 horas dedicado a las habilidades para la vida y la resiliencia comunitaria, "
                 "al aire libre y luego en la sala del edificio municipal.\n\n"
                 "Tras una sesión plenaria, los participantes trabajaron en pequeños grupos. "
                 "Después, cada grupo presentó sus conclusiones al conjunto de los participantes.",
}


def maj(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    # Ne remplace que le texte d'origine (pas une version déjà modifiée dans l'admin)
    CompteRendu.objects.filter(slug="coubalan-2026-11-18", resume_fr__startswith="Le 18 novembre 2026, les jeunes").update(**NOUVEAU)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0008_niaguis_theme")]
    operations = [migrations.RunPython(maj, migrations.RunPython.noop)]
