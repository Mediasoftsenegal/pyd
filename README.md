# BSA AECID : site bilingue FR/ES et module de suivi

Version 3 (décembre 2026, charte PyD + Brandstage Africa). Django 5.2, Python 3.10 ou plus.

## Installation (poste de développement)
    python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py importer_tableau chemin/vers/Tableau_de_bord_BSA_AECID_v2.xlsx
    python manage.py runserver

- Site public : http://127.0.0.1:8000/ (ouvre toujours /fr/), version espagnole /es/
- Agenda des formations : /fr/agenda/ et /es/agenda/
- Tableau de bord (staff) : /fr/suivi/
- Administration : /admin/
- Tests : `python manage.py test`

## Ce que fait le site public
- Pages mobiles et légères : une seule feuille CSS, aucune police ni bibliothèque externe.
- Sélecteur FR / ES visible en haut de chaque page ; il garde la page en cours.
- Bouton « Partager sur WhatsApp » et « Copier le lien » sur chaque page.
- Balises hreflang (fr, es, x-default = fr), lien canonique, description et aperçu
  (Open Graph) traduits : champs « description FR / ES » de chaque page dans l'admin.
- Une page sans traduction espagnole affiche le français avec un avertissement.
- Pied de page AECID / PyD sur toutes les pages : mention de cofinancement et clause
  de responsabilité. Les logos officiels s'ajoutent en déposant les fichiers dans
  `static/img/` (voir `static/img/LISEZMOI.txt`) ; ils s'affichent alors automatiquement.

## Dates de formation : une seule source
Les formations et activités se saisissent une fois dans l'admin (« Formations et activités ») :
dates, commune, lieu, public FR/ES, inscription. Elles alimentent l'agenda FR et ES et
les « prochaines activités » de la page d'accueil. Ne pas recopier ces dates dans le texte des pages.

## QR code
- Le QR code (page /fr/suivi/, téléchargeable en SVG) pointe vers `/q/`.
- `/q/` compte le scan (admin « Scans du QR code ») puis ouvre la version française.
  Le visiteur passe en espagnol avec le sélecteur.
- `?s=affiche`, `?s=brochure`… distinguent les supports dans le décompte.
- Le nombre de scans du mois s'affiche dans le tableau de bord (indicateur I03).
- Avant d'imprimer : définir SITE_URL (adresse définitive), sinon le QR pointe vers l'adresse de test.

## Importer le tableau Excel
    python manage.py importer_tableau Tableau_de_bord_BSA_AECID_v2.xlsx
ou depuis /fr/suivi/ (formulaire d'import).

- Les colonnes sont repérées par leur en-tête (ID, Phase, Action, Statut…, et 1 à 18 pour
  les mois) : on peut ajouter ou déplacer une colonne sans casser l'import.
- Toute case non vide d'une colonne de mois (■, x, ✓) vaut « prévu ce mois-là ».
- Cible, réalisé, contenus et calendrier sont repris du classeur ; les statuts des actions
  et des exigences ne sont repris qu'à la création (pas écrasés au ré-import).
- Si un onglet ou une colonne indispensable manque, l'import est annulé en entier
  et le message dit ce qui manque.
- Les actions sans mois (ex. D01, étape 3 à confirmer) apparaissent dans une liste à part.

## Mise en production
Tous les réglages passent par des variables d'environnement (modèle : `.env.example`).
- `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` (obligatoire, le site refuse de démarrer sans),
  `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `SITE_URL`.
- MySQL / MariaDB (cPanel) : définir `MYSQL_DB`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST` (pilote PyMySQL inclus).
- PostgreSQL : définir `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`
  et installer `psycopg[binary]`. Sans `POSTGRES_DB`, SQLite est utilisé.
- Fichiers statiques servis par WhiteNoise : lancer `python manage.py collectstatic`.
- HTTPS : redirection, cookies sécurisés et HSTS sont activés quand DEBUG=False.
- Serveur : `gunicorn config.wsgi` derrière Nginx (ou l'équivalent de l'hébergeur).
- Vérifier : `python manage.py check --deploy`.

### Sous-domaine (dossier deploy/)
1. Chez le gestionnaire DNS du domaine : enregistrement A (ou CNAME) du sous-domaine vers le serveur.
2. Variables : `DJANGO_ALLOWED_HOSTS=sous.domaine`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://sous.domaine`,
   `SITE_URL=https://sous.domaine`.
3. Serveur Linux (VPS) : `deploy/bsa_aecid.service` (gunicorn) + `deploy/nginx-sous-domaine.conf`,
   puis certificat HTTPS avec certbot.
4. Hébergement mutualisé cPanel (cas de brandstageafrica.com) : suivre pas à pas deploy/CPANEL.md. En bref : créer le sous-domaine, « Setup Python App », copier
   `deploy/passenger_wsgi.py` à la racine, saisir les variables dans cPanel.
5. Puis : `migrate`, `collectstatic`, `createsuperuser`, `importer_tableau`.

## Reste à décider
- Cibles des indicateurs (non fixées par le plan).
- Hébergement, nom de domaine, dépôt Git.
- Logo COSEF : version basse résolution, à remplacer par un fichier officiel si possible.
