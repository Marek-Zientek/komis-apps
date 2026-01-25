import requests # <--- Nowy import do API
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.contrib import messages
from .models import * # --- 1. PROFIL HANDLOWCA (INLINE) ---
from django.utils.html import format_html
from django.urls import reverse



class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil Handlowca (Telefon, Zdjęcie)'

try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)

# --- 2. KONFIGURACJA SŁOWNIKÓW ---

@admin.register(CarMake)
class CarMakeAdmin(admin.ModelAdmin):
    search_fields = ['name']
    list_display = ['name', 'slug']

@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    search_fields = ['name', 'make__name']
    list_display = ['make', 'name']
    list_filter = ['make']
    autocomplete_fields = ['make']

admin.site.register(Branch)
admin.site.register(FuelType)
admin.site.register(GearboxType)
admin.site.register(BodyType)
admin.site.register(DriveType)
admin.site.register(EquipmentCategory)
admin.site.register(VehicleEquipment)

# --- 3. FUNKCJA DEKODOWANIA VIN (AKCJA) ---
# inventory/admin.py

@admin.action(description='🔍 Pobierz dane z VIN (Marka, Model, Rok)')
def decode_vin_action(modeladmin, request, queryset):
    updated_count = 0
    
    for vehicle in queryset:
        if not vehicle.vin or len(vehicle.vin) != 17:
            messages.warning(request, f"Pominięto {vehicle.title} - błędna długość VIN.")
            continue
            
        try:
            url = f"https://vpic.nhtsa.dot.gov/api/vehicles/decodevin/{vehicle.vin}?format=json"
            # print(f"📡 Pytam API o VIN: {vehicle.vin}") # Opcjonalne: logowanie
            
            response = requests.get(url, timeout=10)
            data = response.json()
            results = data.get('Results', [])
            
            # Funkcja pomocnicza do wyciągania wartości
            def get_val(var_name):
                found = next((item for item in results if item['Variable'] == var_name), None)
                return found['Value'] if found and found['Value'] else None

            make_name = get_val('Make')
            model_name = get_val('Model')
            year_val = get_val('Model Year')

            # --- ZMIANA LOGIKI ---
            # Jeśli mamy chociaż MARKĘ, to aktualizujemy auto
            if make_name:
                make_obj, _ = CarMake.objects.get_or_create(name=make_name.upper())
                vehicle.make = make_obj
                
                # Model uzupełniamy TYLKO jeśli API go zwróciło
                if model_name:
                    model_obj, _ = CarModel.objects.get_or_create(make=make_obj, name=model_name.upper())
                    vehicle.model = model_obj
                else:
                    # Jeśli nie ma modelu (Twój przypadek z Audi), wysyłamy info do usera
                    messages.info(request, f"Dla {vehicle.vin} pobrano Markę i Rok, ale API nie rozpoznało Modelu (wybierz ręcznie).")
                
                # Rok
                if year_val:
                    try:
                        vehicle.year = int(year_val)
                    except ValueError:
                        pass
                
                vehicle.save()
                updated_count += 1
            else:
                messages.warning(request, f"API nie rozpoznało nawet marki dla {vehicle.vin}")

        except Exception as e:
            messages.error(request, f"Błąd przy {vehicle.vin}: {str(e)}")

    if updated_count > 0:
        messages.success(request, f"Zaktualizowano {updated_count} pojazdów.")


# --- 4. KONFIGURACJA POJAZDU ---

class VehicleImageInline(admin.TabularInline):
    model = VehicleImage
    extra = 3

class VehicleCostInline(admin.TabularInline):
    model = VehicleCost
    extra = 1
    fields = ('title', 'category', 'amount', 'date')

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    inlines = [VehicleImageInline, VehicleCostInline]
    list_display = ('title', 'price_display', 'status', 'get_caretaker_name', 'pdf_button', 'created_at')
    list_filter = ('status', 'caretaker', 'branch', 'make')
    search_fields = ('title', 'vin', 'description')
    readonly_fields = ('created_at', 'updated_at')
    actions = [decode_vin_action] # <--- Tutaj dodaliśmy naszą akcję VIN

    prepopulated_fields = {'slug': ('title',)}

    def price_display(self, obj):
        return f"{obj.price} PLN"
    price_display.short_description = "Cena"


    # NOWA METODA - PRZYCISK PDF
    def pdf_button(self, obj):
        url = reverse('vehicle_pdf', args=[obj.slug])
        return format_html('<a class="button" href="{}" target="_blank">🖨️ PDF</a>', url)
    
    pdf_button.short_description = "Oferta"
    pdf_button.allow_tags = True

    # Zestawy pól (Sekretariat traktujemy jak Handlowca - ukrywamy koszty)
    # Wewnątrz class VehicleAdmin(admin.ModelAdmin):

    # 1. Zestaw dla Handlowca (DODANO main_image)
    fieldsets_sales = (
        ('Podstawowe informacje', {
            'fields': ('title', 'slug', 'main_image', 'vin', 'status', 'caretaker', 'branch')
        }),
        ('Sprzedaż', {
            'fields': ('price', 'invoice_type'), 
        }),
        ('Dane automatyczne (VIN)', {
             'fields': ('make', 'model', 'year')
        }),
        ('Dane techniczne', {
            'fields': ('mileage', 'capacity', 'power', 'fuel_type', 'gearbox', 'drive_type', 'body_type', 'color', 'doors', 'seats')
        }),
        ('Opis i Wyposażenie', {
            'fields': ('description', 'is_featured', 'equipment')
        }),
    )

    # 2. Zestaw dla Zarządu (DODANO main_image)
    fieldsets_manager = (
        ('Podstawowe informacje', {
            'fields': ('title', 'slug', 'main_image', 'make', 'model', 'vin', 'status', 'caretaker', 'branch')
        }),
        ('Finanse (Tylko dla Zarządu)', {
            'fields': ('price', 'purchase_price', 'invoice_type'), 
        }),
        ('Dane techniczne', {
            'fields': ('year', 'mileage', 'capacity', 'power', 'fuel_type', 'gearbox', 'drive_type', 'body_type', 'color', 'doors', 'seats')
        }),
        ('Opis i Wyposażenie', {
            'fields': ('description', 'is_featured', 'equipment')
        }),
    )

    class Media:
        js = ('js/admin_dep.js',)

    def get_caretaker_name(self, obj):
        if obj.caretaker:
            return obj.caretaker.get_full_name() or obj.caretaker.username
        return "-"
    get_caretaker_name.short_description = "Opiekun"

    # --- LOGIKA UPRAWNIEŃ ---
    def get_fieldsets(self, request, obj=None):
        if request.user.is_superuser or request.user.groups.filter(name='Zarząd').exists():
            return self.fieldsets_manager
        else:
            return self.fieldsets_sales

    # --- POPRAWKA DLA SEKRETARKI ---
    def save_model(self, request, obj, form, change):
        # Jeśli auto nie ma opiekuna...
        if not obj.caretaker:
            # 1. Jeśli to Sekretariat -> Zostaw puste (Prezes przypisze później)
            if request.user.groups.filter(name='Sekretariat').exists():
                obj.caretaker = None 
            # 2. Jeśli to Handlowiec/Zarząd -> Przypisz twórcę
            else:
                obj.caretaker = request.user
        super().save_model(request, obj, form, change)

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if not (request.user.is_superuser or request.user.groups.filter(name='Zarząd').exists()):
            if 'caretaker' in form.base_fields:
                form.base_fields['caretaker'].disabled = True
        return form

# --- 5. LEADYS (CRM) ---
@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'vehicle', 'phone', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('last_name', 'phone', 'email')
    readonly_fields = ('created_at',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # 1. Zarząd - widzi wszystko
        if request.user.is_superuser or request.user.groups.filter(name='Zarząd').exists():
            return qs
        
        # 2. Sekretariat - NIE widzi leadów w ogóle
        if request.user.groups.filter(name='Sekretariat').exists():
            return qs.none() 

        # 3. Handlowcy - widzą tylko swoje
        return qs.filter(vehicle__caretaker=request.user)

# --- 6. REZERWACJE ---
@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'client_name', 'status', 'valid_until', 'caretaker')
    list_filter = ('status', 'caretaker', 'created_at')