"""Lecture publique des activités du module de suivi (source unique : le tableau de bord)."""
import datetime as dt
import re

from django.conf import settings
from django.utils import formats, timezone

from suivi.models import Action

MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
           "octobre", "novembre", "décembre"]
MOIS_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
           "octubre", "noviembre", "diciembre"]
PHASE_ES = {"Phase 1": "Fase 1", "Phase 2": "Fase 2", "Phase 3": "Fase 3",
            "Partager et rendre visible": "Compartir y dar visibilidad",
            "Sensibilisation et promotion": "Sensibilización y promoción"}


def debut_campagne():
    m = re.match(r"^(\d{4})-(\d{1,2})$", settings.CAMPAGNE_DEBUT.strip())
    return dt.date(int(m.group(1)), int(m.group(2)), 1) if m else None


def mois_courant():
    """Numéro du mois de campagne en cours (1 à 18), ou None si la date de début n'est pas fixée."""
    d = debut_campagne()
    if not d:
        return None
    t = timezone.localdate()
    n = (t.year - d.year) * 12 + t.month - d.month + 1
    return n if 1 <= n <= 18 else None


def nom_mois(n, es=False):
    d = debut_campagne()
    if not d:
        return None
    i = d.month - 1 + n - 1
    return f"{(MOIS_ES if es else MOIS_FR)[i % 12]} {d.year + i // 12}"


def _plages(mois):
    """[2,3,4,9] -> [(2,4),(9,9)]"""
    plages = []
    for m in sorted(mois):
        if plages and m == plages[-1][1] + 1:
            plages[-1] = (plages[-1][0], m)
        else:
            plages.append((m, m))
    return plages


def libelle_mois(mois, es, L):
    if not mois:
        return L["non_planifie"]
    if len(mois) == 18:
        return f"{L['mois']} 1–18" if not debut_campagne() else f"{nom_mois(1, es)} – {nom_mois(18, es)}"
    parts = []
    for a, b in _plages(mois):
        if debut_campagne():
            parts.append(nom_mois(a, es) if a == b else f"{nom_mois(a, es)} – {nom_mois(b, es)}")
        else:
            parts.append(str(a) if a == b else f"{a}–{b}")
    return ", ".join(parts) if debut_campagne() else f"{L['mois']} {', '.join(parts)}"


def phase_traduite(phase, es):
    if not es:
        return phase
    for fr, esp in PHASE_ES.items():
        phase = phase.replace(fr, esp)
    return phase


def activites(langue, L):
    es = langue.startswith("es")
    courant = mois_courant()
    lignes = []
    for a in Action.objects.filter(visible_site=True):
        m = a.mois_liste()
        lignes.append({
            "code": a.code,
            "titre": a.titre_es if es and a.titre_es else a.titre,
            "titre_fr_seul": es and not a.titre_es,
            "phase": phase_traduite(a.phase, es),
            "canal": a.canal,
            "statut": a.statut,
            "statut_libelle": L["statuts"].get(a.statut, ""),
            "mois": libelle_mois(m, es, L),
            "ce_mois": courant in m if courant else False,
        })
    total = len(lignes)
    termines = sum(1 for x in lignes if x["statut"] == "termine")
    return {
        "lignes": lignes,
        "total": total,
        "termines": termines,
        "pourcentage": round(100 * termines / total) if total else 0,
        "mois_courant": courant,
        "nom_mois_courant": nom_mois(courant, es) if courant else None,
    }
