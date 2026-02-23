from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StockLogViewSet, WastageViewSet

router = DefaultRouter()
router.register(r'logs', StockLogViewSet)
router.register(r'wastage', WastageViewSet)

urlpatterns = [
    path('', include(router.urls)),
]