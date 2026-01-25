from django.contrib import admin
from .models import Page, News

@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_visible', 'updated_at')
    search_fields = ('title', 'content')
    # Automatyczne tworzenie sluga z tytułu
    prepopulated_fields = {'slug': ('title',)}
    list_filter = ('is_visible',)

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'is_visible')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    list_filter = ('is_visible', 'created_at')