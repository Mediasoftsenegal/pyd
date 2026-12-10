"""Informations légales affichées dans la politique de confidentialité et les conditions générales.

Les valeurs entre crochets « [À compléter : ...] » sont affichées surlignées sur le site
tant qu'elles ne sont pas remplacées : les renseigner ici (ou par variable d'environnement
du même nom, préfixée LEGAL_, ex. LEGAL_ADRESSE) avant la mise en ligne définitive.
Ce ne sont pas des secrets : ces informations sont publiques par nature.
"""
import os

from django.utils.html import format_html

DERNIERE_MISE_A_JOUR = "2026-12-10"

_DEFAUTS = {
    # Éditeur du site (opérateur de la campagne de communication)
    "EDITEUR": "Brand Stage Africa (BSA)",
    "FORME_JURIDIQUE": "[À compléter : forme juridique, ex. SARL / SUARL]",
    "ADRESSE": "[À compléter : adresse du siège de Brand Stage Africa]",
    "RCCM": "[À compléter : numéro RCCM]",
    "NINEA": "[À compléter : NINEA]",
    "EMAIL": "[À compléter : adresse e-mail de contact]",
    "TELEPHONE": "[À compléter : téléphone de contact]",
    "DIRECTEUR_PUBLICATION": "[À compléter : nom et fonction du directeur de la publication]",
    # Hébergement
    "HEBERGEUR": "[À compléter : nom de l'hébergeur]",
    "HEBERGEUR_ADRESSE": "[À compléter : adresse de l'hébergeur et pays où se trouvent les serveurs]",
    # Déclaration auprès de la Commission de protection des données personnelles (CDP)
    "TRIBUNAL": "[À compléter : ville des juridictions compétentes, ex. Ziguinchor ou Dakar]",
    "CDP_RECEPISSE": "[À compléter : numéro de récépissé de déclaration auprès de la CDP, ou supprimer cette mention]",
}


def infos():
    """Valeurs à afficher, avec un indicateur pour surligner celles qui restent à compléter."""
    valeurs = {}
    for cle, defaut in _DEFAUTS.items():
        v = os.environ.get("LEGAL_" + cle, "").strip() or defaut
        # Une valeur encore entre crochets est surlignée pour être repérée facilement.
        valeurs[cle] = format_html('<mark class="a-completer">{}</mark>', v) if v.startswith("[") else v
    valeurs["MAJ"] = DERNIERE_MISE_A_JOUR
    return valeurs
