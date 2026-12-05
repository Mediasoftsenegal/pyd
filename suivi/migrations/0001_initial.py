from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Action",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=10, unique=True)),
                ("phase", models.CharField(blank=True, max_length=120)),
                ("titre", models.CharField(max_length=255)),
                ("public", models.CharField(blank=True, max_length=255)),
                ("langue", models.CharField(blank=True, max_length=30)),
                ("responsable", models.CharField(blank=True, max_length=160)),
                ("canal", models.CharField(blank=True, max_length=120)),
                ("statut", models.CharField(choices=[("a_faire", "À faire"), ("en_cours", "En cours"), ("termine", "Terminé"), ("bloque", "Bloqué")], default="a_faire", max_length=20)),
                ("remarque", models.CharField(blank=True, max_length=255)),
                ("mois", models.CharField(blank=True, help_text="Mois planifiés, ex. 1,2,3 (sur 18)", max_length=100)),
            ],
            options={"verbose_name": "action", "ordering": ["code"]},
        ),
        migrations.CreateModel(
            name="Indicateur",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=10, unique=True)),
                ("objectif", models.CharField(blank=True, max_length=255)),
                ("libelle", models.CharField(max_length=255)),
                ("public", models.CharField(blank=True, max_length=255)),
                ("langue", models.CharField(blank=True, max_length=30)),
                ("source", models.CharField(blank=True, max_length=255)),
                ("cible", models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True)),
                ("realise", models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True)),
            ],
            options={"verbose_name": "indicateur", "ordering": ["code"]},
        ),
        migrations.CreateModel(
            name="Exigence",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("libelle", models.CharField(max_length=255, unique=True)),
                ("source_plan", models.CharField(blank=True, max_length=100)),
                ("statut", models.CharField(choices=[("a_verifier", "À vérifier"), ("conforme", "Conforme"), ("non_conforme", "Non conforme")], default="a_verifier", max_length=20)),
                ("responsable", models.CharField(blank=True, max_length=160)),
                ("remarque", models.CharField(blank=True, max_length=255)),
            ],
            options={"verbose_name": "exigence de conformité", "ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="PublicCible",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=255, unique=True)),
                ("type", models.CharField(blank=True, max_length=120)),
                ("langue", models.CharField(blank=True, max_length=30)),
                ("message", models.TextField(blank=True)),
                ("canal_principal", models.CharField(blank=True, max_length=255)),
            ],
            options={"verbose_name": "public cible", "ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Canal",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=255, unique=True)),
                ("langue", models.CharField(blank=True, max_length=60)),
                ("frequence", models.CharField(blank=True, max_length=120)),
                ("statut", models.CharField(blank=True, max_length=60)),
                ("remarque", models.CharField(blank=True, max_length=255)),
            ],
            options={"verbose_name": "canal", "ordering": ["id"]},
        ),
    ]
