"""Mesure d'audience intégrée, sans cookie et sans donnée personnelle.

Chaque page publique affichée (HTML, réponse 200, requête GET) ajoute 1 au compteur du jour
pour son adresse. La provenance n'est gardée que sous forme de nom de site (ex. facebook.com).
Sont exclus : les robots, les membres de l'équipe connectés et les préchargements du navigateur.
"""
import re
from urllib.parse import urlsplit

from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from .models import VuePage, VueSource

ROBOTS = re.compile(r"bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|lighthouse|headless|curl|wget|python",
                    re.I)
PUBLIC = re.compile(r"^/(fr|es)/(?!suivi/)")


def _incrementer(modele, **cle):
    jour = timezone.localdate()
    for _ in range(2):  # deux essais : un autre visiteur peut créer la ligne au même instant
        if modele.objects.filter(jour=jour, **cle).update(vues=F("vues") + 1):
            return
        try:
            with transaction.atomic():
                modele.objects.create(jour=jour, vues=1, **cle)
            return
        except IntegrityError:
            continue


def source_de(request):
    ref = request.META.get("HTTP_REFERER", "")
    hote = (urlsplit(ref).hostname or "").removeprefix("www.").removeprefix("m.").removeprefix("l.")
    if not hote or hote == request.get_host().split(":")[0]:
        return ""
    return hote[:100]


def a_compter(request, response):
    return (
        request.method == "GET"
        and response.status_code == 200
        and response.get("Content-Type", "").startswith("text/html")
        and PUBLIC.match(request.path)
        and not ROBOTS.search(request.META.get("HTTP_USER_AGENT", ""))
        and request.META.get("HTTP_SEC_PURPOSE", "") != "prefetch"
        and request.META.get("HTTP_PURPOSE", "") != "prefetch"
        and not (getattr(request, "user", None) and request.user.is_authenticated)
    )


class AudienceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            if a_compter(request, response):
                _incrementer(VuePage, chemin=request.path[:200])
                source = source_de(request)
                if source:
                    _incrementer(VueSource, source=source)
        except Exception:  # la mesure d'audience ne doit jamais empêcher d'afficher une page
            pass
        return response
