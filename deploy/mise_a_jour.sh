#!/bin/bash
# Mise à jour du code déjà envoyé dans ~/bsa_aecid : dépendances, base, fichiers statiques, redémarrage.
set -euo pipefail
APP="${APP:-bsa_aecid}"
cd "$HOME/$APP"
ACTIVATE="$(ls -d "$HOME"/virtualenv/"$APP"/*/bin/activate | sort -V | tail -1)"
# shellcheck disable=SC1090
source "$ACTIVATE"
pip install -q --upgrade pip
pip install -q -r requirements.txt
python manage.py migrate --noinput
python manage.py collectstatic --noinput -v0
python manage.py check --deploy || true
mkdir -p tmp && touch tmp/restart.txt
# Arrêt des processus de l application (LiteSpeed lswsgi ou Passenger) : relancés neufs à la requête suivante.
pkill -u "$(whoami)" -f "virtualenv/$APP/|$APP/passenger_wsgi.py" && echo "Processus de l'application relancés" || echo "Aucun processus actif"
# Redémarrage de l'application réellement servie par Passenger (lue dans le .htaccess du sous-domaine)
DOMAINE="${DOMAINE:-pyd.brandstageafrica.com}"
for ht in "$HOME/$DOMAINE/.htaccess" "$HOME/public_html/$DOMAINE/.htaccess" "$HOME/public_html/pyd/.htaccess"; do
  [ -f "$ht" ] || continue
  RACINE="$(grep -m1 -i '^PassengerAppRoot' "$ht" | awk '{print $2}' | tr -d '"')"
  echo "Passenger ($ht) : racine = ${RACINE:-non trouvée}"
  if [ -n "$RACINE" ]; then
    mkdir -p "$RACINE/tmp" && touch "$RACINE/tmp/restart.txt"
    cloudlinux-selector restart --json --interpreter python --app-root "${RACINE#$HOME/}" 2>&1 | head -c 300; echo
    [ "$RACINE" = "$HOME/$APP" ] || echo "ATTENTION : le site est servi depuis $RACINE et non depuis ~/$APP"
  fi
done
# Dernière erreur Python du journal (type seulement : le dépôt est public, on n'affiche pas le détail)
for f in stderr.log ../logs/*.log; do [ -f "$f" ] && grep -hE "^[A-Za-z_.]+(Error|Exception):" "$f" | tail -3 | cut -c1-160; done 2>/dev/null || true
echo "Déploiement terminé : $(date)"
