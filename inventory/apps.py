from django.apps import AppConfig

class InventoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'inventory'

    def ready(self):
        # TA LINIA JEST NAJWAŻNIEJSZA - BEZ NIEJ MAILE NIE RUSZĄ AUTOMATYCZNIE!
        import inventory.signals