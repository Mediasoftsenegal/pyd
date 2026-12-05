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
echo "Déploiement terminé : $(date)"
