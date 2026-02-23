from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, F, ExpressionWrapper, DecimalField
from django.utils import timezone
from inventory.models import Product, Wastage
from transaction.models import Purchase, Sale, SaleItem
from decimal import Decimal

class DashboardSummaryView(APIView):
    def get(self, request):
        today = timezone.now().date()
        
        # 1. Today's Financials
        sales = Sale.objects.filter(sale_date__date=today).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
        purchases = Purchase.objects.filter(purchase_date__date=today).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
        
        # Profit Calculation: (Selling Price - Purchase Price) * Qty
        profit = SaleItem.objects.filter(sale__sale_date__date=today).aggregate(
            total_profit=Sum(ExpressionWrapper((F('unit_price') - F('product__purchase_price')) * F('quantity'), output_field=DecimalField()))
        )['total_profit'] or Decimal('0.00')

        # 2. Inventory & Alerts
        inventory_valuation = Product.objects.aggregate(total=Sum(F('current_stock') * F('purchase_price')))['total'] or Decimal('0.00')
        low_stock_qs = Product.objects.filter(current_stock__lte=F('min_stock_level'))
        
        # 3. Product Wise Stock (Tabular Data)
        # 1000+ products ke liye hum top 10 bhej rahe hain, baki search se aayega
        product_stock_list = list(Product.objects.all().values('name', 'sku', 'current_stock', 'selling_price').order_by('current_stock')[:10])

        # 4. Wastage
        wastage = Wastage.objects.filter(wasted_at__date=today).aggregate(total=Sum(F('quantity') * F('product__purchase_price')))['total'] or Decimal('0.00')

        return Response({
            "stats": {
                "sales": float(sales),
                "purchases": float(purchases),
                "profit": float(profit),
                "net_flow": float(sales - purchases),
                "wastage": float(wastage)
            },
            "inventory": {
                "valuation": float(inventory_valuation),
                "low_stock_count": low_stock_qs.count(),
                "product_list": product_stock_list
            }
        })