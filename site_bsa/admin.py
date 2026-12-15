from django.contrib import admin

from .models import CompteRendu, Formation, Page, PhotoCompteRendu, VideoCompteRendu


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


class PhotoInline(admin.TabularInline):
    model = PhotoCompteRendu
    extra = 1
    fields = ("ordre", "fichier", "legende_fr", "legende_es", "carrousel")


class VideoInline(admin.TabularInline):
    model = VideoCompteRendu
    extra = 0
    fields = ("ordre", "fichier", "youtube", "source", "titre_fr", "titre_es", "duree")


@admin.register(CompteRendu)
class CompteRenduAdmin(admin.ModelAdmin):
    list_display = ("date", "titre_fr", "commune", "publie")
    list_editable = ("publie",)
    list_filter = ("commune", "publie")
    prepopulated_fields = {"slug": ("titre_fr",)}
    inlines = [PhotoInline, VideoInline]
    fieldsets = (
        (None, {"fields": ("date", "commune", "slug", "publie")}),
        ("Français", {"fields": ("titre_fr", "resume_fr")}),
        ("Español", {"fields": ("titre_es", "resume_es")}),
    )
