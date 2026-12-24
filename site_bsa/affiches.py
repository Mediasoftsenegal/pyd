"""Affiches de saison (vœux, fêtes) en tête de la page d'accueil : une image par langue.

Fichiers dans static/img/affiches/ : <fichier>.jpg et .webp (1200 px de large au plus),
<fichier>-640.jpg et .webp. L'affiche disparaît d'elle-même après la date « fin » (incluse).
"""
from datetime import date

from django.utils import timezone

AFFICHES = [
    {
        "debut": date(2026, 12, 24), "fin": date(2027, 1, 6),
        "fr": {"fichier": "noel-2026-fr", "largeur": 1080, "hauteur": 1080,
               "alt": "Joyeux Noël ! Que la fête de Noël renforce la solidarité, la cohésion et l’engagement en faveur d’une jeunesse rurale plus inclusive et prospère à Ziguinchor."},
        "es": {"fichier": "noel-2026-es", "largeur": 1080, "hauteur": 1080,
               "alt": "¡Feliz Navidad! Que la Navidad fortalezca la solidaridad, la cohesión y el compromiso en favor de una juventud rural más inclusiva y próspera en Ziguinchor."},
    },
]


def affiche_du_jour(langue, jour=None):
    """L'affiche à montrer dans cette langue, ou None hors période."""
    jour = jour or timezone.localdate()
    for a in AFFICHES:
        if a["debut"] <= jour <= a["fin"]:
            return a["es" if langue.startswith("es") else "fr"]
    return None
