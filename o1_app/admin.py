from django.contrib import admin
from .models import InteractionData

@admin.register(InteractionData)
class InteractionAdmin(admin.ModelAdmin):
    list_display = [
    "user_prompts",
    "llm_responses",
    "timestamp",
    "search_vector",
    "username",
    ]
