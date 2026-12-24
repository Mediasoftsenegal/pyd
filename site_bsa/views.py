from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .activites import activites as _activites
from .affiches import affiche_du_jour
from .models import CompteRendu, Formation, Page, VideoCompteRendu


def page_detail(request, slug):
    page = get_object_or_404(Page, slug=slug, publiee=True)
    return render(request, "site_bsa/page.html", {"page": page})


# Photos de la page d'accueil (static/img/accueil/<fichier>.webp/.jpg, + variante -640).
# Uniquement des vues larges, sans visage reconnaissable en gros plan.
PHOTOS_ACCUEIL = [
    ("niaguis-rencontre-parcours-resultat", "Niaguis", "Présentation du parcours du Résultat 3", "Presentación del recorrido del Resultado 3"),
    ("niaguis-salle", "Niaguis", "Séance de travail avec les jeunes", "Sesión de trabajo con los jóvenes"),
    ("coubalan-atelier-plein-air", "Coubalan", "Atelier en plein air avec les jeunes", "Taller al aire libre con los jóvenes"),
    ("coubalan-travaux-de-groupe", "Coubalan", "Travaux de groupe", "Trabajo en grupo"),
    ("coubalan-pleniere", "Coubalan", "Séance plénière", "Sesión plenaria"),
    ("coubalan-batiment-communal", "Coubalan", "Le bâtiment communal", "El edificio municipal"),
    ("coubalan-salle-atelier", "Coubalan", "Les participants en atelier", "Los participantes en el taller"),
    ("coubalan-restitution", "Coubalan", "Restitution des groupes", "Presentación de los grupos"),
    ("niaguis-participants", "Niaguis", "Échanges autour de la table", "Intercambios alrededor de la mesa"),
]


NB_DIAPOS = 7
PHOTOS_PAR_ACTIVITE = 2
NB_ACTIVITES_CARROUSEL = 3


def _photos(langue):
    """Carrousel de l'accueil : 7 diapositives.
    D'abord 2 photos par compte rendu (celles cochées « dans le carrousel »), en partant des activités les plus récentes (3 au plus) ;
    s'il y a moins de 3 activités, on complète avec les photos fixes de PHOTOS_ACCUEIL."""
    es = langue.startswith("es")
    diapos, vus = [], set()
    for cr in CompteRendu.objects.filter(publie=True).prefetch_related("photos")[:NB_ACTIVITES_CARROUSEL]:
        for ph in [p for p in cr.photos.all() if p.carrousel][:PHOTOS_PAR_ACTIVITE]:
            diapos.append({"fichier": ph.fichier, "commune": cr.commune, "legende": ph.legende,
                           "url": f"/{langue}/comptes-rendus/{cr.slug}/"})
            vus.add(ph.fichier)
    for f, c, l_fr, l_es in PHOTOS_ACCUEIL:
        if len(diapos) >= NB_DIAPOS:
            break
        if f not in vus:
            diapos.append({"fichier": f, "commune": c, "legende": l_es if es else l_fr, "url": ""})
            vus.add(f)
    return diapos[:NB_DIAPOS]


def accueil(request):
    page = get_object_or_404(Page, slug="accueil", publiee=True)
    # Prochaines et en cours : une formation de plusieurs jours reste affichée jusqu'à sa date de fin
    aujourdhui = timezone.localdate()
    prochaines = Formation.objects.filter(publiee=True).filter(
        Q(date_fin__gte=aujourdhui) | Q(date_fin__isnull=True, date_debut__gte=aujourdhui))[:3]
    from .context_processors import LIBELLES
    langue = request.LANGUAGE_CODE[:2]
    act = _activites(langue, LIBELLES.get(langue, LIBELLES["fr"]))
    # En ce moment : activités en cours, sinon celles prévues ce mois-ci (4 au plus)
    en_cours = [x for x in act["lignes"] if x["statut"] == "en_cours"] or [x for x in act["lignes"] if x["ce_mois"]]
    return render(request, "site_bsa/accueil.html", {
        "page": page, "affiche": affiche_du_jour(langue), "formations": prochaines, "photos": _photos(langue),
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


def videos(request):
    """Espace vidéo : toutes les vidéos publiées, regroupées par mois puis par activité
    (de la plus récente à la plus ancienne), avec un lien vers chaque compte rendu."""
    qs = (VideoCompteRendu.objects.filter(compte_rendu__publie=True)
          .select_related("compte_rendu").prefetch_related("compte_rendu__photos").order_by("-compte_rendu__date", "compte_rendu_id", "ordre", "id"))
    mois = []  # [(date du 1er du mois, [(compte rendu, [vidéos])])]
    for v in qs:
        cr = v.compte_rendu
        debut = cr.date.replace(day=1)
        if not mois or mois[-1][0] != debut:
            mois.append((debut, []))
        activites = mois[-1][1]
        if not activites or activites[-1][0].pk != cr.pk:
            activites.append((cr, []))
        activites[-1][1].append(v)
    return render(request, "site_bsa/videos.html", {
        "mois": mois, "nb_videos": len(qs), "nb_activites": sum(len(a) for _, a in mois)})


def legale(request, doc):
    """Politique de confidentialité et conditions générales, rédigées dans chaque langue."""
    langue = "es" if request.LANGUAGE_CODE[:2] == "es" else "fr"
    return render(request, f"site_bsa/legal/{doc}_{langue}.html", {"doc": doc, "maj": {"confidentialite": "15/12/2026"}.get(doc, "10/12/2026")})
