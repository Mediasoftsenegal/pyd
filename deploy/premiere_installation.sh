#!/bin/bash
# Première installation sur cPanel (CloudLinux). Idempotent : peut être relancé sans danger.
# Lancé par le workflow GitHub « Déployer sur cPanel » ; peut aussi être lancé à la main en SSH.
set -euo pipefail
DOMAINE="${DOMAINE:-pyd.brandstageafrica.com}"
RACINE_DOMAINE="${RACINE_DOMAINE:-brandstageafrica.com}"
SOUS="${DOMAINE%%.$RACINE_DOMAINE}"
APP="${APP:-bsa_aecid}"
CPUSER="$(whoami)"
cd "$HOME"

echo "== 1. Sous-domaine $DOMAINE"
if uapi --output=jsonpretty DomainInfo list_domains | grep -q "\"$DOMAINE\""; then
  echo "existe déjà"
else
  uapi SubDomain addsubdomain domain="$SOUS" rootdomain="$RACINE_DOMAINE" dir="$DOMAINE" | grep -E "status|errors" -A2
fi

echo "== 2. Base MySQL"
BASE="${CPUSER}_pyd"
UTIL="${CPUSER}_pyd"
if [ ! -f "$APP/.env" ]; then
  MDP="$(python3 -c 'import secrets;print(secrets.token_urlsafe(24))')"
  uapi Mysql create_database name="$BASE" | grep -E "status|errors" -A2 || true
  uapi Mysql create_user name="$UTIL" password="$MDP" | grep -E "status|errors" -A2 || true
  uapi Mysql set_privileges_on_database user="$UTIL" database="$BASE" privileges=ALL%20PRIVILEGES | grep -E "status|errors" -A2 || true
  mkdir -p "$APP"
  umask 077
  cat > "$APP/.env" <<ENV
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=$(python3 -c 'import secrets;print(secrets.token_urlsafe(50))')
DJANGO_ALLOWED_HOSTS=$DOMAINE
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAINE
SITE_URL=https://$DOMAINE
MYSQL_DB=$BASE
MYSQL_USER=$UTIL
MYSQL_PASSWORD=$MDP
MYSQL_HOST=localhost
ENV
  echo ".env créé (secrets générés sur le serveur, jamais dans Git)"
else
  echo ".env existe déjà : base et secrets conservés"
fi

echo "== 3. Application Python (Setup Python App)"
if cloudlinux-selector get --json --interpreter python 2>/dev/null | grep -q "\"$APP\""; then
  echo "existe déjà"
else
  VERSION="$(cloudlinux-selector get --json --interpreter python | python3 -c '
import json,sys
d=json.load(sys.stdin)
v=[x["version"] for x in d.get("available_versions",{}).values() if x.get("enabled") and x["version"].split(".")[:2]>=["3","10"]] if isinstance(d.get("available_versions"),dict) else []
v=v or [x for x in d.get("available_versions",{})]
print(sorted(v,key=lambda s:[int(p) for p in s.split(".")[:2]])[-1])')"
  echo "Python $VERSION"
  cloudlinux-selector create --json --interpreter python --version "$VERSION" \
    --app-root "$APP" --domain "$DOMAINE" --app-uri "/" \
    --startup-file passenger_wsgi.py --entry-point application
fi

echo "== 4. Certificat HTTPS (AutoSSL)"
uapi SSL start_autossl_check 2>/dev/null | grep -E "status" || echo "AutoSSL indisponible : à lancer dans cPanel > SSL/TLS Status"
