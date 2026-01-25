# inventory/views.py
# --- 1. IMPORTY STANDARDOWE ---
import os
import io
import tempfile
import datetime
from decimal import Decimal

# --- 2. IMPORTY ZEWNĘTRZNE ---
import openpyxl
import qrcode
from fpdf import FPDF

# --- 3. DJANGO ---
from django.conf import settings
from django.utils import timezone
from django.utils.html import strip_tags
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import render_to_string
from django.contrib import messages
from django.db.models import Sum, Count, Q, F
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.contrib.staticfiles import finders

# --- 4. IMPORTY LOKALNE ---
from .models import (
    Vehicle, VehicleImage, Lead, UserProfile, Branch, Reservation, 
    CarMake, CarModel, FuelType, GearboxType, BodyType
)
from .forms import (
    ClientRegistrationForm, ContactForm, FinancingForm
)

from django.contrib.auth import login, authenticate

# ==========================================
# SEKCJA 1: STRONA GŁÓWNA I LISTY
# ==========================================

def index(request):
    all_vehicles = Vehicle.objects.all().order_by('-created_at')
    
    recent_vehicles = all_vehicles[:6]
    featured_vehicles = all_vehicles[:3]
    
    available_makes = CarMake.objects.filter(vehicle__in=all_vehicles).distinct()

    context = {
        'recent_vehicles': recent_vehicles,
        'featured_vehicles': featured_vehicles,
        'available_makes': available_makes,
        'selected_make': None,
        'selected_price': '',
        'selected_year': '',
    }
    return render(request, 'inventory/index.html', context)

def vehicle_list(request):
    # Używamy prefetch_related dla optymalizacji galerii
    vehicles = Vehicle.objects.prefetch_related('images').all().order_by('-created_at')

    # Filtrowanie
    make_id = request.GET.get('make')
    if make_id and make_id != "":
        vehicles = vehicles.filter(make_id=make_id)

    price_max = request.GET.get('price_max')
    if price_max and price_max != "":
        try:
            vehicles = vehicles.filter(price__lte=float(price_max))
        except ValueError:
            pass

    year_min = request.GET.get('year_min')
    if year_min and year_min != "":
        try:
            vehicles = vehicles.filter(year__gte=int(year_min))
        except ValueError:
            pass

    available_makes = CarMake.objects.filter(vehicle__in=Vehicle.objects.all()).distinct()

    context = {
        'vehicles': vehicles,
        'available_makes': available_makes,
    }
    return render(request, 'inventory/vehicle_list.html', context)

def search_view(request):
    vehicles = Vehicle.objects.filter(status='ON_YARD').order_by('-created_at')

    # Parametry
    make_id = request.GET.get('make')
    model_id = request.GET.get('model')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    year_min = request.GET.get('year_min')
    year_max = request.GET.get('year_max')
    mileage_min = request.GET.get('mileage_min')
    mileage_max = request.GET.get('mileage_max')
    fuel_id = request.GET.get('fuel_type')
    gearbox_id = request.GET.get('gearbox')
    body_id = request.GET.get('body_type')

    if make_id: vehicles = vehicles.filter(make_id=make_id)
    if model_id: vehicles = vehicles.filter(model_id=model_id)
    if price_min: vehicles = vehicles.filter(price__gte=price_min)
    if price_max: vehicles = vehicles.filter(price__lte=price_max)
    if year_min: vehicles = vehicles.filter(year__gte=year_min)
    if year_max: vehicles = vehicles.filter(year__lte=year_max)
    if mileage_min: vehicles = vehicles.filter(mileage__gte=mileage_min)
    if mileage_max: vehicles = vehicles.filter(mileage__lte=mileage_max)
    if fuel_id: vehicles = vehicles.filter(fuel_type_id=fuel_id)
    if gearbox_id: vehicles = vehicles.filter(gearbox_id=gearbox_id)
    if body_id: vehicles = vehicles.filter(body_type_id=body_id)

    context = {
        'vehicles': vehicles,
        'count': vehicles.count(),
        'makes': CarMake.objects.all(),
        'models': CarModel.objects.filter(make_id=make_id) if make_id else CarModel.objects.none(),
        'fuel_types': FuelType.objects.all(),
        'gearbox_types': GearboxType.objects.all(),
        'body_types': BodyType.objects.all(),
    }
    return render(request, 'inventory/search_results.html', context)

# ==========================================
# SEKCJA 2: SZCZEGÓŁY POJAZDU (FRONTEND + CRM)
# ==========================================

def vehicle_detail(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    
    # Obsługa Formularza Kontaktowego (POST)
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        message_content = request.POST.get('message')
        
        if " " in name:
            first_name, last_name = name.split(" ", 1)
        else:
            first_name = name
            last_name = ""

        Lead.objects.create(
            vehicle=vehicle,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            message=message_content,
            status='NEW'
        )
        
        messages.success(request, f"Dziękujemy, {first_name}! Twoja wiadomość została wysłana do opiekuna.")
        return redirect('vehicle_detail', slug=slug)

    context = {
        'vehicle': vehicle,
    }
    return render(request, 'inventory/vehicle_detail.html', context)

# ==========================================
# SEKCJA 3: ZARZĄDZANIE (DASHBOARD & CRM)
# ==========================================

@login_required
def dashboard(request):
    # Logika Uprawnień: Prezes vs Handlowiec
    is_manager = request.user.is_superuser or request.user.groups.filter(name='Zarząd').exists()

    if is_manager:
        base_vehicles = Vehicle.objects.all()
    else:
        base_vehicles = Vehicle.objects.filter(caretaker=request.user)

    cars_on_yard = base_vehicles.filter(status='ON_YARD').count()
    sold_count = base_vehicles.filter(status='SOLD').count()
    reserved_count = base_vehicles.filter(status='RESERVED').count()
    all_count = cars_on_yard + sold_count + reserved_count

    investment_data = base_vehicles.filter(status='ON_YARD').aggregate(total=Sum('purchase_price'))
    total_investment = investment_data['total'] if investment_data['total'] else 0

    profit_data = base_vehicles.filter(status='SOLD').aggregate(
        revenue=Sum('price'),
        cost=Sum('purchase_price')
    )
    revenue = profit_data['revenue'] or 0
    cost = profit_data['cost'] or 0
    total_profit = revenue - cost

    recent_sold = base_vehicles.filter(status='SOLD').annotate(
        margin=F('price') - F('purchase_price')
    ).order_by('-updated_at')[:5]

    yard_percent = 0
    if all_count > 0:
        yard_percent = int((cars_on_yard / all_count) * 100)

    context = {
        'is_manager': is_manager,
        'cars_on_yard': cars_on_yard,
        'sold_count': sold_count,
        'reserved_count': reserved_count,
        'total_investment': total_investment,
        'total_profit': total_profit,
        'recent_sold': recent_sold,
        'yard_percent': yard_percent,
    }
    return render(request, 'inventory/dashboard.html', context)

@login_required
def lead_list(request):
    is_manager = request.user.is_superuser or request.user.groups.filter(name='Zarząd').exists()
    
    if is_manager:
        leads = Lead.objects.all().order_by('-created_at')
    else:
        leads = Lead.objects.filter(vehicle__caretaker=request.user).order_by('-created_at')

    paginator = Paginator(leads, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'inventory/crm/lead_list.html', {'page_obj': page_obj})

@login_required
def lead_detail(request, pk):
    user = request.user
    is_manager = user.groups.filter(name='Zarząd').exists() or user.is_superuser
    
    if is_manager:
        lead = get_object_or_404(Lead, pk=pk)
    else:
        lead = get_object_or_404(Lead, pk=pk, vehicle__caretaker=user)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        new_note = request.POST.get('admin_notes')
        
        if new_status: lead.status = new_status
        if new_note: lead.admin_notes = new_note
            
        lead.save()
        messages.success(request, "Zaktualizowano status zgłoszenia.")
        return redirect('lead_list')

    return render(request, 'inventory/crm/lead_detail.html', {'lead': lead})

# ==========================================
# SEKCJA 4: PDF & EXCEL (GENERATORY)
# ==========================================

# --- KLASA POMOCNICZA DLA WSZYSTKICH PDFÓW ---
class DrupeoPDF(FPDF):
    def header(self):
        # Tutaj można w przyszłości wgrać logo z bazy danych
        self.set_font('Arial', 'B', 15)
        self.set_text_color(15, 23, 42) # Granatowy
        # self.cell(0, 10, 'DRUPEO KOMIS', 0, 1, 'L') # Nazwa firmy w nagłówku
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128)
        self.cell(0, 10, f'Strona {self.page_no()}/{{nb}} | Wygenerowano przez system Drupeo.pl', 0, 0, 'C')

def clean_text_pdf(text):
    """
    Usuwa polskie znaki dla biblioteki FPDF (chyba że wgrasz font Unicode).
    """
    if not text: return ""
    replacements = {
        'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n', 'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z',
        'Ą': 'A', 'Ć': 'C', 'Ę': 'E', 'Ł': 'L', 'Ń': 'N', 'Ó': 'O', 'Ś': 'S', 'Ź': 'Z', 'Ż': 'Z',
        '–': '-', '„': '"', '”': '"'
    }
    text = str(text)
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode('latin-1', 'replace').decode('latin-1')

# --- 1. OFERTA HANDLOWA (PREMIUM) ---
def generate_offer_pdf(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    
    pdf = DrupeoPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Tytuł
    pdf.set_font('Arial', 'B', 24)
    pdf.set_text_color(15, 23, 42)
    title = f"{vehicle.make.name} {vehicle.model.name} {vehicle.year}"
    pdf.cell(0, 15, clean_text_pdf(title), 0, 1, 'L')
    
    # Zdjęcie
    if vehicle.main_image:
        try:
            img_path = vehicle.main_image.path
            if os.path.exists(img_path):
                pdf.image(img_path, x=10, w=190)
                pdf.ln(5)
        except:
            pdf.ln(50)
    else:
        pdf.ln(50)

    # Cena
    pdf.ln(5)
    pdf.set_fill_color(240, 240, 240)
    pdf.rect(10, pdf.get_y(), 190, 20, 'F')
    pdf.set_xy(15, pdf.get_y() + 5)
    pdf.set_font('Arial', 'B', 20)
    pdf.set_text_color(200, 0, 0)
    pdf.cell(0, 10, f"{vehicle.price:,.0f} PLN".replace(',', ' '), 0, 1, 'R')
    pdf.ln(20)

    # Specyfikacja
    pdf.set_font('Arial', '', 12)
    pdf.set_text_color(0)
    specs = [
        ('Przebieg', f"{vehicle.mileage} km"),
        ('Paliwo', str(vehicle.fuel_type)),
        ('Skrzynia', str(vehicle.gearbox)),
        ('Pojemnosc', f"{vehicle.capacity} cm3" if vehicle.capacity else "-"),
        ('Moc', f"{vehicle.power} KM" if vehicle.power else "-"),
        ('VIN', str(vehicle.vin)),
    ]

    for label, val in specs:
        pdf.cell(50, 8, clean_text_pdf(label), 1)
        pdf.cell(0, 8, clean_text_pdf(val), 1, 1)

    # QR Code
    try:
        y_qr = pdf.get_y() + 10
        qr = qrcode.QRCode(box_size=10, border=1)
        url = request.build_absolute_uri(vehicle.get_absolute_url())
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
            img.save(tmp.name)
            pdf.image(tmp.name, x=160, y=y_qr, w=30)
            os.unlink(tmp.name)
    except:
        pass

    response = HttpResponse(bytes(pdf.output()), content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="Oferta_{vehicle.id}.pdf"'
    return response

# --- 2. UMOWA KUPNA-SPRZEDAŻY ---
def generate_agreement_pdf(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    branch = vehicle.branch

    pdf = DrupeoPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    # Tytuł
    pdf.set_font('Arial', 'B', 18)
    pdf.cell(0, 10, clean_text_pdf('UMOWA KUPNA - SPRZEDAŻY POJAZDU'), 0, 1, 'C')
    pdf.ln(10)

    # Treść
    pdf.set_font('Arial', '', 11)
    today = datetime.date.today().strftime("%d.%m.%Y")
    city = clean_text_pdf(branch.city) if branch else "Olesnica"
    
    pdf.cell(0, 10, f"Zawarta w dniu {today}, w miejscowosci: {city}", 0, 1, 'R')
    pdf.ln(5)
    
    pdf.multi_cell(0, 6, clean_text_pdf(f"""
    SPRZEDAJACY:
    {branch.name if branch else 'Drupeo Komis'}
    {branch.address if branch else 'Adres oddzialu'}
    NIP: {branch.nip if branch else '-'}
    
    KUPUJACY:
    ..................................................................
    (Imię i nazwisko / Nazwa firmy, Adres, PESEL/NIP)
    
    PRZEDMIOT UMOWY:
    Pojazd marki: {vehicle.make.name} {vehicle.model.name}
    Rok produkcji: {vehicle.year}
    VIN: {vehicle.vin}
    Przebieg: {vehicle.mileage} km
    
    CENA:
    Strony ustalają cenę pojazdu na kwotę: {vehicle.price} PLN (brutto).
    
    OSWIADCZENIA:
    1. Sprzedający oświadcza, że pojazd jest jego własnością i jest wolny od wad prawnych.
    2. Kupujący oświadcza, że zapoznał się ze stanem technicznym pojazdu.
    """))
    
    pdf.ln(20)
    pdf.cell(90, 10, "................................", 0, 0, 'C')
    pdf.cell(90, 10, "................................", 0, 1, 'C')
    pdf.cell(90, 5, "SPRZEDAJACY", 0, 0, 'C')
    pdf.cell(90, 5, "KUPUJACY", 0, 1, 'C')

    response = HttpResponse(bytes(pdf.output()), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Umowa_{vehicle.id}.pdf"'
    return response

# --- 3. FAKTURA VAT MARŻA (PROSTA) ---
def generate_invoice_pdf(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    branch = vehicle.branch

    pdf = DrupeoPDF()
    pdf.add_page()
    
    pdf.set_font('Arial', 'B', 20)
    pdf.cell(0, 10, clean_text_pdf("FAKTURA VAT MARZA"), 0, 1, 'C')
    
    today = datetime.date.today()
    nr = f"FV/{today.year}/{today.month}/{vehicle.id}"
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f"Nr: {nr}", 0, 1, 'C')
    pdf.ln(10)
    
    # Sprzedawca / Nabywca
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(95, 6, "SPRZEDAWCA:", 1)
    pdf.cell(95, 6, "NABYWCA:", 1, 1)
    
    pdf.set_font('Arial', '', 10)
    seller_info = f"{branch.name}\nNIP: {branch.nip}" if branch else "Drupeo Komis"
    pdf.multi_cell(0, 10, clean_text_pdf(f"{seller_info}\n\nNABYWCA: ......................................."))
    
    # Pozycje
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(10, 8, "Lp", 1)
    pdf.cell(100, 8, "Nazwa towaru / uslugi", 1)
    pdf.cell(30, 8, "Ilosc", 1)
    pdf.cell(50, 8, "Wartosc Brutto", 1, 1)
    
    pdf.set_font('Arial', '', 10)
    pdf.cell(10, 8, "1", 1)
    name = f"{vehicle.make.name} {vehicle.model.name} {vehicle.year} VIN:{vehicle.vin}"
    pdf.cell(100, 8, clean_text_pdf(name[:50]), 1) # Przycinamy nazwę
    pdf.cell(30, 8, "1 szt.", 1)
    pdf.cell(50, 8, f"{vehicle.price:.2f}", 1, 1)
    
    # Razem
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(140, 10, "DO ZAPLATY:", 0, 0, 'R')
    pdf.cell(50, 10, f"{vehicle.price:.2f} PLN", 0, 1, 'R')

    response = HttpResponse(bytes(pdf.output()), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Faktura_{vehicle.id}.pdf"'
    return response

# ==========================================
# SEKCJA 5: EXCEL I POZOSTAŁE (AJAX, FORMULARZE)
# ==========================================

@login_required
def export_sales_excel(request):
    is_manager = request.user.groups.filter(name__in=['Prezes', 'Kierownik Salonu']).exists() or request.user.is_superuser
    if not is_manager:
        messages.error(request, "Brak uprawnień.")
        return redirect('dashboard')

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"Raport_Sprzedazy_{datetime.date.today()}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sprzedane Auta"

    headers = ['Data', 'Marka', 'Model', 'VIN', 'Cena Zakupu', 'Cena Sprzedazy', 'ZYSK']
    ws.append(headers)
    for cell in ws[1]:
        cell.font = openpyxl.styles.Font(bold=True)

    sold_vehicles = Vehicle.objects.filter(status='SOLD').order_by('-updated_at')
    
    for v in sold_vehicles:
        purchase = v.purchase_price or 0
        sale = v.price or 0
        profit = sale - purchase
        ws.append([
            v.updated_at.strftime('%Y-%m-%d'),
            v.make.name,
            v.model.name,
            v.vin,
            purchase,
            sale,
            profit
        ])

    wb.save(response)
    return response

def financing_view(request):
    if request.method == 'POST':
        form = FinancingForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Wniosek wysłany!")
            return redirect('financing')
    else:
        form = FinancingForm()
    return render(request, 'inventory/financing.html', {'form': form})

def contact_view(request):
    branches = Branch.objects.all()
    return render(request, 'inventory/contact.html', {'branches': branches})

@login_required
def help_view(request):
    return render(request, 'inventory/help.html')

# AJAX (Ładowanie modeli)
def load_models(request):
    make_id = request.GET.get('make')
    models = CarModel.objects.filter(make_id=make_id).order_by('name') if make_id else CarModel.objects.none()
    return render(request, 'inventory/partials/model_dropdown_list_options.html', {'models': models})

def get_models_ajax(request, make_id):
    models = list(CarModel.objects.filter(make_id=make_id).order_by('name').values('id', 'name'))
    return JsonResponse(models, safe=False)

def brand_view(request, brand_name):
    try:
        brand = CarMake.objects.get(name__iexact=brand_name)
    except CarMake.DoesNotExist:
        return redirect('search')
    vehicles = Vehicle.objects.filter(make=brand).order_by('-created_at')
    context = {'vehicles': vehicles, 'seo_brand': brand}
    return render(request, 'inventory/search_results.html', context)

def register_view(request):
    if request.method == 'POST':
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Konto utworzone!")
            return redirect('index')
    else:
        form = ClientRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def toggle_favorite(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    if vehicle.favorites.filter(id=request.user.id).exists():
        vehicle.favorites.remove(request.user)
    else:
        vehicle.favorites.add(request.user)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def favorite_list(request):
    vehicles = request.user.favorite_vehicles.all()
    return render(request, 'inventory/favorite_list.html', {'vehicles': vehicles})