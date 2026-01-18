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