from django import forms
from .models import Lead

class ContactForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ['first_name', 'phone', 'message']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jan Kowalski'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+48 ...'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Dzień dobry, jestem zainteresowany...'}),
        }


# --- DODAJ TO POD ContactForm W inventory/forms.py ---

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