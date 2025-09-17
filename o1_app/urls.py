from django.contrib import admin
from django.urls import path
from .views import InteractionDataAPIView, InteractionDataRetrieveUpdateDestroyAPIView
from o1_app.views import MixtralRecommendationView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("eivibes.com/recommend/", MixtralRecommendationView.as_view(), name="mixtral-recommendation"),
    path("interaction", InteractionDataAPIView.as_view(), name="interaction-list-create"),
    path("interaction/<int:pk>/", InteractionDataRetrieveUpdateDestroyAPIView.as_view(), name="interaction-detail"),
]
