import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-!nq(g+3p+_8czuk9i3ard#ou%1rs_&o==b+pgq!#_#skwiy%zq'
DEBUG = True
ALLOWED_HOSTS = ['drupeo.pl', 'www.drupeo.pl', 'localhost', '127.0.0.1']

INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',
    'ckeditor',
    'smart_selects',
    'inventory',
    'pages',
    'sass_processor',
    'compressor',
    'django.contrib.humanize',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'drupeopl_komis',
        'USER': 'drupeopl_komis',
        'PASSWORD': 'b5tLBNxbkNksNGf887fD',
        'HOST': 'localhost',
        'PORT': '',
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4',
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'pl'
TIME_ZONE = 'Europe/Warsaw'
USE_I18N = True
USE_TZ = True

# --- PLIKI STATYCZNE I MEDIA ---
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'public_static'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# --- EMAIL (Aktualnie tryb testowy - konsola) ---
# Aby wysyłać prawdziwe maile, ZAKOMENTUJ linię 'console' i ODKOMENTUJ 'smtp'
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend' 
# --- KONFIGURACJA EMAIL (PRODUKCJA - SMTP) ---

# 1. Zmieniamy backend na SMTP (prawdziwa wysyłka)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend' 
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  <-- To zakomentuj lub usuń

# 2. Konfiguracja serwera (dla hostingu z SSL na porcie 465)
EMAIL_HOST = 'mail.drupeo.pl'       # Zazwyczaj to nazwa domeny lub mail.drupeo.pl (sprawdź w panelu hostingu)
EMAIL_PORT = 465
EMAIL_USE_TLS = False          # Dla portu 465 TLS musi być False
EMAIL_USE_SSL = True           # A SSL True

# 3. Dane logowania (Te, które podałeś w pliku)
EMAIL_HOST_USER = 'marek.zientek@drupeo.pl'
EMAIL_HOST_PASSWORD = '^5WG4y@PLUQElIa$R4n8v33fV9Un!#&2' 

# 4. Nadawca i Odbiorca
DEFAULT_FROM_EMAIL = 'Drupeo Powiadomienia <marek.zientek@drupeo.pl>'
CONTACT_EMAIL = 'marek.zientek@drupeo.pl' # Tu przyjdą powiadomienia o nowych leadach

EMAIL_TIMEOUT = 10

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Inne ustawienia
USE_DJANGO_JQUERY = True
JQUERY_URL = False

SASS_PROCESSOR_ROOT = os.path.join(BASE_DIR, 'static')
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
    'sass_processor.finders.CssFinder',
    'compressor.finders.CompressorFinder',
]

CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'Full',
        'height': 400,
        'width': '100%',
        'tabSpaces': 4,
        'forcePasteAsPlainText': True,
        'toolbar_Full': [
            ['Styles', 'Format', 'Font', 'FontSize'],
            ['Bold', 'Italic', 'Underline', 'Strike', 'Subscript', 'Superscript', '-', 'RemoveFormat'],
            ['NumberedList', 'BulletedList', '-', 'Outdent', 'Indent', '-', 'Blockquote', 'CreateDiv', '-', 'JustifyLeft', 'JustifyCenter', 'JustifyRight', 'JustifyBlock'],
            ['Link', 'Unlink', 'Anchor'],
            ['Image', 'Flash', 'Table', 'HorizontalRule', 'Smiley', 'SpecialChar'],
            ['TextColor', 'BGColor'],
            ['Maximize', 'ShowBlocks', '-', 'Source', 'Preview']
        ],
    },
}

JAZZMIN_SETTINGS = {
    "site_title": "Drupeo Komis",
    "site_header": "Panel Zarządzania",
    "site_brand": "Drupeo Komis",
    "welcome_sign": "Witaj w systemie sprzedaży!",
    "copyright": "Drupeo.pl",
    "search_model": ["inventory.Vehicle", "auth.User"],
    "topmenu_links": [
        {"name": "Strona Główna", "url": "index", "permissions": ["auth.view_user"]},
        {"name": "CENTRUM POMOCY", "url": "help", "permissions": ["auth.view_user"], "new_window": True},
    ],
    "custom_links": {
        "inventory": [
            {
                "name": "📊 PANEL ZARZĄDU", 
                "url": "dashboard", 
                "icon": "fas fa-chart-line",
                "permissions": ["auth.view_user"]
            },
            # --- DODAJEMY TO PONIŻEJ ---
            {
                "name": "📥 SKRZYNKA ODBIORCZA", 
                "url": "lead_list", 
                "icon": "fas fa-inbox",
                "permissions": ["inventory.view_lead"] # Widoczne dla osób, które mogą widzieć leady
            }
        ]
    },
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "inventory.Vehicle": "fas fa-car",
        "inventory.Brand": "fas fa-building",
        "inventory.CarMake": "fas fa-tag",
        "inventory.CarModel": "fas fa-list",
        "inventory.Lead": "fas fa-comments",
        "inventory.Reservation": "fas fa-calendar-check",
        "inventory.Branch": "fas fa-map-marker-alt",
    },
    "order_with_respect_to": ["inventory", "inventory.Vehicle", "inventory.Lead", "inventory.Reservation", "auth"],
    "show_ui_builder": True,
}

JAZZMIN_UI_TWEAKS = {
    "theme": "flatly",
    "dark_mode_theme": "darkly",
}

# --- USTAWIENIA LOGOWANIA ---

# Gdzie przenieść po poprawnym zalogowaniu? -> Na stronę główną
LOGIN_REDIRECT_URL = 'index'

# Gdzie przenieść po wylogowaniu? -> Na stronę główną
LOGOUT_REDIRECT_URL = 'index'

# Adres strony logowania (to już masz dobrze, ale dla pewności)
LOGIN_URL = 'login'