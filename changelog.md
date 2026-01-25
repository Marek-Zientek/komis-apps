# DZIENNIK PROJEKTU - DRUPEO KOMIS

## ✅ ZROBIONE (Wdrożone i Przetestowane)
- **Frontend:**
  - Nowy design strony głównej (Hero, Wyszukiwarka, Kategorie).
  - Nowy design listy aut (`vehicle_list.html`) - siatka 3-kolumnowa, filtry sticky.
  - Nowy design szczegółów auta (`vehicle_detail.html`) - sidebar, karta opiekuna.
  - Naprawiony Dashboard (Panel Zarządu) - kafelki, wykresy, wygląd.
  - Skrzynka Odbiorcza CRM (`lead_list`, `lead_detail`) - nowoczesny widok wiadomości.
- **Backend:**
  - Model `Vehicle` z polami: statusy, marża, opiekun (ograniczony do personelu).
  - Model `Lead` (Formularz kontaktowy) - zapisuje imię, email, telefon, wiadomość.
  - Generowanie PDF Oferty Handlowej (Premium design, QR Code, zdjęcia).
  - Uprawnienia: Rozdział widoków dla Zarządu (wszystko) i Handlowców (tylko swoje).

## 🚧 W TRAKCIE / DO ZROBIENIA
1. **Galeria Zdjęć:**
   - [ ] Obsługa wielu zdjęć dla jednego auta (Model `VehicleImage`).
   - [ ] Karuzela w szczegółach auta.
   - [ ] **Efekt Hover:** Przewijanie zdjęć po najechaniu myszką na liście ofert.
2. **Raport PDF (Dashboard):**
   - [ ] Przycisk istnieje w HTML, ale brakuje logiki w `views.py` (generowanie podsumowania miesiąca).
3. **Powiadomienia E-mail:**
   - [ ] Użytkownik zgłasza, że "działają" (do weryfikacji czy SMTP wysyła powiadomienie do opiekuna o nowym leadzie).

## 📅 Ostatnia aktualizacja: 2026-01-23