from django.apps import AppConfig
from django.conf import settings
import nltk


class IntegrationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'integrations'

    def ready(self):
        # --- Ensure NLTK resources are loaded once ---
        for resource in settings.NLTK_RESOURCES:
            try:
                nltk.data.find(f"corpora/{resource}")
            except LookupError:
                nltk.download(resource, quiet=True)

        # --- Initialize text analysis service once ---
        from .analyzer_service import _service_singleton
        _service_singleton.initialize()
