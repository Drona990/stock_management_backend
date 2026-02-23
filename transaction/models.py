from django.db import models
from django.conf import settings
from inventory.models import Product
from decimal import Decimal

class Supplier(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15, unique=True)
    gst_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Purchase(models.Model):
    PAYMENT_MODES = [('CASH', 'Cash'), ('ONLINE', 'Online'), ('CREDIT', 'Credit')]
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchases')
    bill_number = models.CharField(max_length=100)
    purchase_date = models.DateTimeField()
    payment_mode = models.CharField(max_length=10, choices=PAYMENT_MODES, default='CASH')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def update_totals(self):
        """Pure bill ka total update karta hai"""
        items = self.items.all()
        self.subtotal = sum(Decimal(str(item.line_total - (item.tax_amount or 0))) for item in items)
        self.tax_amount = sum(Decimal(str(item.tax_amount or 0)) for item in items)
        self.total_amount = self.subtotal + self.tax_amount
        # update_fields se signals dobara trigger nahi honge
        self.save(update_fields=['subtotal', 'tax_amount', 'total_amount'])

class PurchaseItem(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=3) # E.g., 4 Boxes or 1.5 KG
    unit_price = models.DecimalField(max_digits=12, decimal_places=2) # Price per Base Unit (Piece/Gram)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    total_base_quantity = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True)

    def save(self, *args, **kwargs):
        # 1. Universal Conversion Logic (KG/Piece/Ltr)
        qty = Decimal(str(self.quantity))
        factor = Decimal(str(self.product.conversion_factor))
        # Total Pieces/Grams calculate ho rahe hain
        self.total_base_quantity = qty * factor 

        # 2. Universal Pricing Logic
        # Humesha total_base_quantity (120) ko price (₹5) se multiply karein
        price_per_base_unit = Decimal(str(self.unit_price))
        tax_per = Decimal(str(self.tax_percentage))

        # Formula: 120 pieces * ₹5 = ₹600
        base_amt = self.total_base_quantity * price_per_base_unit
        
        self.tax_amount = base_amt * (tax_per / Decimal('100'))
        self.line_total = base_amt + self.tax_amount
        
        # 3. Save Item (Stock signals handles the inventory)
        super().save(*args, **kwargs)
        
        # 4. Update Header
        if self.purchase:
            self.purchase.update_totals()

class Sale(models.Model):
    invoice_no = models.CharField(max_length=50, unique=True)
    sale_date = models.DateTimeField(auto_now_add=True)
    payment_mode = models.CharField(max_length=10, default='CASH')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def update_totals(self):
        self.total_amount = sum(Decimal(str(item.line_total or 0)) for item in self.items.all())
        self.save(update_fields=['total_amount'])

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=3) # Sale piece/kg mein hoti hai
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    def save(self, *args, **kwargs):
        qty = Decimal(str(self.quantity))
        price = Decimal(str(self.unit_price))
        tax_per = Decimal(str(self.tax_percentage))

        # Financials for Sale Item
        base_amt = qty * price
        tax_amt = base_amt * (tax_per / Decimal('100'))
        self.line_total = base_amt + tax_amt

        super().save(*args, **kwargs)
        
        if self.sale:
            self.sale.update_totals()