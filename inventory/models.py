from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

class InventoryCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Inventory Categories"

    def __str__(self):
        return self.name
    


class Brand(models.Model):
    # e.g., Amul, Coca Cola, Nestle
    name = models.CharField(max_length=100, unique=True)
    origin = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name
    


class Unit(models.Model):
    name = models.CharField(max_length=50, unique=True)
    short_name = models.CharField(max_length=10) # kg, ltr, pcs

    def __str__(self):
        return f"{self.name} ({self.short_name})"
    


class TaxProfile(models.Model):
    name = models.CharField(max_length=50)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.name} ({self.tax_percentage}%)"
    


class Product(models.Model):
    # --- Basic Info ---
    name = models.CharField(max_length=255)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True)
    category = models.ForeignKey(InventoryCategory, on_delete=models.CASCADE, related_name='inventory_products')
    
    # --- Identification & Compliance ---
    sku = models.CharField(max_length=100, unique=True, help_text="Barcode / Stock Keeping Unit")
    hsn_code = models.CharField(max_length=20, blank=True, null=True, help_text="GST HSN Code")


    # --- ⚖️ The Universal Unit Logic ---
    base_unit = models.ForeignKey(Unit, on_delete=models.PROTECT,null=True, blank=True, related_name='base_products') # e.g. Gram, ML, Piece
    is_pack_item = models.BooleanField(default=False) 
    purchase_unit_name = models.CharField(max_length=50, blank=True, null=True, help_text="e.g. Box of 24, 5kg Bag, 10Ltr Can")
    conversion_factor = models.DecimalField(
        max_digits=12, 
        decimal_places=3, 
        default=1.000,
        help_text="Base units per Purchase unit (e.g. 1 Box = 24 Pieces, so factor is 24)"
    )

    current_stock = models.DecimalField(max_digits=12, decimal_places=3, default=0.000)
    min_stock_level = models.DecimalField(max_digits=12, decimal_places=3, default=5.000, help_text="Low stock alert threshold")
    max_stock_level = models.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True, help_text="To avoid overstocking")

    # --- Pricing & Tax ---
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    last_purchase_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00, help_text="Track price fluctuations")
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    tax_profile = models.ForeignKey(TaxProfile, on_delete=models.PROTECT)

    # --- Warehouse/Location ---
    location = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Shelf A1, Cold Storage")

    # --- Future Proofing (Status & Dates) ---
    is_tax_inclusive = models.BooleanField(default=False, help_text="Is the selling price inclusive of tax?")
    is_active = models.BooleanField(default=True)
    track_expiry = models.BooleanField(default=False, help_text="Check this for perishable items like milk/meat")
    
    image = models.ImageField(upload_to='inventory_products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.sku})"

    @property
    def is_low_stock(self):
        return self.current_stock <= self.min_stock_level
    

class Wastage(models.Model):
    WASTAGE_REASONS = [
        ('EXPIRED', 'Expired'),
        ('DAMAGED', 'Damaged/Broken'),
        ('SPOILED', 'Spoiled/Rotten'),
        ('OTHER', 'Other'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wastages')
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    reason = models.CharField(max_length=20, choices=WASTAGE_REASONS, default='SPOILED')
    note = models.TextField(blank=True, null=True)
    wasted_at = models.DateTimeField(auto_now_add=True)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.product.name} - {self.quantity} wasted"
    


