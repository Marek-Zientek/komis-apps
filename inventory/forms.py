from django import forms
from .models import Lead
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

# USUNIĘTO BŁĘDNĄ LINIĘ: from .models import ContactForm

# --- 1. FORMULARZ KONTAKTOWY (ModelForm - zapisuje do CRM) ---
class ContactForm(forms.Form):
    first_name = forms.CharField(
        label="Imię",
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jan'})
    )
    last_name = forms.CharField(
        label="Nazwisko",
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Kowalski'})
    )
    phone = forms.CharField(
        label="Telefon",
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+48 ...'})
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'jan@example.com'})
    )
    message = forms.CharField(
        label="Wiadomość",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Dzień dobry, jestem zainteresowany...'})
    )
    
    # --- NOWOŚĆ: ZGODA RODO ---
    rodo_accept = forms.BooleanField(
        required=True,
        label="Wyrażam zgodę na przetwarzanie danych osobowych w celu kontaktu zwrotnego. Zapoznałem się z Polityką Prywatności.",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    # --- NOWOŚĆ: HONEYPOT (Pułapka na boty) ---
    # To pole ukryjemy w CSS. Jeśli bot je wypełni, wiemy że to spam.
    trap = forms.CharField(
        required=False, 
        widget=forms.HiddenInput() # Ukryte pole
    )

    def clean(self):
        cleaned_data = super().clean()
        trap_value = cleaned_data.get('trap')

        # Jeśli pułapka jest wypełniona -> to BOT!
        if trap_value:
            raise forms.ValidationError("Wykryto spam.")
            
        return cleaned_data

# --- 2. FORMULARZ FINANSOWANIA ---
class FinancingForm(forms.ModelForm):
    FINANCING_TYPE = [
        ('LEASING', 'Leasing Operacyjny'),
        ('CREDIT', 'Kredyt Samochodowy'),
        ('RENT', 'Najem Długoterminowy'),
    ]
    
    # Dodatkowe pola, niebędące w modelu Lead, ale potrzebne w formularzu
    financing_type = forms.ChoiceField(choices=FINANCING_TYPE, label="Rodzaj finansowania", widget=forms.Select(attrs={'class': 'form-select'}))
    own_contribution = forms.CharField(label="Wpłata własna (PLN)", widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'formOwnContribution'}))
    period = forms.CharField(label="Okres (miesiące)", widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'formPeriod'}))
    vehicle_link = forms.CharField(required=False, label="Link do auta (opcjonalnie)", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Wklej link do oferty'}))

    class Meta:
        model = Lead
        fields = ['first_name', 'last_name', 'phone', 'email'] # message wygenerujemy sami
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Imię'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nazwisko'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telefon'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'E-mail'}),
        }
        labels = {
            'first_name': 'Imię', 'last_name': 'Nazwisko', 'phone': 'Telefon', 'email': 'E-mail'
        }

# --- 3. FORMULARZ REJESTRACJI KLIENTA ---
class ClientRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adres e-mail")
    first_name = forms.CharField(required=True, label="Imię")
    last_name = forms.CharField(required=True, label="Nazwisko")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user