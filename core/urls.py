from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Importy do sitemapy
from django.contrib.sitemaps.views import sitemap
from inventory.sitemaps import VehicleSitemap, StaticViewSitemap, BrandSitemap

sitemaps = {
    'vehicles': VehicleSitemap,
    'static': StaticViewSitemap,
    'brands': BrandSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('inventory.urls')),

    # --- SITEMAP.XML ---
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)