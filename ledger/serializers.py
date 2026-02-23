from rest_framework import serializers

from inventory.models import Wastage
from .models import StockLog

class StockLogSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    unit_name = serializers.ReadOnlyField(source='product.base_unit.short_name')

    class Meta:
        model = StockLog
        fields = [
            'id', 'product', 'product_name', 'unit_name', 
            'transaction_type', 'quantity_changed', 
            'balance_after', 'reference_id', 'note', 'created_at'
        ]


class WastageSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    class Meta:
        model = Wastage
        fields = '__all__'
        read_only_fields = ['reported_by']