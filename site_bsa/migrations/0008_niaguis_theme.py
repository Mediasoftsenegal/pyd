from django.db import migrations

NOUVEAU = {
    "titre_fr": "Niaguis : formation des jeunes aux compétences de vie et à la résilience communautaire",
    "titre_es": "Niaguis: formación de los jóvenes en habilidades para la vida y resiliencia comunitaria",
    "resume_fr": "Le 5 décembre 2026, 50 jeunes femmes et hommes de Niaguis ont pris part à une séance du processus de formation "
                 "de 30 heures consacré aux compétences de vie et à la résilience communautaire.\n\n"
                 "Autour de la table, documents en main, les participants ont suivi et animé les échanges. "
                 "La séance s'est conclue par un bilan collectif : ce qui a bien fonctionné et ce qui reste à améliorer.",
    "resume_es": "El 5 de diciembre de 2026, 50 mujeres y hombres jóvenes de Niaguis participaron en una sesión del proceso de formación "
                 "de 30 horas dedicado a las habilidades para la vida y la resiliencia comunitaria.\n\n"
                 "Alrededor de la mesa, con los documentos en la mano, los participantes siguieron y animaron los intercambios. "
                 "La sesión terminó con un balance colectivo: lo que funcionó bien y lo que queda por mejorar.",
}


def maj(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    # Ne remplace que le texte d'origine (pas une version déjà modifiée dans l'admin)
    CompteRendu.objects.filter(slug="niaguis-2026-12-05", resume_fr__startswith="Le 5 décembre 2026, des jeunes").update(**NOUVEAU)


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0007_photos_niaguis")]
    operations = [migrations.RunPython(maj, migrations.RunPython.noop)]
