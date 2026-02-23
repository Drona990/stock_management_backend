from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from inventory.models import Wastage
from .models import StockLog
from .serializers import StockLogSerializer, WastageSerializer
from core.permissions import IsAdminOrSuperuser


class StockLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Sirf Read-Only hai kyunki Ledger entries manually badli nahi jani chahiye.
    Ye sirf signals ke zariye banti hain.
    """
    queryset = StockLog.objects.all().order_by('-created_at')
    serializer_class = StockLogSerializer
    permission_classes = [IsAdminOrSuperuser]
    
    # 🔍 Filters: Product wise, Type wise (Purchase/Sale), or Date wise
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'transaction_type', 'reference_id']
    search_fields = ['note', 'reference_id', 'product__name']
    ordering_fields = ['created_at', 'quantity_changed']

    def get_queryset(self):
        # Optional: Agar specific date range filter chahiye
        queryset = super().get_queryset()
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date and end_date:
            queryset = queryset.filter(created_at__range=[start_date, end_date])
        return queryset
    

class WastageViewSet(viewsets.ModelViewSet):
    queryset = Wastage.objects.all().order_by('-wasted_at')
    serializer_class = WastageSerializer
    permission_classes = [IsAdminOrSuperuser]

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)