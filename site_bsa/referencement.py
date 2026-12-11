"""sitemap.xml et robots.txt, générés à la requête à partir des contenus publiés."""
from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.views.decorators.cache import cache_control

from .context_processors import base_url
from .models import CompteRendu, Page

LANGUES = [code for code, _ in settings.LANGUAGES]


def _chemins():
    """(chemin sans préfixe de langue, date de dernière modification ou None, priorité)."""
    yield "", None, "1.0"
    for page in Page.objects.filter(publiee=True).exclude(slug="accueil"):
        yield f"{page.slug}/", None, "0.8"
    yield "activites/", None, "0.8"
    yield "agenda/", None, "0.8"
    derniere = CompteRendu.objects.filter(publie=True, videos__isnull=False).order_by("-date").first()
    yield "videos/", derniere.date if derniere else None, "0.7"
    for cr in CompteRendu.objects.filter(publie=True):
        yield f"comptes-rendus/{cr.slug}/", cr.date, "0.7"
    yield "confidentialite/", None, "0.2"
    yield "conditions-generales/", None, "0.2"


@cache_control(max_age=3600)
def sitemap(request):
    racine = base_url(request)
    urls = []
    for chemin, lastmod, priorite in _chemins():
        variantes = [(code, f"{racine}/{code}/{chemin}") for code in LANGUES]
        for code, loc in variantes:
            urls.append({"loc": loc, "lastmod": lastmod, "priorite": priorite, "variantes": variantes,
                         "x_default": f"{racine}/fr/{chemin}"})
    xml = render_to_string("site_bsa/sitemap.xml", {"urls": urls})
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")


@cache_control(max_age=86400)
def robots(request):
    lignes = [
        "User-agent: *",
        "Disallow: /admin/",
        # Espace de suivi réservé à l'équipe, dans les deux langues
        *[f"Disallow: /{code}/suivi/" for code in LANGUES],
        # Lien du QR code : compte les scans, ne doit pas être visité par les robots
        "Disallow: /q/",
        "",
        f"Sitemap: {base_url(request)}/sitemap.xml",
        "",
    ]
    return HttpResponse("\n".join(lignes), content_type="text/plain; charset=utf-8")
