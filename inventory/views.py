from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsAdminOrSuperuser
from .models import InventoryCategory, Brand, Unit, TaxProfile, Product
from .serializers import (
    InventoryCategorySerializer, BrandSerializer, 
    UnitSerializer, TaxProfileSerializer, ProductSerializer
)

class InventoryBaseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrSuperuser]

class InventoryCategoryViewSet(InventoryBaseViewSet):
    queryset = InventoryCategory.objects.all().order_by('name')
    serializer_class = InventoryCategorySerializer
    search_fields = ['name']

class BrandViewSet(InventoryBaseViewSet):
    queryset = Brand.objects.all().order_by('name')
    serializer_class = BrandSerializer

class UnitViewSet(InventoryBaseViewSet):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer

class TaxProfileViewSet(InventoryBaseViewSet):
    queryset = TaxProfile.objects.all()
    serializer_class = TaxProfileSerializer

class ProductViewSet(InventoryBaseViewSet):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'brand', 'is_active', 'track_expiry']
    search_fields = ['name', 'sku', 'hsn_code', 'location']
    ordering_fields = ['current_stock', 'selling_price', 'created_at']

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        # Admin ko dashboard pe alert dikhane ke liye
        queryset = self.get_queryset().filter(is_active=True)
        low_stock_qs = [p for p in queryset if p.is_low_stock]
        serializer = self.get_serializer(low_stock_qs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['patch'])
    def manual_adjustment(self, request, pk=None):
        # Ye bhi sirf AdminOrSuperuser hi kar payega permission_classes ki wajah se
        product = self.get_object()
        try:
            adjustment = float(request.data.get('adjustment', 0))
            reason = request.data.get('reason', 'Manual adjustment by admin')
            
            product.current_stock += adjustment
            product.save()

            return Response({
                'status': 'Stock adjusted successfully',
                'new_stock': product.current_stock,
                'admin': request.user.username,
                'reason': reason
            })
        except (ValueError, TypeError):
            return Response({'error': 'Invalid adjustment value'}, status=400)