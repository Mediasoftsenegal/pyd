from django.db import models
from django.utils import timezone
from django.utils.translation import get_language


def _es():
    return (get_language() or "fr").startswith("es")


class Page(models.Model):
    """Page publique bilingue. Le français est la langue de référence ;
    l'espagnol est affiché quand la langue active est es et que la traduction existe."""

    slug = models.SlugField(unique=True, help_text="accueil = page d'accueil")
    titre_fr = models.CharField(max_length=200)
    titre_es = models.CharField(max_length=200, blank=True)
    description_fr = models.CharField(
        "description (FR)", max_length=200, blank=True,
        help_text="Résumé d'une phrase pour Google et l'aperçu WhatsApp / Facebook.")
    description_es = models.CharField("description (ES)", max_length=200, blank=True)
    contenu_fr = models.TextField(blank=True)
    contenu_es = models.TextField(blank=True)
    publiee = models.BooleanField(default=True)
    dans_menu = models.BooleanField("dans le menu", default=True)
    ordre = models.PositiveSmallIntegerField(default=10, help_text="Ordre dans le menu")
    mise_a_jour = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["ordre", "slug"]
        verbose_name = "page"

    def __str__(self):
        return self.titre_fr

    @property
    def titre(self):
        return self.titre_es if _es() and self.titre_es else self.titre_fr

    @property
    def contenu(self):
        return self.contenu_es if _es() and self.contenu_es else self.contenu_fr

    @property
    def description(self):
        return self.description_es if _es() and self.description_es else self.description_fr

    @property
    def traduite(self):
        """Vrai si la version espagnole existe (sinon la page ES affiche le français)."""
        return bool(self.titre_es and self.contenu_es)


class Formation(models.Model):
    """Source unique des dates de formation et d'activité.
    Les dates saisies ici alimentent l'agenda public FR et ES et la page d'accueil :
    on ne les recopie nulle part ailleurs."""

    titre_fr = models.CharField(max_length=200)
    titre_es = models.CharField(max_length=200, blank=True)
    lieu = models.CharField(max_length=200, help_text="Ex. Salle communale de Coubalan")
    commune = models.CharField(max_length=60, choices=[
        ("Niaguis", "Niaguis"), ("Coubalan", "Coubalan"), ("Ziguinchor", "Ziguinchor"), ("Autre", "Autre"),
    ])
    date_debut = models.DateField("date de début")
    date_fin = models.DateField("date de fin", null=True, blank=True)
    public_fr = models.CharField("public (FR)", max_length=200, blank=True)
    public_es = models.CharField("public (ES)", max_length=200, blank=True)
    inscription = models.CharField(
        max_length=200, blank=True,
        help_text="Comment s'inscrire : numéro WhatsApp, lien ou contact.")
    publiee = models.BooleanField(default=True)

    class Meta:
        ordering = ["date_debut"]
        verbose_name = "formation / activité"
        verbose_name_plural = "formations et activités"

    def __str__(self):
        return f"{self.date_debut:%d/%m/%Y} {self.titre_fr}"

    @property
    def titre(self):
        return self.titre_es if _es() and self.titre_es else self.titre_fr

    @property
    def public(self):
        return self.public_es if _es() and self.public_es else self.public_fr

    @property
    def a_venir(self):
        return (self.date_fin or self.date_debut) >= timezone.localdate()


class CompteRendu(models.Model):
    """Petit résumé illustré d'une activité réalisée (page publique FR/ES)."""

    slug = models.SlugField(unique=True)
    date = models.DateField()
    commune = models.CharField(max_length=60, choices=[
        ("Niaguis", "Niaguis"), ("Coubalan", "Coubalan"), ("Ziguinchor", "Ziguinchor"), ("Fanda", "Fanda"), ("Enampor", "Enampor"),
        ("Autre", "Autre"),
    ])
    titre_fr = models.CharField(max_length=200)
    titre_es = models.CharField(max_length=200, blank=True)
    resume_fr = models.TextField("résumé (FR)", help_text="Quelques paragraphes, séparés par une ligne vide.")
    resume_es = models.TextField("résumé (ES)", blank=True)
    publie = models.BooleanField("publié", default=True)

    class Meta:
        ordering = ["-date", "id"]
        verbose_name = "compte rendu d'activité"
        verbose_name_plural = "comptes rendus d'activité"

    def __str__(self):
        return f"{self.date:%d/%m/%Y} {self.titre_fr}"

    @property
    def titre(self):
        return self.titre_es if _es() and self.titre_es else self.titre_fr

    @property
    def resume(self):
        return self.resume_es if _es() and self.resume_es else self.resume_fr

    @property
    def resume_meta(self):
        """Résumé sur une ligne pour les balises description (les retours à la ligne sont retirés)."""
        return " ".join(self.resume.split())

    @property
    def couverture(self):
        return self.photos.first()


class PhotoCompteRendu(models.Model):
    """Photo d'un compte rendu. Les fichiers sont dans static/img/accueil/
    (<nom>.jpg, <nom>.webp et variantes -640) : vues larges de préférence."""

    compte_rendu = models.ForeignKey(CompteRendu, related_name="photos", on_delete=models.CASCADE)
    fichier = models.CharField(
        max_length=120, help_text="Nom sans extension dans static/img/accueil/, ex. niaguis-salle")
    legende_fr = models.CharField("légende (FR)", max_length=200)
    legende_es = models.CharField("légende (ES)", max_length=200, blank=True)
    ordre = models.PositiveSmallIntegerField(default=10)
    carrousel = models.BooleanField(
        "dans le carrousel", default=True,
        help_text="Montrer aussi cette photo dans le carrousel de l'accueil (2 photos par activité au plus).")

    class Meta:
        ordering = ["ordre", "id"]
        verbose_name = "photo"

    def __str__(self):
        return self.fichier

    @property
    def legende(self):
        return self.legende_es if _es() and self.legende_es else self.legende_fr


class VideoCompteRendu(models.Model):
    """Vidéo d'un compte rendu. Fichiers dans static/video/ : <nom>.mp4
    (H.264/AAC, faststart) et <nom>.jpg (image d'affiche)."""

    compte_rendu = models.ForeignKey(CompteRendu, related_name="videos", on_delete=models.CASCADE)
    fichier = models.CharField(
        max_length=120, help_text="Nom sans extension dans static/video/, ex. niaguis-intervention")
    titre_fr = models.CharField("titre (FR)", max_length=200)
    titre_es = models.CharField("titre (ES)", max_length=200, blank=True)
    duree = models.CharField("durée", max_length=10, blank=True, help_text="ex. 1 min 52")
    ordre = models.PositiveSmallIntegerField(default=10)

    class Meta:
        ordering = ["ordre", "id"]
        verbose_name = "vidéo"

    def __str__(self):
        return self.fichier

    @property
    def titre(self):
        return self.titre_es if _es() and self.titre_es else self.titre_fr
