import re
from io import BytesIO

import qrcode
import qrcode.image.svg
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from site_bsa.context_processors import base_url

from .forms import ImportForm
from .importer import ClasseurInvalide, importer_classeur
from .models import Action, Exigence, Indicateur, ScanQR

STATUTS_INDICATEURS = ["Atteint", "En bonne voie", "Retard", "À renseigner"]


@staff_member_required
def tableau_de_bord(request):
    if request.method == "POST":
        form = ImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                c = importer_classeur(request.FILES["fichier"])
            except ClasseurInvalide as e:
                messages.error(request, f"Import annulé, rien n'a été modifié. {e}")
            else:
                messages.success(request, (
                    f"Import réussi : {c['actions']} actions, {c['indicateurs']} indicateurs, "
                    f"{c['exigences']} exigences, {c['publics']} publics, {c['canaux']} canaux."))
            return redirect(request.path)
    else:
        form = ImportForm()

    try:
        mois = min(max(int(request.GET.get("mois", 1)), 1), 18)
    except ValueError:
        mois = 1

    actions = list(Action.objects.all())
    total = len(actions)
    termines = sum(1 for a in actions if a.statut == "termine")
    indicateurs = list(Indicateur.objects.all())
    compte = {s: 0 for s in STATUTS_INDICATEURS}
    for i in indicateurs:
        compte[i.statut()] += 1
    exigences = list(Exigence.objects.all())
    # Début du mois en datetime (comparaison simple, sans fonction de date côté MySQL).
    debut_mois = timezone.localtime().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    ctx = {
        "form": form,
        "mois": mois,
        "liste_mois": range(1, 19),
        "total": total,
        "termines": termines,
        "en_cours": sum(1 for a in actions if a.statut == "en_cours"),
        "bloquees": sum(1 for a in actions if a.statut == "bloque"),
        "taux_avancement": round(100 * termines / total) if total else 0,
        "actions_mois": [a for a in actions if mois in a.mois_liste()],
        "actions_sans_mois": [a for a in actions if not a.mois_liste()],
        "indicateurs": indicateurs,
        "stats_indicateurs": [(s, compte[s]) for s in STATUTS_INDICATEURS],
        "exig_total": len(exigences),
        "exig_ok": sum(1 for e in exigences if e.statut == "conforme"),
        "exig_ko": sum(1 for e in exigences if e.statut == "non_conforme"),
        "scans_total": ScanQR.objects.count(),
        "scans_mois": ScanQR.objects.filter(horodatage__gte=debut_mois).count(),
        "url_qr": base_url(request) + "/q/",
    }
    return render(request, "suivi/tableau_de_bord.html", ctx)


def libelle_support(valeur):
    """Libellé du support imprimé (ex. affiche, brochure-2) : lettres, chiffres et tirets seulement.
    Toute autre valeur (adresse e-mail, texte libre…) est remplacée par « autre » et n'est pas enregistrée."""
    valeur = valeur.strip().lower()
    return valeur if re.fullmatch(r"[a-z0-9-]{1,40}", valeur) else ("autre" if valeur else "")


@never_cache
def scan_qr(request):
    """Cible du QR code imprimé : compte le passage puis envoie vers la version française.
    Le sélecteur de langue en haut de page permet de passer en espagnol."""
    ScanQR.objects.create(source=libelle_support(request.GET.get("s", "")))
    return redirect("/fr/")


@staff_member_required
def qr_svg(request):
    """QR code (SVG vectoriel, imprimable à toute taille) qui pointe vers /q/.
    ?s=affiche ajoute la source pour distinguer les supports dans le décompte."""
    source = libelle_support(request.GET.get("s", ""))
    url = base_url(request) + "/q/" + (f"?s={source}" if source else "")
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=20, border=2)
    buf = BytesIO()
    img.save(buf)
    resp = HttpResponse(buf.getvalue(), content_type="image/svg+xml")
    if request.GET.get("telecharger"):
        resp["Content-Disposition"] = f'attachment; filename="qr-bsa-aecid{"-" + source if source else ""}.svg"'
    return resp
