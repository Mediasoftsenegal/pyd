from django.contrib import admin

from .models import Action, Canal, Exigence, Indicateur, PublicCible, VuePage, VueSource


@admin.register(Action)
class ActionAdmin(admin.ModelAdmin):
    list_display = ("code", "titre", "statut", "visible_site", "responsable", "mois")
    list_editable = ("statut", "visible_site")
    list_filter = ("statut", "phase", "visible_site")
    search_fields = ("code", "titre")


@admin.register(Indicateur)
class IndicateurAdmin(admin.ModelAdmin):
    list_display = ("code", "libelle", "cible", "realise")
    list_editable = ("cible", "realise")
    search_fields = ("code", "libelle")


@admin.register(Exigence)
class ExigenceAdmin(admin.ModelAdmin):
    list_display = ("libelle", "statut", "responsable")
    list_editable = ("statut",)
    list_filter = ("statut",)


@admin.register(PublicCible)
class PublicCibleAdmin(admin.ModelAdmin):
    list_display = ("nom", "type", "langue", "canal_principal")


@admin.register(Canal)
class CanalAdmin(admin.ModelAdmin):
    list_display = ("nom", "langue", "frequence", "statut")


from .models import ScanQR  # noqa: E402


@admin.register(ScanQR)
class ScanQRAdmin(admin.ModelAdmin):
    list_display = ("horodatage", "source")
    list_filter = ("source",)
    # Pas de date_hierarchy : sur MySQL sans tables de fuseaux horaires (cas des hébergements
    # mutualisés), le regroupement par date d'un DateTimeField provoque une erreur 500.
    readonly_fields = ("horodatage",)


@admin.register(VuePage)
class VuePageAdmin(admin.ModelAdmin):
    list_display = ("jour", "chemin", "vues")
    list_filter = ("jour",)
    search_fields = ("chemin",)

    def has_add_permission(self, request):
        return False


@admin.register(VueSource)
class VueSourceAdmin(admin.ModelAdmin):
    list_display = ("jour", "source", "vues")
    search_fields = ("source",)

    def has_add_permission(self, request):
        return False
