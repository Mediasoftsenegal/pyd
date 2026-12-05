from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from suivi.views import scan_qr

admin.site.site_header = "BSA AECID : administration"
admin.site.site_title = "BSA AECID"

urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
    path("admin/", admin.site.urls),
    # Lien imprimé dans le QR code : compte le scan et ouvre la version française.
    path("q/", scan_qr, name="scan_qr"),
    # La racine ouvre toujours le français (langue de référence), quel que soit le navigateur.
    path("", RedirectView.as_view(url="/fr/", permanent=False)),
]

# Préfixes /fr/ et /es/ pour toutes les pages publiques et le suivi.
# Le module de suivi est placé avant le site pour que /suivi/ ne soit pas capturé par une page.
urlpatterns += i18n_patterns(
    path("suivi/", include("suivi.urls")),
    path("", include("site_bsa.urls")),
    prefix_default_language=True,
)
