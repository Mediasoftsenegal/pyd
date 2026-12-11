from django.db import migrations

SLUG = "enampor-production-durable-2026-12-11"
ANCIEN_FR = "À l’issue de l’atelier, un comité communal de lutte contre les violences basées sur le genre a été mis en place."
ANCIEN_ES = "Al término del taller se creó un comité municipal de lucha contra la violencia de género."
NOUVEAU_FR = (
    "L’atelier s’est achevé sur une avancée importante : la mise en place d’un comité communal de lutte contre les "
    "violences basées sur le genre. Portée par la mobilisation des participants et des acteurs communautaires, cette "
    "initiative réunit les organisations paysannes, les gouvernements scolaires, les associations de femmes, les Badienou "
    "Gox, les leaders religieux, les représentants de la jeunesse et la commission sportive. Le comité permettra de "
    "renforcer la sensibilisation, la prévention des violences et la promotion des droits socio-économiques des femmes et "
    "des jeunes. Le maire d’Enampor, qui présidait la rencontre, a salué l’initiative et la démarche de l’ONG Paix et "
    "Développement."
)
NOUVEAU_ES = (
    "El taller concluyó con un avance importante: la creación de un comité municipal de lucha contra la violencia de "
    "género. Impulsada por la movilización de los participantes y de los actores comunitarios, esta iniciativa reúne a "
    "las organizaciones campesinas, los gobiernos escolares, las asociaciones de mujeres, las Badienou Gox (madrinas de "
    "barrio), los líderes religiosos, los representantes de la juventud y la comisión deportiva. El comité permitirá "
    "reforzar la sensibilización, la prevención de la violencia y la promoción de los derechos socioeconómicos de las "
    "mujeres y de los jóvenes. El alcalde de Enampor, que presidió el encuentro, elogió la iniciativa y el enfoque de la "
    "ONG Paz y Desarrollo."
)
PHOTO = ("enampor-photo-de-groupe", "Photo de groupe des participantes et participants de l’atelier",
         "Foto de grupo de las y los participantes del taller")


def remplacer(texte, ancien_debut, nouveau):
    """Remplace le paragraphe qui commence par ancien_debut (ou ajoute le nouveau)."""
    if nouveau in texte:
        return texte
    paras = texte.split("\n\n")
    paras = [nouveau if p.startswith(ancien_debut) else p for p in paras]
    if nouveau not in paras:
        paras.append(nouveau)
    return "\n\n".join(paras)


def completer(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    for cr in CompteRendu.objects.filter(slug=SLUG):
        cr.resume_fr = remplacer(cr.resume_fr, ANCIEN_FR, NOUVEAU_FR)
        cr.resume_es = remplacer(cr.resume_es, ANCIEN_ES, NOUVEAU_ES)
        cr.save(update_fields=["resume_fr", "resume_es"])
        f, fr, es = PHOTO
        Photo.objects.update_or_create(compte_rendu=cr, fichier=f, defaults={
            "legende_fr": fr, "legende_es": es, "ordre": 200, "carrousel": False})


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0025_enampor_comite_vbg")]
    operations = [migrations.RunPython(completer, migrations.RunPython.noop)]
