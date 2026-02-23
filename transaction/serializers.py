from rest_framework import serializers
from django.db import transaction
from .models import Supplier, Purchase, PurchaseItem, Sale, SaleItem
from decimal import Decimal 


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'

class PurchaseItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    product_barcode = serializers.ReadOnlyField(source='product.sku')
    class Meta:
        model = PurchaseItem
        fields = '__all__'

class PurchaseSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True, read_only=True)
    items_data = serializers.JSONField(write_only=True)
    supplier_name = serializers.ReadOnlyField(source='supplier.name')


    class Meta:
        model = Purchase
        fields = '__all__'

    def create(self, validated_data):
        items_raw = validated_data.pop('items_data')
        print("\n🚀 --- PURCHASE TRANSACTION STARTED ---")
        try:
            with transaction.atomic():
                purchase = Purchase.objects.create(**validated_data)
                print(f"📦 Header Created. Bill No: {purchase.bill_number}")
                
                for idx, item in enumerate(items_raw):
                    print(f"   🔹 Processing Item {idx+1}: Prod ID {item['product']}")
                    PurchaseItem.objects.create(
                        purchase=purchase,
                        product_id=item['product'],
                        quantity=item['quantity'],
                        unit_price=item['unit_price'],
                        tax_percentage=item.get('tax_percentage', 0)
                    )
                
                purchase.update_totals()
                print("🏁 Transaction Success!")
                return purchase
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            raise serializers.ValidationError(str(e))


class SaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    # 💡 YE LINE ADD KARO: Ye Product table se SKU (Barcode) ko fetch karega
    product_barcode = serializers.ReadOnlyField(source='product.sku') 

    class Meta:
        model = SaleItem
        # 💡 '__all__' ki jagah fields define karna better hai taaki barcode list mein aaye
        fields = [
            'id', 'product', 'product_name', 'product_barcode', 
            'quantity', 'unit_price', 'tax_percentage', 'line_total'
        ]



class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True, read_only=True)
    items_data = serializers.JSONField(write_only=True)

    class Meta:
        model = Sale
        fields = '__all__'

    def create(self, validated_data):
        items_raw = validated_data.pop('items_data')
        print("\n💰 --- SALE TRANSACTION STARTED ---")
        try:
            with transaction.atomic():
                sale = Sale.objects.create(**validated_data)
                for item in items_raw:
                    # 💡 FIXED: Har item ke data ko pehle hi Decimal mein badlo
                    # Isse Model ke save() method ko float kabhi milega hi nahi
                    SaleItem.objects.create(
                        sale=sale,
                        product_id=item['product'],
                        quantity=Decimal(str(item['quantity'])), # 👈 Decimal Fix
                        unit_price=Decimal(str(item['unit_price'])), # 👈 Decimal Fix
                        tax_percentage=Decimal(str(item.get('tax_percentage', 0))) # 👈 Decimal Fix
                    )
                sale.update_totals()
                print("🏁 Sale Success!")
                return sale
        except Exception as e:
            print(f"❌ ERROR in Serializer: {str(e)}")
            raise serializers.ValidationError(str(e))