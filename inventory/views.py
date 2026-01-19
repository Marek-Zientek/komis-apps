import os
import datetime
from decimal import Decimal
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from fpdf import FPDF

# 👇 TUTAJ SĄ WSZYSTKIE TWOJE MODELE (ŁĄCZNIE Z NOWYMI SŁOWNIKAMI) 👇
from .models import (
    Vehicle, VehicleImage, Lead, UserProfile, Branch, Reservation, 
    CarMake, CarModel, FuelType, GearboxType, BodyType
)
from .forms import ContactForm, FinancingForm


# --- 1. STRONA GŁÓWNA (Z FILTRAMI) ---
def index(request):
    makes = CarMake.objects.all()
    
    # 1. Pobieramy auta do SLIDERA (Wyróżnione + Na placu)
    featured_vehicles = Vehicle.objects.filter(is_featured=True, status='ON_YARD').order_by('-created_at')[:5]
    
    # --- POPRAWKA DLA MARIADB ---
    # Zamiast przekazywać QuerySet (co tworzy podzapytanie SQL z LIMIT),
    # zamieniamy to na zwykłą listę ID w Pythonie (np. [1, 5, 8]).
    # values_list('id', flat=True) pobiera same numerki ID.
    featured_ids = list(featured_vehicles.values_list('id', flat=True))
    
    # 2. Pobieramy "Najnowsze oferty" wykluczając te ID, które pobraliśmy wyżej
    recent_vehicles = Vehicle.objects.filter(status='ON_YARD').exclude(id__in=featured_ids).order_by('-created_at')[:6]

    context = {
        'makes': makes,
        'featured_vehicles': featured_vehicles,
        'recent_vehicles': recent_vehicles,
    }
    return render(request, 'inventory/index.html', context)

# --- 2. WYNIKI WYSZUKIWANIA (Opcjonalny widok, jeśli używasz osobnego) ---
def search_results(request):
    queryset = Vehicle.objects.filter(status='ON_YARD')
    make_id = request.GET.get('make')
    model_id = request.GET.get('model')

    if make_id:
        queryset = queryset.filter(make_id=make_id)
    if model_id:
        queryset = queryset.filter(model_id=model_id)

    context = {
        'vehicles': queryset
    }
    return render(request, 'inventory/search_results.html', context)

# --- 3. SZCZEGÓŁY POJAZDU (LEADY + MAILE) ---
def vehicle_detail(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    
    # 1. Obsługa formularza (POST - zapisanie, GET - pusty formularz)
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.vehicle = vehicle # Przypisujemy zapytanie do tego konkretnego auta
            lead.save()
            messages.success(request, "Twoje zapytanie zostało wysłane!")
            return redirect('vehicle_detail', slug=slug)
    else:
        form = ContactForm() # <--- Pusty formularz przy wejściu na stronę

    # 2. Logika podobnych ofert
    price_min = vehicle.price * Decimal('0.8')
    price_max = vehicle.price * Decimal('1.2')
    
    similar_vehicles = Vehicle.objects.filter(status='ON_YARD').filter(
        Q(make=vehicle.make) | Q(price__range=(price_min, price_max))
    ).exclude(id=vehicle.id).order_by('-created_at')[:3]

    context = {
        'vehicle': vehicle,
        'similar_vehicles': similar_vehicles,
        'form': form, # <--- KLUCZOWE: Przekazujemy formularz do szablonu!
    }
    return render(request, 'inventory/vehicle_detail.html', context)

# --- 4. API DLA JAVASCRIPTU ---
def get_models_ajax(request, make_id):
    models = CarModel.objects.filter(make_id=make_id).order_by('name').values('id', 'name')
    return JsonResponse(list(models), safe=False)

# --- 5. GENEROWANIE PDF OFERTY (DYNAMICZNE Z BAZY) ---
def generate_offer_pdf(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    branch = vehicle.branch # <--- POBIERAMY ODDZIAŁ
    
    pdf = FPDF('P', 'mm', 'A4')
    
    # Ładowanie polskiej czcionki
    font_path = os.path.join(settings.BASE_DIR, 'inventory/fonts/custom_font.ttf')
    # Sprawdzamy czy plik istnieje, żeby nie wywaliło błędu 500
    if os.path.exists(font_path):
        pdf.add_font('PolskiFont', '', font_path, uni=True)
        main_font = 'PolskiFont'
    else:
        main_font = 'Arial' # Fallback
    
    pdf.add_page()

    # --- LOGO ODDZIAŁU W NAGŁÓWKU ---
    header_height = 20
    
    # Jeśli oddział ma logo -> wstawiamy obrazek
    if branch and branch.logo:
        logo_path = os.path.join(settings.MEDIA_ROOT, branch.logo.name)
        if os.path.exists(logo_path):
            # Wstawiamy logo w lewym górnym rogu (x=10, y=10, szerokość=50mm)
            pdf.image(logo_path, x=10, y=10, w=50)
            
            # Dane kontaktowe obok loga (z prawej strony)
            pdf.set_xy(70, 10) # Przesuwamy kursor w prawo
            pdf.set_font(main_font, '', 10)
            
            contact_info = f"{branch.name}\n{branch.address or branch.city}\nTel: {branch.phone}"
            pdf.multi_cell(0, 5, contact_info, align='R')
            
            # Przesuwamy kursor w dół poniżej loga
            pdf.ln(15)
        else:
            # Fallback (jak plik nie istnieje)
            pdf.set_font(main_font, '', 20)
            pdf.cell(0, 10, branch.name.upper(), new_x="LMARGIN", new_y="NEXT", align='C')
            pdf.ln(5)
    else:
        # Brak oddziału / Brak loga -> Tekst
        pdf.set_font(main_font, '', 20)
        pdf.cell(0, 10, "DRUPEO KOMIS", new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.set_font(main_font, '', 10)
        pdf.cell(0, 10, "www.drupeo.pl", new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(5)
    
    # --- DYNAMICZNY NAGŁÓWEK ---
    if branch:
        header_title = branch.name.upper()
        # Budujemy string adresowy
        addr = branch.address if branch.address else branch.city
        tel = branch.phone if branch.phone else "Brak numeru"
        header_sub = f"{addr} | Tel: {tel}"
    else:
        header_title = "DRUPEO KOMIS - CENTRALA"
        header_sub = "www.drupeo.pl | Tel: 519 022 421"

    pdf.set_font(main_font, '', 20)
    pdf.cell(0, 10, header_title, new_x="LMARGIN", new_y="NEXT", align='C')
    
    pdf.set_font(main_font, '', 10)
    pdf.cell(0, 10, header_sub, new_x="LMARGIN", new_y="NEXT", align='C')
    pdf.ln(5)

    # Tytuł
    pdf.set_font(main_font, '', 16)
    title = f"{vehicle.make.name} {vehicle.model.name} ({vehicle.year})"
    pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT", align='C')

    # Cena
    pdf.set_font(main_font, '', 24)
    pdf.set_text_color(220, 50, 50)
    pdf.cell(0, 15, f"{vehicle.price} PLN", new_x="LMARGIN", new_y="NEXT", align='C')
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    # Zdjęcie
    if vehicle.main_image:
        image_path = os.path.join(settings.MEDIA_ROOT, vehicle.main_image.name)
        if os.path.exists(image_path):
            try:
                # Centrowanie zdjęcia (A4=210mm, marginesy domyślne to 10mm, w=160mm)
                # x = (210 - 160) / 2 = 25
                pdf.image(image_path, x=25, w=160)
                pdf.ln(10)
            except Exception:
                pass

    # Tabela
    pdf.ln(5)
    pdf.set_font(main_font, '', 12)
    pdf.cell(0, 10, 'Szczegóły pojazdu:', new_x="LMARGIN", new_y="NEXT")
    
    # Przygotowanie danych (obsługa None/Null)
    fuel_name = vehicle.fuel_type.name if vehicle.fuel_type else "-"
    loc_name = branch.city if branch else "Centrala"

    details = [
        ("Marka", str(vehicle.make.name)),
        ("Model", str(vehicle.model.name)),
        ("Rok produkcji", str(vehicle.year)),
        ("Przebieg", f"{vehicle.mileage} km"),
        ("Pojemność", f"{vehicle.capacity} cm3"),
        ("Paliwo", str(fuel_name)),
        ("Lokalizacja", str(loc_name)), # <--- DYNAMICZNA LOKALIZACJA
    ]

    for label, value in details:
        pdf.set_font(main_font, '', 11)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(60, 8, label, border=1, fill=True)
        pdf.set_font(main_font, '', 11)
        pdf.cell(0, 8, value, border=1, new_x="LMARGIN", new_y="NEXT")

    # Stopka
    pdf.set_y(-30)
    pdf.set_font(main_font, '', 8)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(0, 10, f"Oferta wygenerowana przez: {header_title}", align='C')

    response = HttpResponse(bytes(pdf.output()), content_type='application/pdf')
    filename = f"Oferta_{vehicle.slug}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response

# --- 6. GENEROWANIE UMOWY (DYNAMICZNE Z BAZY) ---
def generate_agreement_pdf(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    branch = vehicle.branch # <--- POBIERAMY ODDZIAŁ
    
    pdf = FPDF('P', 'mm', 'A4')
    font_path = os.path.join(settings.BASE_DIR, 'inventory/fonts/custom_font.ttf')
    
    if os.path.exists(font_path):
        pdf.add_font('PolskiFont', '', font_path, uni=True)
        main_font = 'PolskiFont'
    else:
        main_font = 'Arial'

    pdf.add_page()
    # --- LOGO ODDZIAŁU W NAGŁÓWKU ---
    header_height = 20
    
    # Jeśli oddział ma logo -> wstawiamy obrazek
    if branch and branch.logo:
        logo_path = os.path.join(settings.MEDIA_ROOT, branch.logo.name)
        if os.path.exists(logo_path):
            # Wstawiamy logo w lewym górnym rogu (x=10, y=10, szerokość=50mm)
            pdf.image(logo_path, x=10, y=10, w=50)
            
            # Dane kontaktowe obok loga (z prawej strony)
            pdf.set_xy(70, 10) # Przesuwamy kursor w prawo
            pdf.set_font(main_font, '', 10)
            
            contact_info = f"{branch.name}\n{branch.address or branch.city}\nTel: {branch.phone}"
            pdf.multi_cell(0, 5, contact_info, align='R')
            
            # Przesuwamy kursor w dół poniżej loga
            pdf.ln(15)
        else:
            # Fallback (jak plik nie istnieje)
            pdf.set_font(main_font, '', 20)
            pdf.cell(0, 10, branch.name.upper(), new_x="LMARGIN", new_y="NEXT", align='C')
            pdf.ln(5)
    else:
        # Brak oddziału / Brak loga -> Tekst
        pdf.set_font(main_font, '', 20)
        pdf.cell(0, 10, "DRUPEO KOMIS", new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.set_font(main_font, '', 10)
        pdf.cell(0, 10, "www.drupeo.pl", new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(5)
    
    # TYTUŁ
    pdf.set_font(main_font, '', 16)
    pdf.cell(0, 10, 'UMOWA KUPNA - SPRZEDAŻY POJAZDU', new_x="LMARGIN", new_y="NEXT", align='C')
    pdf.ln(5)

    # DATA I MIEJSCE
    pdf.set_font(main_font, '', 11)
    today = datetime.date.today().strftime("%d.%m.%Y")
    
    # Dynamiczne miasto
    city = branch.city if branch else "Oleśnica"
    
    pdf.cell(0, 10, f'Zawarta w dniu {today}, w miejscowości: {city}', new_x="LMARGIN", new_y="NEXT", align='R')
    pdf.ln(5)

    # --- STRONY UMOWY (SPRZEDAJĄCY Z BAZY) ---
    pdf.set_font(main_font, '', 12)
    pdf.cell(0, 10, 'SPRZEDAJĄCY:', new_x="LMARGIN", new_y="NEXT", align='L')
    pdf.set_font(main_font, '', 11)
    
    if branch:
        # Budujemy wizytówkę firmy z modelu Branch
        seller_info = f"{branch.name}\n"
        if branch.address:
            seller_info += f"{branch.address}\n"
        seller_info += f"{branch.city}"
        
        # Jeśli jest NIP w bazie, dodaj go
        if branch.nip:
            seller_info += f"\nNIP: {branch.nip}"
            
        if branch.phone:
            seller_info += f"\nTel: {branch.phone}"
    else:
        seller_info = "Drupeo Komis (Centrala)\nBrak przypisanego oddziału\nUzupełnij dane w Panelu Admina"

    pdf.multi_cell(0, 6, seller_info)
    pdf.ln(5)

    pdf.set_font(main_font, '', 12)
    pdf.cell(0, 10, 'KUPUJĄCY:', new_x="LMARGIN", new_y="NEXT", align='L')
    pdf.set_font(main_font, '', 11)
    pdf.multi_cell(0, 8, "Imię i Nazwisko: ............................................................................................\nAdres: ..................................................................................................................\nPESEL / NIP: ........................................................................................................")
    pdf.ln(5)

    # --- §1 PRZEDMIOT UMOWY ---
    pdf.set_font(main_font, '', 12)
    pdf.cell(0, 10, '§1', new_x="LMARGIN", new_y="NEXT", align='C')
    
    pdf.set_font(main_font, '', 11)
    text_p1 = f"""Sprzedający oświadcza, że jest właścicielem pojazdu marki {vehicle.make.name} {vehicle.model.name}, rok produkcji {vehicle.year}, o numerze VIN: {vehicle.vin}, przebieg: {vehicle.mileage} km."""
    pdf.multi_cell(0, 6, text_p1)
    pdf.ln(5)

    # --- §2 CENA ---
    pdf.set_font(main_font, '', 12)
    pdf.cell(0, 10, '§2', new_x="LMARGIN", new_y="NEXT", align='C')
    
    pdf.set_font(main_font, '', 11)
    text_p2 = f"Strony ustalają wartość przedmiotu umowy na kwotę: {vehicle.price} PLN."
    pdf.multi_cell(0, 6, text_p2)
    pdf.cell(0, 10, "(słownie: ........................................................................................................ )", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # --- §3 OŚWIADCZENIA ---
    pdf.set_font(main_font, '', 12)
    pdf.cell(0, 10, '§3', new_x="LMARGIN", new_y="NEXT", align='C')
    
    pdf.set_font(main_font, '', 10)
    legal_text = """1. Sprzedający oświadcza, że pojazd jest wolny od wad prawnych oraz praw osób trzecich.
2. Kupujący oświadcza, że stan techniczny pojazdu jest mu znany i nie wnosi do niego zastrzeżeń.
3. W sprawach nieuregulowanych niniejszą umową mają zastosowanie przepisy Kodeksu Cywilnego."""
    pdf.multi_cell(0, 6, legal_text)
    pdf.ln(15)

    # --- PODPISY ---
    pdf.cell(90, 10, ".............................................", align='C')
    pdf.cell(90, 10, ".............................................", new_x="LMARGIN", new_y="NEXT", align='C')
    
    pdf.cell(90, 5, "Sprzedający", align='C')
    pdf.cell(90, 5, "Kupujący", new_x="LMARGIN", new_y="NEXT", align='C')

    response = HttpResponse(bytes(pdf.output()), content_type='application/pdf')
    filename = f"Umowa_{vehicle.slug}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response

    # --- 7. STRONA KONTAKTOWA (LISTA ODDZIAŁÓW) ---
def contact_view(request):
    # Pobieramy wszystkie oddziały z bazy
    branches = Branch.objects.all()
    
    context = {
        'branches': branches
    }
    return render(request, 'inventory/contact.html', context)

    # --- 8. STRONA FINANSOWANIA ---
# --- Pamiętaj o imporcie na górze pliku: from .forms import FinancingForm ---

def financing_view(request):
    if request.method == 'POST':
        form = FinancingForm(request.POST)
        if form.is_valid():
            # 1. Tworzymy obiekt Lead, ale jeszcze nie zapisujemy do bazy
            lead = form.save(commit=False)
            
            # 2. Pobieramy dane z dodatkowych pól
            f_type = form.cleaned_data['financing_type']
            own = form.cleaned_data['own_contribution']
            period = form.cleaned_data['period']
            link = form.cleaned_data['vehicle_link'] or "Brak linku"
            
            # 3. Budujemy treść wiadomości dla Handlowca
            lead.message = f"""
            --- ZAPYTANIE O FINANSOWANIE ---
            Rodzaj: {f_type}
            Wpłata własna: {own}
            Okres: {period}
            Link do auta: {link}
            --------------------------------
            Wygenerowano z formularza kalkulatora.
            """
            
            # 4. Ustawiamy status i zapisujemy
            lead.status = 'NEW'
            lead.save()
            
            messages.success(request, "Twój wniosek o wycenę finansowania został wysłany! Skontaktujemy się wkrótce.")
            return redirect('financing')
    else:
        form = FinancingForm()

    return render(request, 'inventory/financing.html', {'form': form})

# --- 9. AJAX / HTMX: Ładowanie modeli ---
def load_models(request):
    make_id = request.GET.get('make')
    if make_id:
        models = CarModel.objects.filter(make_id=make_id).order_by('name')
    else:
        models = CarModel.objects.none()
    
    # Zwracamy mały fragment HTML z opcjami <option>...</option>
    return render(request, 'inventory/partials/model_dropdown_list_options.html', {'models': models})


# --- 10. STRONA WYNIKÓW WYSZUKIWANIA ---
def search_view(request):
    # 1. Pobierz wszystkie auta (od najnowszych)
    vehicles = Vehicle.objects.all().order_by('-created_at')

    # 2. STATUS (Teraz używamy poprawnego klucza ON_YARD)
    # Odkomentuj linię poniżej, jeśli chcesz ukryć sprzedane i zarezerwowane
    # vehicles = vehicles.filter(status='ON_YARD')

    # 3. Pobierz parametry z URL
    make_id = request.GET.get('make')
    model_id = request.GET.get('model')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    year_min = request.GET.get('year_min')
    year_max = request.GET.get('year_max')
    
    # Parametry z Twoich modeli słownikowych
    mileage_min = request.GET.get('mileage_min')
    mileage_max = request.GET.get('mileage_max')
    fuel_id = request.GET.get('fuel_type')      # ID paliwa
    gearbox_id = request.GET.get('gearbox')     # ID skrzyni
    body_id = request.GET.get('body_type')      # ID nadwozia

    # 4. Filtrowanie
    if make_id: vehicles = vehicles.filter(make_id=make_id)
    if model_id: vehicles = vehicles.filter(model_id=model_id)
    
    # Cena i Rok
    if price_min: vehicles = vehicles.filter(price__gte=price_min)
    if price_max: vehicles = vehicles.filter(price__lte=price_max)
    if year_min: vehicles = vehicles.filter(year__gte=year_min)
    if year_max: vehicles = vehicles.filter(year__lte=year_max)

    # Przebieg
    if mileage_min: vehicles = vehicles.filter(mileage__gte=mileage_min)
    if mileage_max: vehicles = vehicles.filter(mileage__lte=mileage_max)
    
    # Filtry słownikowe (Foreign Keys)
    if fuel_id:
        vehicles = vehicles.filter(fuel_type_id=fuel_id)
        
    if gearbox_id:
        vehicles = vehicles.filter(gearbox_id=gearbox_id)

    if body_id:
        vehicles = vehicles.filter(body_type_id=body_id)

    # 5. Kontekst dla szablonu
    # Pobieramy listy opcji prosto z bazy danych
    context = {
        'vehicles': vehicles,
        'count': vehicles.count(),
        
        # Listy do selectów
        'makes': CarMake.objects.all(),
        'models': CarModel.objects.filter(make_id=make_id) if make_id else CarModel.objects.none(),
        
        # Nowe listy z Twoich modeli
        'fuel_types': FuelType.objects.all(),
        'gearbox_types': GearboxType.objects.all(),
        'body_types': BodyType.objects.all(),
    }
    return render(request, 'inventory/search_results.html', context)

    # --- 11. SEO BRAND VIEW ---
def brand_view(request, brand_name):
    # 1. Próbujemy znaleźć markę po nazwie (ignorując wielkość liter)
    try:
        # iexact = case insensitive (Audi, audi, AUDI - to samo)
        brand = CarMake.objects.get(name__iexact=brand_name)
    except CarMake.DoesNotExist:
        # Jeśli ktoś wpisze bzdurę (/samochody/ufoludek/), przekieruj na zwykłe szukanie
        return redirect('search')

    # 2. Pobieramy auta tej marki (zduplikowana logika z search_view, ale uproszczona)
    vehicles = Vehicle.objects.filter(make=brand).order_by('-created_at')
    
    # Tutaj też możesz dodać odkomentowany filtr statusu w przyszłości
    # vehicles = vehicles.filter(status='ON_YARD')

    # 3. Przygotowujemy kontekst (taki sam jak w wyszukiwarce + obiekt marki)
    context = {
        'vehicles': vehicles,
        'count': vehicles.count(),
        
        # Flaga dla szablonu, żeby wiedział, że to strona SEO
        'seo_brand': brand, 
        
        # Reszta potrzebna do Sidebar'a (żeby filtry nadal działały!)
        'makes': CarMake.objects.all(),
        # Wstępnie ładujemy modele tej marki do sidebara
        'models': CarModel.objects.filter(make=brand),
        
        'fuel_types': FuelType.objects.all(),
        'gearbox_types': GearboxType.objects.all(),
        'body_types': BodyType.objects.all(),
    }
    
    # 4. Używamy tego samego szablonu co wyniki wyszukiwania!
    return render(request, 'inventory/search_results.html', context)

@login_required(login_url='/admin/login/')
def help_view(request):
    return render(request, 'inventory/help.html')



# --- DODAJ TO NA KOŃCU PLIKU ---

def vehicle_list(request):
    # 1. Pobierz wszystkie dostępne auta
    vehicles = Vehicle.objects.filter(status='ON_YARD').order_by('-created_at')
    
    # 2. Sprawdź, czy w adresie jest "?caretaker=2"
    caretaker_id = request.GET.get('caretaker')
    caretaker = None
    
    if caretaker_id:
        # filtrujemy po ID użytkownika (User), a nie Caretaker
        vehicles = vehicles.filter(caretaker_id=caretaker_id)
        
        # Pobieramy obiekt Usera, żeby wyświetlić jego dane w nagłówku
        try:
            caretaker = User.objects.get(id=caretaker_id)
        except User.DoesNotExist:
            pass

    context = {
        'vehicles': vehicles,
        'caretaker': caretaker, # Przekazujemy Usera do szablonu
    }
    return render(request, 'inventory/vehicle_list.html', context)

@login_required
def dashboard_view(request):
    user = request.user
    
    # Podstawowe dane
    vehicles = Vehicle.objects.all()
    leads = Lead.objects.all()
    reservations = Reservation.objects.all()

    # Sprawdzamy czy to PREZES / KIEROWNIK (Wymaga grupy w Adminie!)
    is_manager = user.groups.filter(name__in=['Prezes', 'Kierownik Salonu']).exists() or user.is_superuser
    
    # --- FILTROWANIE DANYCH ---
    if not is_manager:
        # Zwykły handlowiec widzi tylko swoje
        vehicles = vehicles.filter(caretaker=user)
        reservations = reservations.filter(caretaker=user)
        # Opcjonalnie: leads = leads.filter(...) jeśli dodamy pole caretaker do Lead
    
    # --- STATYSTYKI OGÓLNE ---
    on_yard_count = vehicles.filter(status='ON_YARD').count()
    total_value = vehicles.filter(status='ON_YARD').aggregate(Sum('price'))['price__sum'] or 0
    sold_count = vehicles.filter(status='SOLD').count()
    new_leads_count = leads.filter(status='NEW').count()
    recent_reservations = reservations.order_by('-created_at')[:5]

    # --- RAPORT DLA PREZESA (RANKING) ---
    sales_report = []
    if is_manager:
        # Pobieramy wszystkich pracowników
        # (Filtrujemy userów, którzy mają jakąkolwiek sprzedaż lub auto, żeby nie pokazywać klientów)
        sellers = User.objects.filter(is_staff=True)
        
        for seller in sellers:
            # Policz sprzedane auta tego handlowca
            seller_sold = Vehicle.objects.filter(caretaker=seller, status='SOLD').count()
            # Policz obrót (suma cen sprzedanych)
            seller_revenue = Vehicle.objects.filter(caretaker=seller, status='SOLD').aggregate(Sum('price'))['price__sum'] or 0
            # Policz aktywne auta na placu
            seller_yard = Vehicle.objects.filter(caretaker=seller, status='ON_YARD').count()
            
            sales_report.append({
                'name': seller.get_full_name() or seller.username,
                'sold': seller_sold,
                'revenue': seller_revenue,
                'yard': seller_yard,
                'photo': seller.profile.photo.url if hasattr(seller, 'profile') and seller.profile.photo else None
            })
            
        # Sortowanie wg ilości sprzedanych (malejąco)
        sales_report.sort(key=lambda x: x['sold'], reverse=True)

    context = {
        'is_manager': is_manager,
        'on_yard_count': on_yard_count,
        'total_value': total_value,
        'sold_count': sold_count,
        'new_leads_count': new_leads_count,
        'recent_reservations': recent_reservations,
        'sales_report': sales_report, # Przekazujemy raport do szablonu
    }
    
    return render(request, 'inventory/dashboard.html', context)