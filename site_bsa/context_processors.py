from urllib.parse import quote

from django.conf import settings
from django.contrib.staticfiles import finders
from django.urls import translate_url
from django.utils.translation import get_language

from .models import Page

# Libellés de l'interface. Le contenu éditorial, lui, se saisit dans l'administration.
LIBELLES = {
    "fr": {
        "menu": "Menu",
        "accueil": "Accueil",
        "fil": "Fil d'Ariane",
        "precedente": "Photo précédente",
        "suivante": "Photo suivante",
        "photo_n": "Photo",
        "photos": "Photos du projet",
        "agenda": "Agenda",
        "activites": "Activités",
        "comptes_rendus": "Comptes rendus d'activité",
        "lire_cr": "Lire le compte rendu",
        "derniers_cr": "Dernières activités réalisées",
        "autres_cr": "Autres comptes rendus",
        "titre_activites": "Déroulement des activités",
        "intro_activites": "Les actions de communication du projet sur 18 mois, avec leur état d'avancement.",
        "avancement": "Avancement",
        "activites_terminees": "activités terminées sur",
        "en_ce_moment": "En ce moment",
        "voir_activites": "Voir toutes les activités",
        "mois": "Mois",
        "sur_18": "sur 18",
        "non_planifie": "À planifier",
        "statuts": {"a_faire": "À venir", "en_cours": "En cours", "termine": "Terminé", "bloque": "En pause"},
        "titre_agenda": "Agenda des formations",
        "dp": " :",
        "prochaines": "Prochaines formations et activités",
        "voir_agenda": "Voir tout l'agenda",
        "aucune": "Aucune activité programmée pour le moment.",
        "passees": "Activités passées",
        "lieu": "Lieu",
        "public": "Public",
        "inscription": "Inscription",
        "partager": "Partager sur WhatsApp",
        "partager_sur": "Partager :",
        "insta_aide": "Lien copié : collez-le dans votre story ou votre bio Instagram",
        "copier": "Copier le lien",
        "copie": "Lien copié",
        "langue": "Langue",
        "non_traduit": "Cette page n'est pas encore traduite en espagnol.",
        "financement": "Projet cofinancé par l'Agence espagnole de coopération internationale pour le développement (AECID)",
        "mise_en_oeuvre": "Mis en œuvre par Paz y Desarrollo (PyD), en partenariat avec le COSEF et l'ANCAR",
        "avertissement": "Le contenu de ce site relève de la seule responsabilité de PyD et ne reflète pas nécessairement l'opinion de l'AECID.",
        "du": "du", "au": "au",
        "confidentialite": "Politique de confidentialité",
        "conditions": "Conditions générales d'utilisation",
        "liens_legaux": "Informations légales",
        "maj": "Dernière mise à jour :",
    },
    "es": {
        "menu": "Menú",
        "accueil": "Inicio",
        "fil": "Ruta de navegación",
        "precedente": "Foto anterior",
        "suivante": "Foto siguiente",
        "photo_n": "Foto",
        "photos": "Fotos del proyecto",
        "agenda": "Agenda",
        "activites": "Actividades",
        "comptes_rendus": "Informes de actividad",
        "lire_cr": "Leer el informe",
        "derniers_cr": "Últimas actividades realizadas",
        "autres_cr": "Otros informes",
        "titre_activites": "Desarrollo de las actividades",
        "intro_activites": "Las acciones de comunicación del proyecto durante 18 meses, con su estado de avance.",
        "avancement": "Avance",
        "activites_terminees": "actividades terminadas de",
        "en_ce_moment": "En este momento",
        "voir_activites": "Ver todas las actividades",
        "mois": "Mes",
        "sur_18": "de 18",
        "non_planifie": "Por planificar",
        "statuts": {"a_faire": "Próximamente", "en_cours": "En curso", "termine": "Terminado", "bloque": "En pausa"},
        "titre_agenda": "Agenda de formaciones",
        "dp": ":",
        "prochaines": "Próximas formaciones y actividades",
        "voir_agenda": "Ver toda la agenda",
        "aucune": "No hay actividades programadas por el momento.",
        "passees": "Actividades pasadas",
        "lieu": "Lugar",
        "public": "Público",
        "inscription": "Inscripción",
        "partager": "Compartir en WhatsApp",
        "partager_sur": "Compartir:",
        "insta_aide": "Enlace copiado: péguelo en su historia o biografía de Instagram",
        "copier": "Copiar el enlace",
        "copie": "Enlace copiado",
        "langue": "Idioma",
        "non_traduit": "Esta página todavía no está traducida al español; se muestra la versión francesa.",
        "financement": "Proyecto cofinanciado por la Agencia Española de Cooperación Internacional para el Desarrollo (AECID)",
        "mise_en_oeuvre": "Ejecutado por Paz y Desarrollo (PyD), en colaboración con el COSEF y la ANCAR",
        "avertissement": "El contenido de este sitio es responsabilidad exclusiva de PyD y no refleja necesariamente la opinión de la AECID.",
        "du": "del", "au": "al",
        "confidentialite": "Política de privacidad",
        "conditions": "Condiciones generales de uso",
        "liens_legaux": "Información legal",
        "maj": "Última actualización:",
    },
}

LOGOS_ENTETE = [
    ("img/logo-pyd-entete.png", "Paz y Desarrollo"),
    ("img/logo-bsa.png", "Brandstage Africa"),
]

LOGOS = [
    ("img/logo-aecid.png", "AECID"),
    ("img/logo-pyd.png", "Paz y Desarrollo"),
    ("img/logo-cosef.png", "COSEF"),
    ("img/logo-ancar.png", "ANCAR"),
]


def base_url(request):
    return settings.SITE_URL or f"{request.scheme}://{request.get_host()}"


def site(request):
    langue = (get_language() or "fr")[:2]
    if langue not in LIBELLES:
        langue = "fr"
    racine = base_url(request)
    chemin = request.path
    alternates = [
        (code, racine + translate_url(chemin, code)) for code, _ in settings.LANGUAGES
    ]
    url_page = racine + chemin
    return {
        "L": LIBELLES[langue],
        "langue": langue,
        "langues": [(code, nom, translate_url(chemin, code)) for code, nom in settings.LANGUAGES],
        "alternates": alternates,
        "url_x_default": racine + translate_url(chemin, "fr"),
        "url_canonique": url_page,
        "racine": racine,
        "url_whatsapp": "https://wa.me/?text=" + quote(url_page, safe=""),
        "url_facebook": "https://www.facebook.com/sharer/sharer.php?u=" + quote(url_page, safe=""),
        "url_x": "https://x.com/intent/post?url=" + quote(url_page, safe=""),
        "menu_pages": Page.objects.filter(publiee=True, dans_menu=True).exclude(slug="accueil"),
        "logos_entete": [(c, n) for c, n in LOGOS_ENTETE if finders.find(c)],
        "logos": [(chemin_logo, nom) for chemin_logo, nom in LOGOS if finders.find(chemin_logo)],
    }
