from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .activites import activites as _activites
from .models import CompteRendu, Formation, Page


def page_detail(request, slug):
    page = get_object_or_404(Page, slug=slug, publiee=True)
    return render(request, "site_bsa/page.html", {"page": page})


# Photos de la page d'accueil (static/img/accueil/<fichier>.webp/.jpg, + variante -640).
# Uniquement des vues larges, sans visage reconnaissable en gros plan.
PHOTOS_ACCUEIL = [
    ("niaguis-salle", "Niaguis", "Séance de travail avec les jeunes", "Sesión de trabajo con los jóvenes"),
    ("coubalan-atelier-plein-air", "Coubalan", "Atelier en plein air avec les jeunes", "Taller al aire libre con los jóvenes"),
    ("coubalan-travaux-de-groupe", "Coubalan", "Travaux de groupe", "Trabajo en grupo"),
    ("coubalan-pleniere", "Coubalan", "Séance plénière", "Sesión plenaria"),
    ("coubalan-batiment-communal", "Coubalan", "Le bâtiment communal", "El edificio municipal"),
    ("coubalan-salle-atelier", "Coubalan", "Les participants en atelier", "Los participantes en el taller"),
    ("coubalan-restitution", "Coubalan", "Restitution des groupes", "Presentación de los grupos"),
    ("niaguis-participants", "Niaguis", "Échanges autour de la table", "Intercambios alrededor de la mesa"),
]


def _photos(langue):
    es = langue.startswith("es")
    return [{"fichier": f, "commune": c, "legende": l_es if es else l_fr} for f, c, l_fr, l_es in PHOTOS_ACCUEIL]


def accueil(request):
    page = get_object_or_404(Page, slug="accueil", publiee=True)
    prochaines = Formation.objects.filter(publiee=True, date_debut__gte=timezone.localdate())[:3]
    from .context_processors import LIBELLES
    langue = request.LANGUAGE_CODE[:2]
    act = _activites(langue, LIBELLES.get(langue, LIBELLES["fr"]))
    # En ce moment : activités en cours, sinon celles prévues ce mois-ci (4 au plus)
    en_cours = [x for x in act["lignes"] if x["statut"] == "en_cours"] or [x for x in act["lignes"] if x["ce_mois"]]
    return render(request, "site_bsa/accueil.html", {
        "page": page, "formations": prochaines, "photos": _photos(langue),
        "act": act, "en_ce_moment": en_cours[:4],
        "comptes_rendus": CompteRendu.objects.filter(publie=True).prefetch_related("photos")[:3]})


def agenda(request):
    aujourdhui = timezone.localdate()
    formations = list(Formation.objects.filter(publiee=True))
    return render(request, "site_bsa/agenda.html", {
        "a_venir": [f for f in formations if (f.date_fin or f.date_debut) >= aujourdhui],
        "passees": [f for f in reversed(formations) if (f.date_fin or f.date_debut) < aujourdhui][:10],
    })


def activites(request):
    from .context_processors import LIBELLES
    langue = request.LANGUAGE_CODE[:2]
    act = _activites(langue, LIBELLES.get(langue, LIBELLES["fr"]))
    phases = []
    for x in act["lignes"]:
        if not phases or phases[-1][0] != x["phase"]:
            phases.append((x["phase"], []))
        phases[-1][1].append(x)
    return render(request, "site_bsa/activites.html", {
        "act": act, "phases": phases,
        "comptes_rendus": CompteRendu.objects.filter(publie=True).prefetch_related("photos")})


def compte_rendu(request, slug):
    cr = get_object_or_404(CompteRendu.objects.prefetch_related("photos"), slug=slug, publie=True)
    autres = CompteRendu.objects.filter(publie=True).exclude(pk=cr.pk).prefetch_related("photos")[:3]
    return render(request, "site_bsa/compte_rendu.html", {"cr": cr, "autres": autres})
