import sys
import os

# Dodajemy bieżący katalog do ścieżki Pythona
sys.path.append(os.getcwd())

# Wskazujemy ustawienia Django
os.environ['DJANGO_SETTINGS_MODULE'] = 'core.settings'

# Uruchamiamy aplikację
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()