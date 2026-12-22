#!/bin/bash
# Mise à jour du code déjà envoyé dans ~/bsa_aecid : dépendances, base, fichiers statiques, redémarrage.
set -euo pipefail
APP="${APP:-bsa_aecid}"
cd "$HOME/$APP"
# Le fichier .env (clé Django, mot de passe MySQL) reste lisible par le seul compte cPanel.
[ -f .env ] && chmod 600 .env
ACTIVATE="$(ls -d "$HOME"/virtualenv/"$APP"/*/bin/activate | sort -V | tail -1)"
# shellcheck disable=SC1090
source "$ACTIVATE"
pip install -q --upgrade pip
pip install -q -r requirements.txt
# Fichiers statiques d'abord, migrations ensuite : une activité ajoutée par migration
# n'est visible qu'une fois ses photos dans le manifeste (relance des processus juste après).
python manage.py collectstatic --noinput -v0
# collectstatic ne supprime jamais rien : une vidéo retirée de static/video/ (passée sur YouTube)
# resterait servie depuis staticfiles/. On retire ses copies (nom.mp4, nom.<hash>.mp4, .gz, .br).
if [ -d staticfiles/video ]; then
  for f in staticfiles/video/*.mp4*; do
    [ -e "$f" ] || continue
    nom="$(basename "$f")"
    [ -e "static/video/${nom%%.*}.mp4" ] || { rm -f "$f"; echo "Vidéo retirée : $nom"; }
  done
fi
python manage.py migrate --noinput
python manage.py check --deploy || true
mkdir -p tmp && touch tmp/restart.txt
# Arrêt des processus de l application (LiteSpeed lswsgi ou Passenger) : relancés neufs à la requête suivante.
pkill -u "$(whoami)" -f "virtualenv/$APP/|$APP/passenger_wsgi.py" && echo "Processus de l'application relancés" || echo "Aucun processus actif"
# Racine web du sous-domaine (cPanel l'a créée dans public_html/pyd).
# Son bloc Passenger doit pointer vers ~/bsa_aecid : si l'application de démonstration
# « It works! » de cPanel a été relancée ou recréée, cPanel réécrit ce bloc. On le rétablit ici.
DOCROOT="${DOCROOT:-$HOME/public_html/pyd}"
PY="$(dirname "$ACTIVATE")/python"
if [ -d "$DOCROOT" ]; then
  python3 - "$DOCROOT/.htaccess" "$HOME/$APP" "$PY" <<'PYEOF'
import os, re, sys, tempfile


def ecrire(chemin, contenu):
    """Écriture atomique : fichier temporaire puis renommage, jamais de .htaccess tronqué."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(chemin), prefix=".htaccess.")
    with os.fdopen(fd, "w") as f:
        f.write(contenu)
    if os.path.exists(chemin):
        os.chmod(tmp, os.stat(chemin).st_mode & 0o777)
    else:
        os.chmod(tmp, 0o644)
    os.replace(tmp, chemin)

ht, racine, py = sys.argv[1:]
debut = "# DO NOT REMOVE. CLOUDLINUX PASSENGER CONFIGURATION BEGIN"
fin = "# DO NOT REMOVE. CLOUDLINUX PASSENGER CONFIGURATION END"
bloc = f'{debut}\nPassengerAppRoot "{racine}"\nPassengerBaseURI "/"\nPassengerPython "{py}"\n{fin}'
txt = open(ht).read() if os.path.exists(ht) else ""
if debut in txt and fin in txt:
    nouveau = re.sub(re.escape(debut) + r".*?" + re.escape(fin), lambda m: bloc, txt, flags=re.S)
else:
    nouveau = bloc + "\n" + txt
if nouveau != txt:
    ecrire(ht, nouveau)
    print("Bloc Passenger rétabli vers l'application du projet")
else:
    print("Bloc Passenger déjà correct")
# Redirection permanente http:// -> https:// au niveau du serveur web (avant même Django).
# Pas de proxy devant le serveur : on ne se fie qu'à %{HTTPS}, jamais à un en-tête envoyé par le client.
debut_h, fin_h = "# BEGIN BSA HTTPS", "# END BSA HTTPS"
bloc_h = (f"{debut_h}\n<IfModule mod_rewrite.c>\nRewriteEngine On\nRewriteCond %{{HTTPS}} off\n"
          f"RewriteCond %{{REQUEST_URI}} !^/\\.well-known/\n"
          f"RewriteRule ^ https://%{{HTTP_HOST}}%{{REQUEST_URI}} [R=301,L]\n</IfModule>\n"
          # Compression des pages HTML (les fichiers statiques sont déjà compressés par WhiteNoise)
          f"<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/plain text/xml application/xml "
          f"application/json application/manifest+json\n</IfModule>\n{fin_h}")
txt = open(ht).read()
if debut_h in txt and fin_h in txt:
    nouveau = re.sub(re.escape(debut_h) + r".*?" + re.escape(fin_h), lambda m: bloc_h, txt, flags=re.S)
else:
    # Bloc absent ou incomplet (marqueur orphelin) : on retire les marqueurs restants et on le réécrit.
    reste = "\n".join(l for l in txt.splitlines() if l.strip() not in (debut_h, fin_h))
    nouveau = bloc_h + "\n" + reste + ("\n" if reste else "")
if nouveau != txt:
    ecrire(ht, nouveau)
    print("Redirection HTTPS ajoutée au .htaccess")
PYEOF
fi
# Arrêt de tout processus restant de l'application de démonstration
pkill -u "$(whoami)" -f "public_html/pyd/passenger_wsgi.py" && echo "Application de démonstration arrêtée" || true
printf "Contrôle http:// : "; curl -s -o /dev/null -m 30 -w "%{http_code} vers %{redirect_url}\n" "http://pyd.brandstageafrica.com/fr/" || echo "injoignable"
printf "Contrôle compression : "; curl -s -o /dev/null -m 30 -H "Accept-Encoding: gzip, br" -w "%{size_download} octets transférés\n" -D - "https://pyd.brandstageafrica.com/fr/" | grep -i "^content-encoding" || echo "aucune compression"
printf "Contrôle HSTS : "; curl -sI -m 30 "https://pyd.brandstageafrica.com/fr/" | grep -i "^strict-transport-security" || echo "absent"
for u in /fr/ /fr/activites/ /fr/confidentialite/; do printf "Contrôle %s : " "$u"; curl -s -m 30 "https://pyd.brandstageafrica.com$u" | grep -o -m1 "<title>[^<]*" || echo "réponse inattendue"; done
# Dernière erreur Python du journal (type seulement : le dépôt est public, on n'affiche pas le détail)
for f in stderr.log ../logs/*.log; do [ -f "$f" ] && grep -hE "^[A-Za-z_.]+(Error|Exception):" "$f" | tail -3 | cut -c1-160; done 2>/dev/null || true
echo "Déploiement terminé : $(date)"
