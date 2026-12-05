#!/bin/bash
# Diagnostic sans secret : noms de fichiers, directives Passenger, applications Python déclarées.
cd "$HOME"
echo "== ~/public_html/pyd"; ls -la public_html/pyd 2>&1 | awk '{print $5, $NF}' | head -30
echo "== .htaccess (Passenger)"; grep -hi passenger public_html/pyd/.htaccess pyd.brandstageafrica.com/.htaccess 2>/dev/null | grep -vi password
echo "== passenger_wsgi.py servi (début)"; head -c 200 public_html/pyd/passenger_wsgi.py 2>/dev/null; echo
echo "== applications Python"; cloudlinux-selector get --json --interpreter python 2>&1 | python3 -c '
import json,sys
d=json.load(sys.stdin)
for root,a in (d.get("users",{}).get("'"$(whoami)"'",{}).get("applications",{}) or {}).items():
    print(root, "|", a.get("domain"), a.get("app_uri"), "|", a.get("python_version"), "|", a.get("startup_file"), a.get("entry_point"), "|", a.get("app_status"))
' 2>&1 | head -20
echo "== ~/bsa_aecid"; ls ~/bsa_aecid | tr "\n" " "; echo; echo "== processus"; ps -u "$(whoami)" -o pid,etime,args | grep -i -E "python|passenger" | grep -v grep | cut -c1-150
echo "== racine du sous-domaine"; ls -la "$HOME/pyd.brandstageafrica.com" 2>&1 | awk '{print $5, $NF}' | head -20
echo "== .htaccess racine (sans mot de passe)"; grep -vi -E "password|secret|key" "$HOME/pyd.brandstageafrica.com/.htaccess" 2>/dev/null | head -40
echo "== réponses locales"; for u in /fr/ /fr/activites/ /fr/projet/; do printf "%s " "$u"; curl -s -m 20 "https://pyd.brandstageafrica.com$u" | head -c 60 | tr "\n" " "; echo; done
