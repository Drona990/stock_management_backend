from rest_framework import viewsets
from .models import Supplier, Purchase, Sale
from .serializers import SupplierSerializer, PurchaseSerializer, SaleSerializer
from core.permissions import IsAdminOrSuperuser

class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAdminOrSuperuser]


class PurchaseViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.all().order_by('-purchase_date')
    serializer_class = PurchaseSerializer
    permission_classes = [IsAdminOrSuperuser]

    def perform_create(self, serializer):
        print(f"👤 Creating Purchase for User: {self.request.user}")
        serializer.save(created_by=self.request.user)

class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all().order_by('-sale_date')
    serializer_class = SaleSerializer
    permission_classes = [IsAdminOrSuperuser]

    def perform_create(self, serializer):
        import uuid
        inv = f"INV-{uuid.uuid4().hex[:6].upper()}"
        serializer.save(created_by=self.request.user, invoice_no=inv)