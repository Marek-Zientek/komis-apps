from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404
from .models import Page

def page_detail(request, slug):
    # Pobieramy stronę o danym slugu (np. 'regulamin' lub 'o-nas')
    # is_visible=True zapobiega podglądaniu szkiców przez klientów
    page = get_object_or_404(Page, slug=slug, is_visible=True)
    
    return render(request, 'pages/page_detail.html', {'page': page})