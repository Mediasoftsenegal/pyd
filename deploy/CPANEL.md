# Mise en ligne sur cPanel : pyd.brandstageafrica.com

Les libellés de menu peuvent varier légèrement selon l'hébergeur et la langue de cPanel.
Prérequis : l'offre doit proposer « Setup Python App » (Application Python). Si ce menu
n'existe pas, l'hébergeur ne permet pas Django sur cette offre : il faut le lui demander.

## 1. Créer le sous-domaine
cPanel > Domaines (ou « Sous-domaines ») > Créer : `pyd` sur `brandstageafrica.com`.
Racine du document : laisser la valeur proposée (ex. `public_html/pyd` ou `pyd.brandstageafrica.com`).
Si le DNS du domaine est géré ailleurs que chez l'hébergeur, ajouter chez ce gestionnaire
un enregistrement A `pyd` vers l'adresse IP du serveur cPanel.

## 2. HTTPS
cPanel > SSL/TLS Status : lancer AutoSSL pour `pyd.brandstageafrica.com`
(certificat gratuit ; quelques minutes après la création du sous-domaine).

## 3. Base de données MySQL
cPanel > Bases de données MySQL :
- créer une base (ex. `compte_bsaaecid`), un utilisateur avec un mot de passe fort ;
- ajouter l'utilisateur à la base avec TOUS LES PRIVILÈGES.
Noter le nom complet (cPanel ajoute un préfixe `compte_`).

## 4. Envoyer le code
cPanel > Gestionnaire de fichiers : dans le dossier personnel (PAS dans public_html),
créer `bsa_aecid`, y téléverser `bsa_aecid_v2.zip` et l'extraire. On doit obtenir
`~/bsa_aecid/manage.py`. Copier `deploy/passenger_wsgi.py` à côté de `manage.py`.

## 5. Créer l'application Python
cPanel > Setup Python App > Create Application :
- Python version : 3.12 (ou 3.11 ; 3.10 minimum) ;
- Application root : `bsa_aecid` ;
- Application URL : `pyd.brandstageafrica.com` ;
- Application startup file : `passenger_wsgi.py` ; Entry point : `application`.
Dans « Environment variables », ajouter :

| Nom | Valeur |
|---|---|
| DJANGO_DEBUG | False |
| DJANGO_SECRET_KEY | une longue chaîne aléatoire (50 caractères ou plus) |
| DJANGO_ALLOWED_HOSTS | pyd.brandstageafrica.com |
| DJANGO_CSRF_TRUSTED_ORIGINS | https://pyd.brandstageafrica.com |
| SITE_URL | https://pyd.brandstageafrica.com |
| MYSQL_DB | nom complet de la base |
| MYSQL_USER | nom complet de l'utilisateur |
| MYSQL_PASSWORD | mot de passe |
| MYSQL_HOST | localhost |

Enregistrer (Save), puis dans « Configuration files » : saisir `requirements.txt` et cliquer « Run Pip Install ».

## 6. Préparer la base et les fichiers
En haut de la page de l'application, cPanel affiche une commande du type
`source /home/compte/virtualenv/bsa_aecid/3.12/bin/activate && cd /home/compte/bsa_aecid`.
La copier dans cPanel > Terminal, puis :

    python manage.py check --deploy
    python manage.py migrate
    python manage.py collectstatic --noinput
    python manage.py createsuperuser
    python manage.py importer_tableau Tableau_de_bord_BSA_AECID_v2.xlsx   # fichier téléversé dans ~/bsa_aecid

Sans Terminal : demander l'accès SSH à l'hébergeur, ou faire l'import du classeur depuis
la page /fr/suivi/ une fois le site en ligne (migrate et createsuperuser restent nécessaires).

## 7. Démarrer et vérifier
Setup Python App > Restart. Puis vérifier :
- https://pyd.brandstageafrica.com/ ouvre /fr/ ; le bouton ES bascule en espagnol ;
- https://pyd.brandstageafrica.com/admin/ : connexion avec le compte créé ;
- https://pyd.brandstageafrica.com/fr/suivi/ : tableau de bord et QR code
  (le QR doit afficher l'adresse https://pyd.brandstageafrica.com/q/).

Après chaque mise à jour du code : remplacer les fichiers, `migrate`, `collectstatic`, puis Restart.

## En cas d'erreur
- Page « Bad Request (400) » : DJANGO_ALLOWED_HOSTS mal saisi.
- Erreur au démarrage sur DJANGO_SECRET_KEY : la variable manque.
- Erreur MySQL « version » : Django 5.2 exige MySQL 8.0.11+ ou MariaDB 10.5+ ;
  sinon, demander une version récente à l'hébergeur.
- Le journal d'erreurs se trouve dans `~/bsa_aecid/stderr.log` ou dans cPanel > Erreurs.
