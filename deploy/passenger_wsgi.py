"""Pour un hébergement mutualisé cPanel (« Setup Python App », Phusion Passenger).
Copier ce fichier à la racine du projet (à côté de manage.py) et définir les variables
d'environnement de .env.example dans l'interface cPanel."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ.setdefault("DJANGO_DEBUG", "False")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
