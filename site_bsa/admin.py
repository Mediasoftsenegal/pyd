from django.contrib import admin

from .models import Formation, Page


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("slug", "titre_fr", "titre_es", "traduite", "publiee", "dans_menu", "ordre", "mise_a_jour")
    list_editable = ("publiee", "dans_menu", "ordre")
    prepopulated_fields = {"slug": ("titre_fr",)}
    search_fields = ("slug", "titre_fr", "titre_es")
    fieldsets = (
        (None, {"fields": ("slug", "publiee", "dans_menu", "ordre")}),
        ("Français", {"fields": ("titre_fr", "description_fr", "contenu_fr")}),
        ("Español", {"fields": ("titre_es", "description_es", "contenu_es")}),
    )

    @admin.display(boolean=True, description="traduite ES")
    def traduite(self, obj):
        return obj.traduite


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ("date_debut", "date_fin", "titre_fr", "commune", "lieu", "publiee")
    list_editable = ("publiee",)
    list_filter = ("commune", "publiee")
    date_hierarchy = "date_debut"
    search_fields = ("titre_fr", "titre_es", "lieu")
    fieldsets = (
        ("Quand et où", {"fields": ("date_debut", "date_fin", "commune", "lieu", "inscription", "publiee")}),
        ("Français", {"fields": ("titre_fr", "public_fr")}),
        ("Español", {"fields": ("titre_es", "public_es")}),
    )
