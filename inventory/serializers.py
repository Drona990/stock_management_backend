from rest_framework import serializers
from .models import InventoryCategory, Brand, Unit, TaxProfile, Product

class InventoryCategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(source='inventory_products.count', read_only=True)

    class Meta:
        model = InventoryCategory
        fields = ['id', 'name', 'description', 'product_count']

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'

class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = '__all__'

class TaxProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxProfile
        fields = '__all__'




class ProductSerializer1(serializers.ModelSerializer):
    # Detail dikhane ke liye (Read Only) - Linked via 'source' to match your model
    category_details = InventoryCategorySerializer(source='category', read_only=True)
    unit_details = UnitSerializer(source='base_unit', read_only=True) # 💡 Fixed: source is 'base_unit'
    tax_details = TaxProfileSerializer(source='tax_profile', read_only=True)
    brand_details = BrandSerializer(source='brand', read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 
            'name', 
            'sku', 
            'hsn_code', 
            'category', 
            'category_details',
            'brand', 
            'brand_details', 
            'base_unit', # 💡 Changed from 'unit' to match your Model
            'unit_details', 
            'tax_profile', 
            'tax_details',
            'current_stock', 
            'min_stock_level', 
            'max_stock_level',
            'purchase_price', 
            'last_purchase_price', 
            'selling_price',
            'location', 
            'is_tax_inclusive', 
            'track_expiry', 
            'is_active', 
            'image',
            'is_low_stock', 
            # Strategy Fields (Jo pehle miss ho rahi thi)
            'is_pack_item', 
            'purchase_unit_name', 
            'conversion_factor',
            'created_at', 
            'updated_at'
        ]
        read_only_fields = ['current_stock', 'last_purchase_price', 'created_at', 'updated_at']

    # --- Custom Stock Summary Logic ---
    def get_stock_summary(self, obj):
        if obj.is_pack_item and obj.conversion_factor > 0:
            bulk_qty = obj.current_stock // obj.conversion_factor
            loose_qty = obj.current_stock % obj.conversion_factor
            return f"{int(bulk_qty)} {obj.purchase_unit_name} and {loose_qty} {obj.base_unit.short_name}"
        return f"{obj.current_stock} {obj.base_unit.short_name}"

    # --- Validations ---
    def validate_selling_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Selling price must be greater than zero.")
        return value

    def validate(self, data):
        """
        Check that conversion_factor is not zero if it's a pack item.
        """
        if data.get('is_pack_item') and data.get('conversion_factor', 0) <= 0:
            raise serializers.ValidationError({
                "conversion_factor": "Ratio (Conversion Factor) must be greater than 0 for pack items."
            })
        return data
    



class ProductSerializer(serializers.ModelSerializer):
    # Detail dikhane ke liye (Read Only)
    category_details = InventoryCategorySerializer(source='category', read_only=True)
    unit_details = UnitSerializer(source='base_unit', read_only=True)
    tax_details = TaxProfileSerializer(source='tax_profile', read_only=True)
    brand_details = BrandSerializer(source='brand', read_only=True)
    
    # 💡 Extra Computed Field: Flutter dashboard pe sundar stock dikhane ke liye
    stock_summary = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'sku', 'hsn_code', 'category', 'category_details',
            'brand', 'brand_details', 'base_unit', 'unit_details', 
            'tax_profile', 'tax_details', 'current_stock', 'stock_summary',
            'min_stock_level', 'max_stock_level', 'purchase_price', 
            'last_purchase_price', 'selling_price', 'location', 
            'is_tax_inclusive', 'track_expiry', 'is_active', 'image',
            'is_low_stock', 'is_pack_item', 'purchase_unit_name', 
            'conversion_factor', 'created_at', 'updated_at'
        ]
        read_only_fields = ['current_stock', 'last_purchase_price', 'created_at', 'updated_at']

    # --- ⚖️ Intelligent Stock Logic ---
    def get_stock_summary(self, obj):
        """
        Example: Agar 25 eggs hain aur 1 crate = 24, 
        toh ye return karega "1 Crate and 1 Piece"
        """
        try:
            if obj.is_pack_item and obj.conversion_factor > 0:
                bulk_qty = int(obj.current_stock // obj.conversion_factor)
                loose_qty = obj.current_stock % obj.conversion_factor
                
                # Agar loose_qty 0 hai toh sirf bulk dikhao
                if loose_qty == 0:
                    return f"{bulk_qty} {obj.purchase_unit_name}"
                return f"{bulk_qty} {obj.purchase_unit_name} & {loose_qty} {obj.base_unit.short_name}"
            
            return f"{obj.current_stock} {obj.base_unit.short_name}"
        except Exception:
            return f"{obj.current_stock}"

    # --- 🛡️ Validations ---
    def validate_selling_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Selling price must be greater than zero.")
        return value

    def validate(self, data):
        # 1. Conversion Factor Validation
        if data.get('is_pack_item') and data.get('conversion_factor', 0) <= 0:
            raise serializers.ValidationError({
                "conversion_factor": "Conversion ratio must be greater than 0 for pack items."
            })
        
        # 2. Margin Check (Optional but Professional)
        p_price = data.get('purchase_price')
        s_price = data.get('selling_price')
        if p_price and s_price and s_price < p_price:
            # Ye sirf warning hai, error nahi (Business loss check)
            pass 
            
        return data