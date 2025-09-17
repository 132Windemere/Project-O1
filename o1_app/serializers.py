from rest_framework import serializers
from .models import InteractionData

class InteractionDataSerializer(serializers.modelSerializer):
    class Meta:
        model = InteractionData
        fields =  ["user_prompts", "llm_response", "timestamp", "username",]