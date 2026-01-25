from django.urls import path
from . import views

urlpatterns = [
    # To wyłapie każdy adres po /strona/, np. /strona/o-nas/
    path('<slug:slug>/', views.page_detail, name='page_detail'),
]