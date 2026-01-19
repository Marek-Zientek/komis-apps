from django.urls import path
from . import views

urlpatterns = [
    # Strona główna
    path('', views.index, name='index'),
    
    # --- NOWE ŚCIEŻKI (DODAJ TE LINIE) ---
    path('pomoc/', views.help_view, name='help'),
    path('kontakt/', views.contact_view, name='contact'), 
    path('finansowanie/', views.financing_view, name='financing'),
    # -------------------------------------

    # Wyszukiwanie i Lista
    path('szukaj/', views.search_view, name='search'),
    
    # AJAX (ładowanie modeli)
    path('ajax/load-models/', views.load_models, name='ajax_load_models'),

    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # PDFy
    path('pojazd/<slug:slug>/oferta-pdf/', views.generate_offer_pdf, name='generate_offer_pdf'),
    path('pojazd/<slug:slug>/umowa-pdf/', views.generate_agreement_pdf, name='agreement_pdf'),

    # Szczegóły pojazdu
    path('oferta/<slug:slug>/', views.vehicle_detail, name='vehicle_detail'),
    
    # SEO Landing Pages (To musi być na końcu, żeby nie "kradło" innych adresów)
    path('samochody/<str:brand_name>/', views.brand_view, name='brand_view'),

    path('pojazdy/', views.vehicle_list, name='vehicle_list'),

    
]