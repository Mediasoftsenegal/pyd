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
        "nom_site": "PyD · AECID",
        "titre_site": "Jeunes ruraux de Ziguinchor : formation, emploi et droits",
        "description_site": "Projet de Paz y Desarrollo cofinancé par l'AECID pour la formation, l'emploi et les droits des jeunes de Niaguis, Coubalan et Ziguinchor (Sénégal).",
        "apercu_alt": "Jeunes de Coubalan en atelier, avec les logos de Paz y Desarrollo, de l'AECID et de Brand Stage Africa",
        "desc_agenda": "Dates, lieux et publics des prochaines formations pour les jeunes de Niaguis, Coubalan et Ziguinchor, organisées par Paz y Desarrollo avec l'AECID.",
        "desc_activites": "Calendrier et avancement des 18 mois d'activités du projet PyD / AECID pour les jeunes de Niaguis, Coubalan et Ziguinchor, avec les comptes rendus.",
        "desc_confidentialite": "Données traitées, cookies, boutons de partage et droits des personnes sur le site du projet PyD / AECID, selon la loi sénégalaise n° 2008-12.",
        "desc_conditions": "Mentions légales et conditions d'utilisation du site du projet PyD / AECID : contenus, droit à l'image, liens et droit sénégalais applicable.",
        "cookies_titre": "Information sur les cookies",
        "cookies_texte": "Ce site n'utilise aucun cookie de mesure d'audience ni de publicité, et ne dépose aucun cookie lors de votre visite.",
        "en_savoir_plus": "En savoir plus",
        "compris": "J'ai compris",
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
        "nom_site": "PyD · AECID",
        "titre_site": "Jóvenes rurales de Ziguinchor: formación, empleo y derechos",
        "description_site": "Proyecto de Paz y Desarrollo cofinanciado por la AECID para la formación, el empleo y los derechos de los jóvenes de Niaguis, Coubalan y Ziguinchor (Senegal).",
        "apercu_alt": "Jóvenes de Coubalan en un taller, con los logotipos de Paz y Desarrollo, la AECID y Brand Stage Africa",
        "desc_agenda": "Fechas, lugares y destinatarios de las próximas formaciones para los jóvenes de Niaguis, Coubalan y Ziguinchor, organizadas por Paz y Desarrollo con la AECID.",
        "desc_activites": "Calendario y avance de los 18 meses de actividades del proyecto PyD / AECID para los jóvenes de Niaguis, Coubalan y Ziguinchor, con los informes.",
        "desc_confidentialite": "Datos tratados, cookies, botones para compartir y derechos de las personas en el sitio del proyecto PyD / AECID, según la ley senegalesa n.º 2008-12.",
        "desc_conditions": "Aviso legal y condiciones de uso del sitio del proyecto PyD / AECID: contenidos, derecho a la imagen, enlaces y derecho senegalés aplicable.",
        "cookies_titre": "Información sobre cookies",
        "cookies_texte": "Este sitio no utiliza cookies de medición de audiencia ni de publicidad, y no instala ninguna cookie durante su visita.",
        "en_savoir_plus": "Más información",
        "compris": "Entendido",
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
