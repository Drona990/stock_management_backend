from django.db import models
from inventory.models import Product

class StockLog(models.Model):
    TRANSACTION_TYPES = [
        ('PURCHASE', 'Purchase (Stock In)'),
        ('SALE', 'Sale (Stock Out)'),
        ('ADJUSTMENT', 'Manual Adjustment'),
        ('RETURN', 'Purchase Return'),
        ('WASTAGE', 'Kitchen Wastage'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_logs')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    
    # Kitna change aaya? (Positive for Purchase, Negative for Sale)
    quantity_changed = models.DecimalField(max_digits=12, decimal_places=3)
    
    # Change ke baad final stock kya tha?
    balance_after = models.DecimalField(max_digits=15, decimal_places=3)
    
    # Kis document se ye change aaya? (Optional link)
    reference_id = models.CharField(max_length=100, blank=True, null=True, help_text="Invoice No or Purchase ID")
    note = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} | {self.transaction_type} | {self.quantity_changed}"