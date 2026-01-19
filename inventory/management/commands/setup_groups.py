from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from inventory.models import Vehicle, Lead, Reservation, Branch

class Command(BaseCommand):
    help = 'Konfiguracja grup i uprawnień'  # Skrócony opis, żeby uniknąć błędu

    def handle(self, *args, **options):
        self.stdout.write("Konfiguracja grup i uprawnień...")

        # --- 1. DEFINICJA GRUP ---
        groups_config = {
            'Prezes': {
                'desc': 'Pełny dostęp do wszystkiego, statystyki finansowe, usuwanie',
                'models': {
                    Vehicle: ['add', 'change', 'delete', 'view'],
                    Lead: ['add', 'change', 'delete', 'view'],
                    Reservation: ['add', 'change', 'delete', 'view'],
                    Branch: ['add', 'change', 'delete', 'view'],
                }
            },
            'Kierownik Salonu': {
                'desc': 'Zarządzanie autami i handlowcami w swoim salonie',
                'models': {
                    Vehicle: ['add', 'change', 'view'],
                    Lead: ['add', 'change', 'view'],
                    Reservation: ['add', 'change', 'view'],
                    Branch: ['change', 'view'],
                }
            },
            'Handlowiec': {
                'desc': 'Obsługa własnych aut i klientów',
                'models': {
                    Vehicle: ['add', 'change', 'view'],
                    Lead: ['add', 'change', 'view'],
                    Reservation: ['add', 'change', 'view'],
                }
            },
            'Sekretariat': {
                'desc': 'Fakturowanie, dokumenty, podgląd aut',
                'models': {
                    Vehicle: ['view'],
                    Lead: ['view'],
                    Reservation: ['view'],
                }
            }
        }

        # --- 2. TWORZENIE GRUP I PRZYPISYWANIE PRAW ---
        for group_name, config in groups_config.items():
            group, created = Group.objects.get_or_create(name=group_name)
            if created:
                self.stdout.write(f" - Utworzono grupę: {group_name}")
            else:
                self.stdout.write(f" - Aktualizacja grupy: {group_name}")

            # Czyścimy stare uprawnienia
            group.permissions.clear()

            for model_class, perms in config['models'].items():
                content_type = ContentType.objects.get_for_model(model_class)
                
                for perm in perms:
                    codename = f"{perm}_{model_class._meta.model_name}"
                    try:
                        permission = Permission.objects.get(content_type=content_type, codename=codename)
                        group.permissions.add(permission)
                    except Permission.DoesNotExist:
                        self.stdout.write(self.style.WARNING(f"   ! Nie znaleziono uprawnienia: {codename}"))

            self.stdout.write(self.style.SUCCESS(f"   + Przypisano uprawnienia dla: {group_name}"))

        self.stdout.write(self.style.SUCCESS("ZAKOŃCZONO: Grupy zostały skonfigurowane!"))