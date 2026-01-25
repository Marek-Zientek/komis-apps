from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Lead

@receiver(post_save, sender=Lead)
def send_lead_notification(sender, instance, created, **kwargs):
    """
    Ten sygnał uruchamia się automatycznie po zapisaniu nowego Leada (zapytania).
    Wysyła DWA maile:
    1. Do Pracowników (Ty + Handlowiec) - z danymi klienta.
    2. Do Klienta - z podziękowaniem i potwierdzeniem.
    """
    if created:
        # --- 1. MAIL WEWNĘTRZNY (DLA CIEBIE I HANDLOWCA) ---
        subject_staff = f"🔔 NOWY LEAD: {instance.first_name} {instance.last_name}"
        message_staff = f"""
        Wpłynęło nowe zapytanie z formularza na stronie!

        DANE KLIENTA:
        -------------------------------------------
        Imię i nazwisko: {instance.first_name} {instance.last_name}
        Telefon: {instance.phone}
        E-mail: {instance.email}
        
        SAMOCHÓD:
        -------------------------------------------
        Pojazd: {instance.vehicle.title}
        Cena: {instance.vehicle.price} PLN
        Link w CRM: https://drupeo.pl/crm/lead/{instance.id}/

        TREŚĆ WIADOMOŚCI:
        -------------------------------------------
        "{instance.message}"
        """
        
        # Budujemy listę odbiorców (Handlowiec + Prezes)
        recipient_list = []
        
        # Dodaj opiekuna auta (jeśli ma wpisany email)
        if instance.vehicle.caretaker and instance.vehicle.caretaker.email:
            recipient_list.append(instance.vehicle.caretaker.email)

        # Dodaj główny email kontaktowy (Prezesa) jako kopię
        if hasattr(settings, 'CONTACT_EMAIL') and settings.CONTACT_EMAIL:
            if settings.CONTACT_EMAIL not in recipient_list:
                recipient_list.append(settings.CONTACT_EMAIL)

        # Wysyłka do firmy
        if recipient_list:
            try:
                send_mail(
                    subject_staff,
                    message_staff,
                    settings.DEFAULT_FROM_EMAIL,
                    recipient_list,
                    fail_silently=True
                )
            except Exception as e:
                print(f"Błąd wysyłki do pracowników: {e}")

        # --- 2. MAIL DLA KLIENTA (AUTORESPONDER) ---
        if instance.email:
            subject_client = f"Potwierdzenie zapytania - {instance.vehicle.title}"
            message_client = f"""
            Dzień dobry {instance.first_name},

            Dziękujemy za kontakt z salonem Drupeo Komis.
            Potwierdzamy otrzymanie Twojego zapytania dotyczącego samochodu: 
            
            {instance.vehicle.title}

            Nasz doradca handlowy zapozna się z Twoją wiadomością i skontaktuje się z Tobą najszybciej jak to możliwe (zazwyczaj w ciągu 24h).

            ---
            Pozdrawiamy,
            Zespół Drupeo.pl
            Tel: +48 519 022 421
            """
            
            # Wysyłka do klienta
            try:
                send_mail(
                    subject_client,
                    message_client,
                    settings.DEFAULT_FROM_EMAIL,
                    [instance.email], # Lista z jednym adresem - klienta
                    fail_silently=True
                )
            except Exception as e:
                print(f"Błąd wysyłki do klienta: {e}")