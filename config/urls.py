from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path
from django.http import HttpResponseRedirect, JsonResponse
from django.templatetags.static import static
from django.views.generic import RedirectView

from site_bsa import referencement
from suivi.views import scan_qr

admin.site.site_header = "BSA AECID : administration"
admin.site.site_title = "BSA AECID"


# URL statique calculée à la requête (et non à l'import) : en production, le manifeste des
# fichiers statiques n'existe qu'après collectstatic, alors que migrate charge déjà ce module.
def favicon(request):
    # Redirection temporaire : l'URL cible change (empreinte) quand l'icône change.
    return HttpResponseRedirect(static("img/favicon/favicon.ico"))


def manifeste(request):
    """Manifeste web : nom et icônes quand le site est ajouté à l'écran d'accueil d'un téléphone."""
    langue = request.GET.get("l") if request.GET.get("l") in ("fr", "es") else "fr"
    return JsonResponse({
        "name": "PyD · AECID Ziguinchor",
        "lang": langue,
        "short_name": "PyD AECID",
        "start_url": f"/{langue}/",
        "display": "browser",
        "background_color": "#ffffff",
        "theme_color": "#631042",
        "icons": [
            {"src": static("img/favicon/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("img/favicon/icon-512.png"), "sizes": "512x512", "type": "image/png"},
        ],
    }, content_type="application/manifest+json")


urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
    path("admin/", admin.site.urls),
    # Lien imprimé dans le QR code : compte le scan et ouvre la version française.
    path("q/", scan_qr, name="scan_qr"),
    # La racine ouvre toujours le français (langue de référence), quel que soit le navigateur.
    path("", RedirectView.as_view(url="/fr/", permanent=False)),
    # Les navigateurs et robots demandent /favicon.ico à la racine, même sans balise <link>.
    path("favicon.ico", favicon),
    path("site.webmanifest", manifeste, name="manifeste"),
    path("sitemap.xml", referencement.sitemap, name="sitemap"),
    path("robots.txt", referencement.robots, name="robots"),
]

# Préfixes /fr/ et /es/ pour toutes les pages publiques et le suivi.
# Le module de suivi est placé avant le site pour que /suivi/ ne soit pas capturé par une page.
urlpatterns += i18n_patterns(
    path("suivi/", include("suivi.urls")),
    path("", include("site_bsa.urls")),
    prefix_default_language=True,
)
