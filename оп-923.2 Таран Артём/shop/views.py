from decimal import Decimal
from django.conf import settings
from django.db.models import Sum, Q
from django.shortcuts import render
from .cart import priced_products, price_kopecks
from .models import Category


def prepare_product(product):
    product.base_price = Decimal(product.price)
    product.price = Decimal(price_kopecks(product)) / 100
    product.picture = "picture.png"
    if product.image and (settings.BASE_DIR / "static" / "Images" / product.image).is_file():
        product.picture = f"Images/{product.image}"


def main_view(request):
    products = (
        priced_products()
        .select_related("subcategory__category", "manufacturer")
        .annotate(available=Sum("stock_items__available"))
    )

    search = request.GET.get("search", "")
    category = request.GET.get("category", "")
    sort = request.GET.get("sort", "")

    if search:
        products = products.filter(Q(name__icontains=search) | Q(description__icontains=search))
    if category:
        products = products.filter(subcategory__category_id=category)

    if sort == "asc":
        products = products.order_by("price")
    elif sort == "desc":
        products = products.order_by("-price")
    else:
        products = products.order_by("article")

    for product in products:
        prepare_product(product)

    if request.headers.get("HX-Request"):
        return render(request, "catalog.html", {"products": products})

    return render(request, "main.html", {
        "products": products,
        "categories": Category.objects.order_by("name"),
    })