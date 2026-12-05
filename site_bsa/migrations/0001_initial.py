from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Page",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(help_text="accueil = page d'accueil", unique=True)),
                ("titre_fr", models.CharField(max_length=200)),
                ("titre_es", models.CharField(blank=True, max_length=200)),
                ("contenu_fr", models.TextField(blank=True)),
                ("contenu_es", models.TextField(blank=True)),
                ("publiee", models.BooleanField(default=True)),
                ("mise_a_jour", models.DateTimeField(auto_now=True)),
            ],
            options={"verbose_name": "page", "ordering": ["slug"]},
        ),
    ]
