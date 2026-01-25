from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from inventory.sitemaps import VehicleSitemap, StaticViewSitemap, BrandSitemap
from django.contrib.auth import views as auth_views
from inventory import views as inventory_views

sitemaps = {
    'vehicles': VehicleSitemap,
    'static': StaticViewSitemap,
    'brands': BrandSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('inventory.urls')),
    path('strona/', include('pages.urls')),

    # --- SITEMAP.XML ---
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),

    # --- SYSTEM LOGOWANIA I REJESTRACJI ---
    # Logowanie (korzystamy z gotowca Django)
    path('konta/logowanie/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('konta/wyloguj/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Rejestracja (nasz własny widok)
    path('konta/rejestracja/', inventory_views.register_view, name='register'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)