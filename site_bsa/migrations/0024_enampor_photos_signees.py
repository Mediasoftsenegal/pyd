from django.db import migrations

# Les photos d'Enampor sont remplacées par les versions signées (Paz y Desarrollo + BSA).
# Les deux portraits sans version signée sont retirés de la galerie.
RETIREES = ["enampor-jeune-participante", "enampor-participant"]


def retirer(apps, schema_editor):
    Photo = apps.get_model("site_bsa", "PhotoCompteRendu")
    Photo.objects.filter(compte_rendu__slug="enampor-production-durable-2026-12-11", fichier__in=RETIREES).delete()


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0023_atelier_production_durable_enampor")]
    operations = [migrations.RunPython(retirer, migrations.RunPython.noop)]
