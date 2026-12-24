"""Affiches de saison (vœux, fêtes) en tête de la page d'accueil : une image par langue.

Fichiers dans static/img/affiches/ : <fichier>.jpg et .webp (1200 px de large au plus),
<fichier>-640.jpg et .webp. L'affiche disparaît d'elle-même après la date « fin » (incluse).
"""
from datetime import date

from django.utils import timezone

AFFICHES = [
    {
        "debut": date(2026, 12, 24), "fin": date(2027, 1, 6),
        "fr": {"fichier": "noel-2026-fr", "largeur": 1200, "hauteur": 1600, "alt": "Joyeux Noël"},
        "es": {"fichier": "noel-2026-es", "largeur": 1200, "hauteur": 1600, "alt": "Feliz Navidad"},
    },
]


def affiche_du_jour(langue, jour=None):
    """L'affiche à montrer dans cette langue, ou None hors période."""
    jour = jour or timezone.localdate()
    for a in AFFICHES:
        if a["debut"] <= jour <= a["fin"]:
            return a["es" if langue.startswith("es") else "fr"]
    return None
