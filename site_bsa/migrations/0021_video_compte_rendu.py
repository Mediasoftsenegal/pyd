import django.db.models.deletion
from django.db import migrations, models


def ajouter_video(apps, schema_editor):
    CompteRendu = apps.get_model("site_bsa", "CompteRendu")
    VideoCompteRendu = apps.get_model("site_bsa", "VideoCompteRendu")
    cr = CompteRendu.objects.filter(slug="niaguis-rencontre-2026-12-08").first()
    if cr:
        VideoCompteRendu.objects.get_or_create(compte_rendu=cr, fichier="niaguis-intervention-1er-adjoint", defaults={
            "titre_fr": "Intervention du 1er adjoint au maire de Niaguis",
            "titre_es": "Intervención del primer teniente de alcalde de Niaguis",
            "duree": "1 min 52",
        })


class Migration(migrations.Migration):
    dependencies = [("site_bsa", "0020_ordre_fanda_en_tete")]

    operations = [
        migrations.CreateModel(
            name="VideoCompteRendu",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("fichier", models.CharField(help_text="Nom sans extension dans static/video/, ex. niaguis-intervention", max_length=120)),
                ("titre_fr", models.CharField(max_length=200, verbose_name="titre (FR)")),
                ("titre_es", models.CharField(blank=True, max_length=200, verbose_name="titre (ES)")),
                ("duree", models.CharField(blank=True, help_text="ex. 1 min 52", max_length=10, verbose_name="durée")),
                ("ordre", models.PositiveSmallIntegerField(default=10)),
                ("compte_rendu", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="videos", to="site_bsa.compterendu")),
            ],
            options={"ordering": ["ordre", "id"], "verbose_name": "vidéo"},
        ),
        migrations.RunPython(ajouter_video, migrations.RunPython.noop),
    ]
