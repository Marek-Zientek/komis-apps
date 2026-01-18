from django.core.management.base import BaseCommand
from inventory.models import CarMake, CarModel, FuelType, GearboxType, BodyType, DriveType, EquipmentCategory

class Command(BaseCommand):
    help = 'Ładuje domyślne dane słownikowe do bazy danych (Marki, Paliwa, etc.)'

    def handle(self, *args, **kwargs):
        self.stdout.write("Rozpoczynam ładowanie danych...")

        # --- 1. RODZAJE PALIWA ---
        paliwa = ["Benzyna", "Diesel", "Benzyna + LPG", "Hybryda (HEV)", "Hybryda Plug-in (PHEV)", "Elektryczny (EV)", "Wodór"]
        for nazwa in paliwa:
            FuelType.objects.get_or_create(name=nazwa)
        self.stdout.write(self.style.SUCCESS(f"-> Dodano {len(paliwa)} rodzajów paliwa."))

        # --- 2. SKRZYNIE BIEGÓW ---
        skrzynie = ["Manualna", "Automatyczna (hydrauliczna)", "Automatyczna (dwusprzęgłowa DSG/S-tronic)", "Bezstopniowa (CVT)", "Półautomatyczna"]
        for nazwa in skrzynie:
            GearboxType.objects.get_or_create(name=nazwa)
        self.stdout.write(self.style.SUCCESS(f"-> Dodano {len(skrzynie)} skrzyń biegów."))

        # --- 3. NADWOZIA ---
        nadwozia = ["Sedan", "Kombi", "Hatchback", "SUV", "Crossover", "Coupe", "Cabrio", "Minivan", "Van / Bus", "Pickup", "Liftback"]
        for nazwa in nadwozia:
            BodyType.objects.get_or_create(name=nazwa)
        self.stdout.write(self.style.SUCCESS(f"-> Dodano {len(nadwozia)} typów nadwozia."))

        # --- 4. NAPĘD ---
        napedy = ["Na przednie koła (FWD)", "Na tylne koła (RWD)", "4x4 (Dołączany automatycznie)", "4x4 (Stały)", "4x4 (Dołączany ręcznie)"]
        for nazwa in napedy:
            DriveType.objects.get_or_create(name=nazwa)
        self.stdout.write(self.style.SUCCESS(f"-> Dodano {len(napedy)} rodzajów napędu."))

        # --- 5. KATEGORIE WYPOSAŻENIA ---
        kategorie = ["Bezpieczeństwo", "Komfort i dodatki", "Multimedia", "Oświetlenie", "Wygląd zewnętrzny (Styling)", "Inne"]
        for index, nazwa in enumerate(kategorie, 1):
            EquipmentCategory.objects.get_or_create(name=nazwa, defaults={'order': index})
        self.stdout.write(self.style.SUCCESS("-> Dodano kategorie wyposażenia."))

        # --- 6. MARKI I MODELE ---
        samochody = {
            "Audi": ["A1", "A3", "A4", "A5", "A6", "A7", "A8", "Q3", "Q5", "Q7", "Q8", "TT", "e-tron"],
            "BMW": ["Seria 1", "Seria 3", "Seria 4", "Seria 5", "Seria 7", "X1", "X3", "X5", "X6", "X7", "M3", "M5"],
            "Mercedes-Benz": ["Klasa A", "Klasa C", "Klasa E", "Klasa S", "CLA", "CLS", "GLA", "GLC", "GLE", "G-Klasa", "Vito", "Sprinter"],
            "Volkswagen": ["Golf", "Passat", "Polo", "Tiguan", "Touareg", "Arteon", "T-Roc", "Caddy", "Transporter", "Multivan"],
            "Toyota": ["Yaris", "Corolla", "Auris", "Avensis", "Camry", "RAV4", "C-HR", "Land Cruiser", "Prius", "Aygo", "Highlander"],
            "Skoda": ["Fabia", "Octavia", "Superb", "Kodiaq", "Karoq", "Kamiq", "Scala", "Rapid", "Enyaq"],
            "Ford": ["Focus", "Mondeo", "Fiesta", "Kuga", "Mustang", "Ranger", "S-Max", "Galaxy", "Transit"],
            "Opel": ["Astra", "Corsa", "Insignia", "Mokka", "Zafira", "Crossland", "Grandland"],
            "Renault": ["Clio", "Megane", "Talisman", "Captur", "Kadjar", "Espace", "Master", "Trafic", "Arkana"],
            "Peugeot": ["208", "308", "508", "2008", "3008", "5008", "Partner", "Boxer", "Rifter"],
            "Citroen": ["C3", "C4", "C5", "Berlingo", "Jumper", "SpaceTourer"],
            "Hyundai": ["i20", "i30", "Tucson", "Santa Fe", "Kona", "Ioniq", "Elantra"],
            "Kia": ["Ceed", "Sportage", "Rio", "Sorento", "Stinger", "Xceed", "Niro"],
            "Volvo": ["S60", "S90", "V60", "V90", "XC40", "XC60", "XC90"],
            "Mazda": ["3", "6", "CX-3", "CX-5", "CX-30", "MX-5", "CX-60"],
            "Honda": ["Civic", "CR-V", "HR-V", "Jazz", "Accord"],
            "Nissan": ["Qashqai", "Juke", "X-Trail", "Micra", "Navara", "Leaf"],
            "Fiat": ["500", "Panda", "Tipo", "Ducato", "Doblo"],
            "Seat": ["Leon", "Ibiza", "Ateca", "Arona", "Tarraco"],
            "Dacia": ["Duster", "Sandero", "Jogger", "Spring"],
            "Lexus": ["IS", "NX", "RX", "UX", "ES", "LS"],
            "Jeep": ["Grand Cherokee", "Wrangler", "Compass", "Renegade"],
            "Land Rover": ["Range Rover", "Discovery", "Defender", "Evoque"],
            "Porsche": ["911", "Cayenne", "Macan", "Panamera", "Taycan"],
            "Mini": ["Cooper", "Countryman", "Clubman"],
            "Alfa Romeo": ["Giulia", "Stelvio", "Tonale"],
            "Suzuki": ["Vitara", "Swift", "Jimny", "SX4 S-Cross"],
            "Subaru": ["Forester", "Outback", "Impreza", "XV"],
            "Mitsubishi": ["Outlander", "ASX", "Eclipse Cross", "L200"],
        }

        licznik_modeli = 0
        for marka_nazwa, modele_lista in samochody.items():
            marka_obj, created = CarMake.objects.get_or_create(name=marka_nazwa)
            for model_nazwa in modele_lista:
                _, created = CarModel.objects.get_or_create(make=marka_obj, name=model_nazwa)
                if created:
                    licznik_modeli += 1

        self.stdout.write(self.style.SUCCESS(f"-> Zaktualizowano {len(samochody)} marek i dodano nowe modele."))
        self.stdout.write(self.style.SUCCESS("GOTOWE! Baza została uzupełniona."))