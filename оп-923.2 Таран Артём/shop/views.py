from decimal import Decimal

from django.conf import settings
from django.db.models import Sum
from django.shortcuts import render

from .models import Product


def main_view(request):
    products = (
        Product.objects.all()
        .select_related("subcategory__category", "manufacturer")
        .annotate(available=Sum("stock_items__available"))
        .order_by("article")
    )
    for product in products:
        product.base_price = Decimal(product.price)
        product.price = Decimal(product.price)
        product.picture = "picture.png"
        if product.image and (settings.BASE_DIR / "static" / "Images" / product.image).is_file():
            product.picture = f"Images/{product.image}"
    return render(request, "main.html", {"products": products})