from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db import models
from django.forms import CheckboxSelectMultiple

# Importujemy wszystkie Twoje modele
from .models import (
    CarMake, CarModel, FuelType, GearboxType, BodyType, DriveType, 
    Branch, Vehicle, VehicleImage, Lead, VehicleEquipment, EquipmentCategory
)

# --- REJESTRACJA PROSTYCH SŁOWNIKÓW ---
admin.site.register(FuelType)
admin.site.register(GearboxType)
admin.site.register(BodyType)
admin.site.register(DriveType)
admin.site.register(Branch)

# --- 1. KATEGORIE WYPOSAŻENIA (NOWOŚĆ) ---
@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order')
    list_editable = ('order',)  # Pozwala zmieniać kolejność bez wchodzenia w edycję
    ordering = ('order',)

# --- 2. ELEMENTY WYPOSAŻENIA ---
@admin.register(VehicleEquipment)
class VehicleEquipmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)
    ordering = ('category__order', 'name')

# --- 3. MARKI SAMOCHODÓW ---
@admin.register(CarMake)
class CarMakeAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'logo_preview')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" style="max-height: 30px;" />', obj.logo.url)
        return "-"
    logo_preview.short_description = "Logo"

# --- 4. MODELE SAMOCHODÓW ---
@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'make')
    list_filter = ('make',)
    search_fields = ('name', 'make__name')

# --- 5. ZDJĘCIA W EDYCJI POJAZDU (INLINE) ---
class VehicleImageInline(admin.TabularInline):
    model = VehicleImage
    extra = 5  # Od razu 5 pustych miejsc na zdjęcia
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 100px; border-radius: 4px;" />', obj.image.url)
        return ""
    image_preview.short_description = "Podgląd"

# --- 6. GŁÓWNY PANEL POJAZDU (CMS) ---
@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    # --- ZMIANA TUTAJ: Dodałem 'status' do tej listy ---
    list_display = ('main_image_thumbnail', 'title_display', 'price', 'year', 'is_featured', 'status', 'admin_actions')
    
    # Te pola są edytowalne na liście (muszą być też w list_display!)
    list_editable = ('is_featured', 'price', 'status')
    
    list_filter = ('status', 'make', 'fuel_type', 'year')
    search_fields = ('title', 'vin', 'make__name', 'model__name')
    readonly_fields = ('slug', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Podstawowe informacje', {
            'fields': (('make', 'model'), 'year', 'vin', 'branch', 'caretaker')
        }),
        ('Status i Cena', {
            'fields': ('status', 'price', 'purchase_price', 'invoice_type')
        }),
        ('Dane techniczne', {
            'fields': (('mileage', 'capacity', 'power'), ('fuel_type', 'gearbox', 'body_type', 'drive_type'))
        }),
        ('Wyposażenie', {
            'description': 'Zaznacz elementy wyposażenia pojazdu.',
            'fields': ('equipment',)
        }),
        ('Marketing - SEO', {
            'fields': ('title', 'slug', 'is_featured') 
        }),
        ('Opis Pojazdu', {
            'fields': ('description',) 
        }),
        ('Zdjęcie Główne', {
            'fields': ('main_image',)
        }),
    )
    
    inlines = [VehicleImageInline]

    def main_image_thumbnail(self, obj):
        if obj.main_image:
            return format_html('<img src="{}" style="width: 80px; height: 50px; object-fit: cover; border-radius: 4px;" />', obj.main_image.url)
        return "Brak"
    main_image_thumbnail.short_description = "Zdjęcie"

    def title_display(self, obj):
        return f"{obj.make} {obj.model} ({obj.year})"
    title_display.short_description = "Pojazd"

    def admin_actions(self, obj):
        return format_html(
            '<a class="button" href="{}">Podgląd</a>&nbsp;'
            '<a class="button" href="{}">PDF</a>',
            obj.get_absolute_url(),
            reverse('generate_offer_pdf', args=[obj.slug])
        )
    admin_actions.short_description = "Szybkie akcje"

    # --- AKCJE MASOWE (LISTA ROZWIJANA) ---
    actions = ['make_sold', 'make_reserved', 'make_available']

    @admin.action(description='Zmień status na: SPRZEDANY')
    def make_sold(self, request, queryset):
        queryset.update(status='SOLD')
        self.message_user(request, "Oznaczono wybrane auta jako Sprzedane.")

    @admin.action(description='Zmień status na: ZAREZERWOWANY')
    def make_reserved(self, request, queryset):
        queryset.update(status='RESERVED')
        self.message_user(request, "Oznaczono wybrane auta jako Zarezerwowane.")

    @admin.action(description='Zmień status na: NA PLACU')
    def make_available(self, request, queryset):
        queryset.update(status='ON_YARD')
        self.message_user(request, "Przywrócono wybrane auta na plac.")

# --- 7. ZAPYTANIA KLIENTÓW (LEADY) ---
@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'status_colored', 'first_name', 'phone', 'vehicle_link')
    list_filter = ('status', 'created_at')
    search_fields = ('phone', 'email', 'last_name')
    readonly_fields = ('created_at', 'vehicle')

    def status_colored(self, obj):
        colors = {'NEW': 'green', 'CONTACTED': 'orange', 'CLOSED': 'gray'}
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(obj.status, 'black'), obj.get_status_display()
        )
    status_colored.short_description = "Status"

    def vehicle_link(self, obj):
        if obj.vehicle:
            return format_html('<a href="/admin/inventory/vehicle/{}/change/">{}</a>', obj.vehicle.id, obj.vehicle)
        return "Pojazd usunięty"
    vehicle_link.short_description = "Dotyczy auta"