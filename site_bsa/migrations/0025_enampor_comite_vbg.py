from django.db import migrations

SLUG = "enampor-production-durable-2026-12-11"
AJOUT_FR = (
    "À l’issue de l’atelier, un comité communal de lutte contre les violences basées sur le genre a été mis en place. "
    "Il réunit les organisations paysannes, les gouvernements scolaires, les associations de femmes, les Badienou Gox, "
    "les leaders religieux, les représentants de la jeunesse et la commission sportive. Sa mission : renforcer la "
    "sensibilisation, la prévention et la mobilisation communautaire contre les VBG au niveau local. Le maire d’Enampor, "
    "qui présidait la rencontre, a salué l’initiative et la démarche de l’ONG Paix et Développement."
)
AJOUT_ES = (
    "Al término del taller se creó un comité municipal de lucha contra la violencia de género. "
    "Reúne a las organizaciones campesinas, los gobiernos escolares, las asociaciones de mujeres, las Badienou Gox "
    "(madrinas de barrio), los líderes religiosos, los representantes de la juventud y la comisión deportiva. Su misión: "
    "reforzar la sensibilización, la prevención y la movilización comunitaria contra la violencia de género a nivel local. "
    "El alcalde de Enampor, que presidió el encuentro, elogió la iniciativa y el enfoque de la ONG Paz y Desarrollo."
)


def ajouter(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    for cr in CompteRendu.objects.filter(slug=SLUG):
        if AJOUT_FR not in cr.resume_fr:
            cr.resume_fr = cr.resume_fr.rstrip() + "\n\n" + AJOUT_FR
        if AJOUT_ES not in cr.resume_es:
            cr.resume_es = cr.resume_es.rstrip() + "\n\n" + AJOUT_ES
        cr.save(update_fields=["resume_fr", "resume_es"])


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0024_enampor_photos_signees")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
