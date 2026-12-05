from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Formation, Page


def page_detail(request, slug):
    page = get_object_or_404(Page, slug=slug, publiee=True)
    return render(request, "site_bsa/page.html", {"page": page})


def accueil(request):
    page = get_object_or_404(Page, slug="accueil", publiee=True)
    prochaines = Formation.objects.filter(publiee=True, date_debut__gte=timezone.localdate())[:3]
    return render(request, "site_bsa/accueil.html", {"page": page, "formations": prochaines})


def agenda(request):
    aujourdhui = timezone.localdate()
    formations = list(Formation.objects.filter(publiee=True))
    return render(request, "site_bsa/agenda.html", {
        "a_venir": [f for f in formations if (f.date_fin or f.date_debut) >= aujourdhui],
        "passees": [f for f in reversed(formations) if (f.date_fin or f.date_debut) < aujourdhui][:10],
    })
