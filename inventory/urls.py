from django.urls import path
from . import views
from django.views.generic import TemplateView

urlpatterns = [
    # Główne
    path('', views.index, name='index'),
    path('szukaj/', views.search_view, name='search'),
    path('finansowanie/', views.financing_view, name='financing'),
    path('kontakt/', views.contact_view, name='contact'),
    path('pomoc/', views.help_view, name='help'),
    path('polityka-prywatnosci/', TemplateView.as_view(template_name="inventory/legal/privacy.html"), name='privacy_policy'),
    path('regulamin/', TemplateView.as_view(template_name="inventory/legal/terms.html"), name='terms'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('crm/leads/', views.lead_list, name='lead_list'),
    path('crm/leads/<int:pk>/', views.lead_detail, name='lead_detail'),
    path('dashboard/raport-excel/', views.export_sales_excel, name='export_sales_excel'),

    # Pojazdy
    path('oferta/lista/', views.vehicle_list, name='vehicle_list'),
    path('oferta/<slug:slug>/', views.vehicle_detail, name='vehicle_detail'),
    path('marka/<str:brand_name>/', views.brand_view, name='brand_view'),
    
    # Ajax
    path('ajax/load-models/', views.load_models, name='ajax_load_models'), 

    # PDFy
    path('oferta/<slug:slug>/umowa/', views.generate_agreement_pdf, name='generate_agreement_pdf'),
    path('oferta/<slug:slug>/faktura/', views.generate_invoice_pdf, name='generate_invoice_pdf'),
    path('oferta/<slug:slug>/pdf/', views.generate_offer_pdf, name='generate_offer_pdf'),
    path('oferta/<slug:slug>/ulubione/', views.toggle_favorite, name='toggle_favorite'),
    path('konta/moje-ulubione/', views.favorite_list, name='favorite_list'),
    #path('vehicle/<slug:slug>/pdf/', views.generate_vehicle_pdf, name='vehicle_pdf'),
]