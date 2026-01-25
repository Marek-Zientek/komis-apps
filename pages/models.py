from django.db import models

# Create your models here.
from django.db import models
from ckeditor.fields import RichTextField

class Page(models.Model):
    title = models.CharField(max_length=200, verbose_name="Tytuł Strony")
    # Slug to część adresu URL, np. "o-nas" w adresie drupeo.pl/o-nas/
    slug = models.SlugField(unique=True, verbose_name="Adres URL (slug)")
    
    # To jest serce CMS-a - pole z edytorem wizualnym
    content = RichTextField(verbose_name="Treść strony")
    
    is_visible = models.BooleanField(default=True, verbose_name="Widoczna na stronie?")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Utworzono")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Zaktualizowano")

    class Meta:
        verbose_name = "Strona statyczna"
        verbose_name_plural = "Strony statyczne"

    def __str__(self):
        return self.title


class News(models.Model):
    title = models.CharField(max_length=200, verbose_name="Tytuł Artykułu")
    slug = models.SlugField(unique=True, verbose_name="Adres URL (slug)")
    
    # Zdjęcie na listę aktualności
    image = models.ImageField(upload_to='news/', verbose_name="Zdjęcie główne", blank=True, null=True)
    
    # Krótki tekst widoczny na liście przed kliknięciem
    short_description = models.TextField(verbose_name="Krótka zajawka (na listę)", max_length=500)
    
    # Pełna treść z edytorem
    content = RichTextField(verbose_name="Pełna treść artykułu")
    
    is_visible = models.BooleanField(default=True, verbose_name="Opublikowany?")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data dodania")

    class Meta:
        verbose_name = "Aktualność"
        verbose_name_plural = "Aktualności / Blog"
        ordering = ['-created_at'] # Najnowsze na górze

    def __str__(self):
        return self.title