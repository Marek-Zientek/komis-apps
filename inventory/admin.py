from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import *
from .models import Reservation # Dopisz Reservation do importów na górze!

# --- 1. PROFIL HANDLOWCA (INLINE) ---
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil Handlowca (Telefon, Zdjęcie)'

admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)

# --- 2. KONFIGURACJA SŁOWNIKÓW (Z WYSZUKIWARKĄ) ---

@admin.register(CarMake)
class CarMakeAdmin(admin.ModelAdmin):
    search_fields = ['name'] # Pozwala szukać marki
    list_display = ['name', 'slug']

@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    search_fields = ['name', 'make__name'] # Pozwala szukać po nazwie modelu I marki
    list_display = ['make', 'name']
    list_filter = ['make'] # Filtr marek po prawej stronie
    autocomplete_fields = ['make'] # Ułatwia wybór marki przy edycji modelu

# Pozostałe proste słowniki
admin.site.register(Branch)
admin.site.register(FuelType)
admin.site.register(GearboxType)
admin.site.register(BodyType)
admin.site.register(DriveType)
admin.site.register(EquipmentCategory)
admin.site.register(VehicleEquipment)
admin.site.register(Lead)

# --- 3. KONFIGURACJA POJAZDU (NAPRAWIONY WYBÓR MODELI) ---
class VehicleImageInline(admin.TabularInline):
    model = VehicleImage
    extra = 3

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    inlines = [VehicleImageInline]
    list_display = ('title', 'price', 'status', 'get_caretaker_name', 'created_at')
    list_filter = ('status', 'caretaker', 'branch', 'make')
    
    
    
    search_fields = ('title', 'vin', 'description')
    readonly_fields = ('slug', 'created_at', 'updated_at')

    # --- ZMIANA: Dodajemy nasz skrypt JS ---
    class Media:
        js = ('js/admin_dep.js',)

    def get_caretaker_name(self, obj):
        if obj.caretaker:
            return obj.caretaker.get_full_name() or obj.caretaker.username
        return "-"
    get_caretaker_name.short_description = "Opiekun"

    def save_model(self, request, obj, form, change):
        if not obj.caretaker and not request.user.is_superuser:
            obj.caretaker = request.user
        super().save_model(request, obj, form, change)



@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'client_name', 'status', 'valid_until', 'caretaker')
    list_filter = ('status', 'caretaker', 'created_at')
    search_fields = ('client_name', 'vehicle__title')
    date_hierarchy = 'created_at'