import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from inventory.models import Wastage
from transaction.models import PurchaseItem, SaleItem
from .models import StockLog

# Logger setup
logger = logging.getLogger(__name__)

@receiver(post_save, sender=PurchaseItem)
def update_stock_on_purchase(sender, instance, created, **kwargs):
    if created:
        with transaction.atomic():
            product = instance.product
            # Check if total_base_quantity is calculated correctly
            qty = instance.total_base_quantity 
            
            old_stock = product.current_stock
            product.current_stock += qty
            product.save()
            
            # 🔥 LOG: Purchase Entry
            print(f"📦 [SIGNAL - PURCHASE] Item: {product.name} | SKU: {product.sku}")
            print(f"   -> Old Stock: {old_stock} | Added: {qty} | New Stock: {product.current_stock}")

            StockLog.objects.create(
                product=product,
                transaction_type='PURCHASE',
                quantity_changed=qty,
                balance_after=product.current_stock,
                reference_id=f"PUR-{instance.purchase.bill_number}",
                note=f"Stock increased via Purchase Bill {instance.purchase.bill_number}"
            )

@receiver(post_save, sender=SaleItem)
def update_stock_on_sale(sender, instance, created, **kwargs):
    if created:
        with transaction.atomic():
            product = instance.product
            qty = instance.quantity 
            
            old_stock = product.current_stock
            product.current_stock -= qty
            product.save()
            
            # 🔥 LOG: Sale Entry
            print(f"🛒 [SIGNAL - SALE] Item: {product.name} | Invoice: {instance.sale.invoice_no}")
            print(f"   -> Old Stock: {old_stock} | Deducted: {qty} | New Stock: {product.current_stock}")

            StockLog.objects.create(
                product=product,
                transaction_type='SALE',
                quantity_changed=-qty,
                balance_after=product.current_stock,
                reference_id=f"INV-{instance.sale.invoice_no}",
                note=f"Stock deducted via Sale Invoice {instance.sale.invoice_no}"
            )

@receiver(post_save, sender=Wastage)
def update_stock_on_wastage(sender, instance, created, **kwargs):
    if created:
        with transaction.atomic():
            product = instance.product
            qty = instance.quantity
            
            old_stock = product.current_stock
            product.current_stock -= qty
            product.save()
            
            # 🔥 LOG: Wastage Entry
            print(f"⚠️ [SIGNAL - WASTAGE] Item: {product.name} | Reason: {instance.reason}")
            print(f"   -> Old Stock: {old_stock} | Wasted: {qty} | New Stock: {product.current_stock}")

            StockLog.objects.create(
                product=product,
                transaction_type='WASTAGE',
                quantity_changed=-qty,
                balance_after=product.current_stock,
                reference_id=f"WST-{instance.id}",
                note=f"Wastage: {instance.reason}. {instance.note or ''}"
            )