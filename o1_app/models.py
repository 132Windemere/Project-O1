from django.db import models
from django.contrib.postgres.search import SearchVectorField, SearchVector

class InteractionData(models.Model):
    user_prompts = models.TextField()
    llm_responses = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    search_vector = SearchVectorField()
    username = models.CharField(max_length=20)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs) # Call the parent save first
        # Update the search vector after the object has an ID
        InteractionData.objects.filter(pk=self.pk).update(
            search_vector=SearchVector('user_prompts', 'llm_responses')
        )

    def __str__(self):
        return f"{self.user_prompts} - {self.llm_responses}"