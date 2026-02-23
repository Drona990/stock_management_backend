from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    InventoryCategoryViewSet, BrandViewSet, UnitViewSet, 
    TaxProfileViewSet, ProductViewSet
)

router = DefaultRouter()
router.register(r'categories', InventoryCategoryViewSet)
router.register(r'brands', BrandViewSet)
router.register(r'units', UnitViewSet)
router.register(r'tax-profiles', TaxProfileViewSet)
router.register(r'products', ProductViewSet)

urlpatterns = [
    path('', include(router.urls)),
]