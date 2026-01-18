from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Vehicle, CarMake

# Mapa dla wszystkich aut (Dynamiczna)
class VehicleSitemap(Sitemap):
    changefreq = "daily"  # Jak często Google ma sprawdzać (codziennie)
    priority = 0.9        # Ważność (0.0 do 1.0)

    def items(self):
        # Zwracamy tylko auta dostępne i zarezerwowane (bez sprzedanych)
        return Vehicle.objects.exclude(status='SOLD').order_by('-created_at')

    def lastmod(self, obj):
        return obj.updated_at

# Mapa dla stron statycznych (Główna, Kontakt)
class StaticViewSitemap(Sitemap):
    priority = 0.5
    changefreq = "weekly"

    def items(self):
            # Używamy nowych, krótszych nazw z urls.py
            return ['index', 'contact', 'search', 'financing']

    def location(self, item):
        return reverse(item)

# Mapa dla Landing Pages marek (np. /samochody/audi/)
class BrandSitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return CarMake.objects.all()

    def location(self, obj):
        return reverse('brand_view', args=[obj.slug])