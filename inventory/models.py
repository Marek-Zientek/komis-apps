from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify
from django.urls import reverse
from ckeditor.fields import RichTextField

# --- FUNKCJA POMOCNICZA ---
def clean_name(name):
    """Usuwa białe znaki i robi pierwszą literę wielką"""
    if name:
        return name.strip().capitalize()
    return name

# --- 1. SŁOWNIKI (PROSTE) ---
class FuelType(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Nazwa")
    
    def clean(self):
        # Sprawdzamy czy istnieje taki wpis (ignorując wielkość liter - __iexact)
        # .exclude(pk=self.pk) pozwala edytować istniejący wpis bez błędu
        if FuelType.objects.filter(name__iexact=self.name).exclude(pk=self.pk).exists():
            raise ValidationError(f"Rodzaj paliwa '{self.name}' już istnieje (wielkość liter nie ma znaczenia).")
        
        # Jeśli nie ma błędu, czyścimy nazwę
        self.name = clean_name(self.name)

    def save(self, *args, **kwargs):
        self.name = clean_name(self.name)
        super().save(*args, **kwargs)

    def __str__(self): return self.name
    class Meta: verbose_name = "Rodzaj paliwa"; verbose_name_plural = "Rodzaje paliwa"

class GearboxType(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Nazwa")
    
    def clean(self):
        if GearboxType.objects.filter(name__iexact=self.name).exclude(pk=self.pk).exists():
            raise ValidationError(f"Skrzynia biegów '{self.name}' już istnieje.")
        self.name = clean_name(self.name)

    def save(self, *args, **kwargs):
        self.name = clean_name(self.name)
        super().save(*args, **kwargs)

    def __str__(self): return self.name
    class Meta: verbose_name = "Skrzynia biegów"; verbose_name_plural = "Skrzynie biegów"

class BodyType(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Nazwa")
    
    def clean(self):
        if BodyType.objects.filter(name__iexact=self.name).exclude(pk=self.pk).exists():
            raise ValidationError(f"Nadwozie '{self.name}' już istnieje.")
        self.name = clean_name(self.name)

    def save(self, *args, **kwargs):
        self.name = clean_name(self.name)
        super().save(*args, **kwargs)

    def __str__(self): return self.name
    class Meta: verbose_name = "Typ nadwozia"; verbose_name_plural = "Typy nadwozia"

class DriveType(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Nazwa")
    
    def clean(self):
        if DriveType.objects.filter(name__iexact=self.name).exclude(pk=self.pk).exists():
            raise ValidationError(f"Napęd '{self.name}' już istnieje.")
        self.name = clean_name(self.name)

    def save(self, *args, **kwargs):
        self.name = clean_name(self.name)
        super().save(*args, **kwargs)

    def __str__(self): return self.name
    class Meta: verbose_name = "Napęd"; verbose_name_plural = "Rodzaje napędu"

# --- 2. KATEGORIE I WYPOSAŻENIE ---
class EquipmentCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nazwa kategorii (np. Audio)")
    order = models.PositiveIntegerField(default=0, verbose_name="Kolejność")

    def clean(self):
        if EquipmentCategory.objects.filter(name__iexact=self.name).exclude(pk=self.pk).exists():
            raise ValidationError(f"Kategoria '{self.name}' już istnieje.")

    def __str__(self): return self.name
    class Meta: 
        verbose_name = "Kategoria wyposażenia"
        verbose_name_plural = "Kategorie wyposażenia"
        ordering = ['order', 'name']

class VehicleEquipment(models.Model):
    # Zakładam, że masz tam pole 'name' i 'category' (jeśli masz inne nazwy pól, dostosuj)
    name = models.CharField(max_length=100, verbose_name="Nazwa wyposażenia")
    category = models.ForeignKey(EquipmentCategory, on_delete=models.CASCADE, related_name='items', verbose_name="Kategoria")

    # --- TO JEST KLUCZ DO NAPRAWY "VehicleEquipment object (35)" ---
    def __str__(self):
        return self.name

    # --- TO NAPRAWI NAZWĘ W BOCZNYM MENU (Zrzut 3) ---
    class Meta:
        verbose_name = "Element wyposażenia"
        verbose_name_plural = "Wyposażenie"
        ordering = ['name'] # Opcjonalnie: sortuje alfabetycznie

# --- 3. GŁÓWNE MODELE (MARKA, MODEL, ODDZIAŁ) ---
class CarMake(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Marka")
    slug = models.SlugField(max_length=100, unique=True, blank=True, verbose_name="URL (np. audi)")
    description = models.TextField(blank=True, verbose_name="Opis SEO")
    logo = models.ImageField(upload_to='brands/', blank=True, null=True, verbose_name="Logo")

    def save(self, *args, **kwargs):
        self.name = self.name.strip().title() # "alfa romeo" -> "Alfa Romeo"
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
        
    def __str__(self): return self.name
    class Meta: verbose_name = "Marka"; verbose_name_plural = "Marki"; ordering = ['name']

class CarModel(models.Model):
    make = models.ForeignKey(CarMake, on_delete=models.CASCADE, verbose_name="Marka")
    name = models.CharField(max_length=100, verbose_name="Model")
    
    def save(self, *args, **kwargs):
        self.name = self.name.strip().upper() # Modele z dużej: "A4", "X5"
        super().save(*args, **kwargs)

    def __str__(self): return f"{self.make.name} {self.name}"
    class Meta: 
        verbose_name = "Model"
        verbose_name_plural = "Modele" 
        ordering = ['make', 'name']
        unique_together = ('make', 'name') # Unikalna para Marka+Model

class Branch(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nazwa oddziału")
    city = models.CharField(max_length=100, verbose_name="Miasto")
    address = models.CharField(max_length=200, verbose_name="Ulica i numer")
    phone = models.CharField(max_length=20, verbose_name="Telefon")
    email = models.EmailField(verbose_name="Email", blank=True)
    logo = models.ImageField(upload_to='branches/', blank=True, null=True, verbose_name="Logo oddziału")
    nip = models.CharField(max_length=20, blank=True, verbose_name="NIP")
    
    # Współrzędne do mapy
    latitude = models.CharField(max_length=50, blank=True, help_text="Szerokość geograficzna (np. 51.209)")
    longitude = models.CharField(max_length=50, blank=True, help_text="Długość geograficzna (np. 17.385)")
    
    def __str__(self): return f"{self.name} ({self.city})"
    class Meta: verbose_name = "Oddział"; verbose_name_plural = "Oddziały"

# --- DODAJ TO PRZED MODELEM VEHICLE ---
class Caretaker(models.Model):
    name = models.CharField(max_length=100, verbose_name="Imię i Nazwisko")
    phone = models.CharField(max_length=20, verbose_name="Telefon")
    email = models.EmailField(verbose_name="Email")
    photo = models.ImageField(upload_to='caretakers/', verbose_name="Zdjęcie (Avatar)", blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Opiekun oferty"
        verbose_name_plural = "Opiekunowie"

# --- 4. POJAZD (VEHICLE) ---
class Vehicle(models.Model):
    STATUS_CHOICES = [
        ('ON_YARD', 'Na placu'),
        ('RESERVED', 'Zarezerwowany'),
        ('SOLD', 'Sprzedany'),
    ]
    INVOICE_CHOICES = [
        ('VAT 23%', 'Faktura VAT 23%'),
        ('VAT MARŻA', 'Faktura VAT Marża'),
        ('UMOWA K-S', 'Umowa Kupna-Sprzedaży'),
    ]

    title = models.CharField(max_length=200, verbose_name="Tytuł ogłoszenia")
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    
    make = models.ForeignKey(CarMake, on_delete=models.CASCADE, verbose_name="Marka")
    model = models.ForeignKey(CarModel, on_delete=models.CASCADE, verbose_name="Model")
    generation = models.CharField(max_length=100, blank=True, verbose_name="Generacja (np. VII)")
    
    year = models.IntegerField(verbose_name="Rok produkcji")
    mileage = models.IntegerField(verbose_name="Przebieg (km)")
    capacity = models.IntegerField(verbose_name="Pojemność (cm3)")
    power = models.IntegerField(verbose_name="Moc (KM)")
    vin = models.CharField(max_length=17, unique=True, verbose_name="VIN")
    is_featured = models.BooleanField(default=False, verbose_name="Wyróżniony na głównej (Slider)")
    
    fuel_type = models.ForeignKey(FuelType, on_delete=models.SET_NULL, null=True, verbose_name="Paliwo")
    gearbox = models.ForeignKey(GearboxType, on_delete=models.SET_NULL, null=True, verbose_name="Skrzynia")
    body_type = models.ForeignKey(BodyType, on_delete=models.SET_NULL, null=True, verbose_name="Nadwozie")
    drive_type = models.ForeignKey(DriveType, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Napęd")
    
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Cena sprzedaży (Brutto)")
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Cena zakupu", blank=True, null=True)
    invoice_type = models.CharField(max_length=20, choices=INVOICE_CHOICES, default='VAT MARŻA', verbose_name="Rodzaj dokumentu")
    
    description = RichTextField(blank=True, verbose_name="Opis pojazdu")
    equipment = models.ManyToManyField(VehicleEquipment, blank=True, verbose_name="Wyposażenie")
    
    main_image = models.ImageField(upload_to='vehicles/', blank=True, null=True, verbose_name="Zdjęcie główne")
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, verbose_name="Lokalizacja")
    caretaker = models.ForeignKey(Caretaker, on_delete=models.SET_NULL, null=True, verbose_name="Opiekun oferty")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ON_YARD', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.make}-{self.model}-{self.year}-{self.id or ''}")
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('vehicle_detail', args=[self.slug])

    def __str__(self):
        return f"{self.make} {self.model} ({self.year})"
    
    class Meta:
        verbose_name = "Pojazd"
        verbose_name_plural = "Pojazdy"
        ordering = ['-created_at']

class VehicleImage(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='vehicles/gallery/')
    created_at = models.DateTimeField(auto_now_add=True)

class Lead(models.Model):
    STATUS_CHOICES = [('NEW', 'Nowy'), ('CONTACTED', 'W trakcie'), ('CLOSED', 'Zakończony')]
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, verbose_name="Pojazd")
    first_name = models.CharField(max_length=100, verbose_name="Imię")
    last_name = models.CharField(max_length=100, blank=True, verbose_name="Nazwisko")
    phone = models.CharField(max_length=20, verbose_name="Telefon")
    email = models.EmailField(blank=True, verbose_name="Email")
    message = models.TextField(verbose_name="Wiadomość")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NEW', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self): return f"Lead: {self.first_name} - {self.vehicle}"
    class Meta: verbose_name = "Zapytanie"; verbose_name_plural = "Zapytania (Leady)"