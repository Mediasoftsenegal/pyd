from django.db import models


class Action(models.Model):
    STATUTS = [
        ("a_faire", "À faire"),
        ("en_cours", "En cours"),
        ("termine", "Terminé"),
        ("bloque", "Bloqué"),
    ]

    code = models.CharField(max_length=10, unique=True)
    phase = models.CharField(max_length=120, blank=True)
    titre = models.CharField(max_length=255)
    public = models.CharField(max_length=255, blank=True)
    langue = models.CharField(max_length=30, blank=True)
    responsable = models.CharField(max_length=160, blank=True)
    canal = models.CharField(max_length=120, blank=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default="a_faire")
    remarque = models.CharField(max_length=255, blank=True)
    mois = models.CharField(max_length=100, blank=True, help_text="Mois planifiés, ex. 1,2,3 (sur 18)")
    titre_es = models.CharField("titre (ES)", max_length=255, blank=True,
                                help_text="Traduction affichée sur le site espagnol (sinon le titre français).")
    visible_site = models.BooleanField("visible sur le site", default=True,
                                       help_text="Afficher cette activité sur la page publique « Activités ».")

    class Meta:
        ordering = ["code"]
        verbose_name = "action"

    def __str__(self):
        return f"{self.code} {self.titre}"

    def mois_liste(self):
        return [int(m) for m in self.mois.split(",") if m.strip().isdigit()]


class Indicateur(models.Model):
    code = models.CharField(max_length=10, unique=True)
    objectif = models.CharField(max_length=255, blank=True)
    libelle = models.CharField(max_length=255)
    public = models.CharField(max_length=255, blank=True)
    langue = models.CharField(max_length=30, blank=True)
    source = models.CharField(max_length=255, blank=True)
    cible = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    realise = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "indicateur"

    def __str__(self):
        return f"{self.code} {self.libelle}"

    def statut(self):
        if self.cible is None or self.realise is None:
            return "À renseigner"
        if self.realise >= self.cible:
            return "Atteint"
        if self.realise >= self.cible / 2:
            return "En bonne voie"
        return "Retard"

    def taux(self):
        if not self.cible or self.realise is None:
            return None
        return round(100 * self.realise / self.cible)


class Exigence(models.Model):
    STATUTS = [
        ("a_verifier", "À vérifier"),
        ("conforme", "Conforme"),
        ("non_conforme", "Non conforme"),
    ]

    libelle = models.CharField(max_length=255, unique=True)
    source_plan = models.CharField(max_length=100, blank=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default="a_verifier")
    responsable = models.CharField(max_length=160, blank=True)
    remarque = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "exigence de conformité"

    def __str__(self):
        return self.libelle


class PublicCible(models.Model):
    nom = models.CharField(max_length=255, unique=True)
    type = models.CharField(max_length=120, blank=True)
    langue = models.CharField(max_length=30, blank=True)
    message = models.TextField(blank=True)
    canal_principal = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "public cible"

    def __str__(self):
        return self.nom


class Canal(models.Model):
    nom = models.CharField(max_length=255, unique=True)
    langue = models.CharField(max_length=60, blank=True)
    frequence = models.CharField(max_length=120, blank=True)
    statut = models.CharField(max_length=60, blank=True)
    remarque = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "canal"

    def __str__(self):
        return self.nom


class ScanQR(models.Model):
    """Un passage par le lien du QR code (/q/). Source de l'indicateur « Scans du QR code »."""

    horodatage = models.DateTimeField(auto_now_add=True, db_index=True)
    source = models.CharField(max_length=40, blank=True, help_text="Support imprimé, ex. affiche, brochure")

    class Meta:
        ordering = ["-horodatage"]
        verbose_name = "scan du QR code"
        verbose_name_plural = "scans du QR code"

    def __str__(self):
        return f"{self.horodatage:%d/%m/%Y %H:%M} {self.source}"


class VuePage(models.Model):
    """Mesure d'audience sans cookie : nombre de pages vues par jour et par adresse.
    Aucune donnée personnelle (ni IP, ni identifiant, ni navigateur) n'est enregistrée."""

    jour = models.DateField(db_index=True)
    chemin = models.CharField(max_length=200)
    vues = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = [("jour", "chemin")]
        ordering = ["-jour", "-vues"]
        verbose_name = "pages vues (jour)"
        verbose_name_plural = "audience : pages vues par jour"

    def __str__(self):
        return f"{self.jour:%d/%m/%Y} {self.chemin} : {self.vues}"


class VueSource(models.Model):
    """Provenance des visites (site d'origine, ex. facebook.com, ou « QR code ») par jour."""

    jour = models.DateField(db_index=True)
    source = models.CharField(max_length=100)
    vues = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = [("jour", "source")]
        ordering = ["-jour", "-vues"]
        verbose_name = "provenance (jour)"
        verbose_name_plural = "audience : provenance par jour"

    def __str__(self):
        return f"{self.jour:%d/%m/%Y} {self.source} : {self.vues}"
