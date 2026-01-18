from django.core.management.base import BaseCommand
from inventory.models import CarMake, CarModel

class Command(BaseCommand):
    help = 'Ładuje popularne marki i modele samochodów do bazy'

    def handle(self, *args, **kwargs):
        data = {
            'Audi': ['A1', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'Q2', 'Q3', 'Q5', 'Q7', 'Q8', 'TT', 'R8'],
            'BMW': ['Seria 1', 'Seria 2', 'Seria 3', 'Seria 4', 'Seria 5', 'Seria 7', 'X1', 'X3', 'X5', 'X6', 
'X7', 'M3', 'M4', 'M5'],
            'Volkswagen': ['Golf', 'Passat', 'Polo', 'Tiguan', 'Touareg', 'Arteon', 'T-Roc', 'Touran', 'Caddy', 
'Transporter', 'Up!'],
            'Toyota': ['Yaris', 'Corolla', 'Auris', 'Avensis', 'Camry', 'RAV4', 'C-HR', 'Land Cruiser', 'Prius', 
'Hilux', 'Aygo'],
            'Mercedes-Benz': ['Klasa A', 'Klasa C', 'Klasa E', 'Klasa S', 'CLA', 'CLS', 'GLA', 'GLC', 'GLE', 
'GLS', 'Klasa G'],
            'Opel': ['Corsa', 'Astra', 'Insignia', 'Mokka', 'Crossland', 'Grandland', 'Zafira', 'Vivaro', 
'Adam'],
            'Ford': ['Fiesta', 'Focus', 'Mondeo', 'Kuga', 'Puma', 'Mustang', 'Ranger', 'Transit', 'S-Max'],
            'Skoda': ['Fabia', 'Octavia', 'Superb', 'Kodiaq', 'Karoq', 'Kamiq', 'Scala', 'Rapid', 'Citigo'],
            'Kia': ['Ceed', 'Sportage', 'Rio', 'Stonic', 'Sorento', 'Picanto', 'Xceed', 'Niro', 'Optima'],
            'Hyundai': ['i20', 'i30', 'Tucson', 'Santa Fe', 'Kona', 'Elantra', 'IONIQ'],
            'Volvo': ['XC40', 'XC60', 'XC90', 'S60', 'S90', 'V60', 'V90'],
            'Mazda': ['2', '3', '6', 'CX-3', 'CX-30', 'CX-5', 'CX-60', 'MX-5'],
            'Renault': ['Clio', 'Megane', 'Captur', 'Kadjar', 'Talisman', 'Koleos', 'Arkana', 'Master'],
            'Peugeot': ['208', '308', '508', '2008', '3008', '5008', 'Partner', 'Rifter'],
            'Honda': ['Civic', 'CR-V', 'HR-V', 'Jazz', 'Accord'],
            'Nissan': ['Qashqai', 'Juke', 'X-Trail', 'Micra', 'Leaf', 'Navara'],
            'Fiat': ['500', 'Panda', 'Tipo', 'Ducato', 'Doblo'],
            'Dacia': ['Duster', 'Sandero', 'Logan', 'Jogger'],
            'Seat': ['Ibiza', 'Leon', 'Ateca', 'Arona', 'Tarraco'],
            'Lexus': ['IS', 'NX', 'RX', 'UX', 'ES', 'LS']
        }

        self.stdout.write("Rozpoczynam importowanie...")

        for make_name, models_list in data.items():
            make_obj, created = CarMake.objects.get_or_create(name=make_name)
            if created:
                self.stdout.write(f"Dodano markę: {make_name}")
            
            for model_name in models_list:
                _, m_created = CarModel.objects.get_or_create(make=make_obj, name=model_name)

        self.stdout.write(self.style.SUCCESS('GOTOWE! Baza załadowana.'))
