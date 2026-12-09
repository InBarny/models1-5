from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .account import access, account_context
from .cart import place_order, priced_products, price_kopecks
from .models import Order, OrderItem, StockItem, User
from .views import prepare_product


@access()
def product(request, pk):
    item = get_object_or_404(priced_products().select_related("manufacturer", "subcategory__category"), pk=pk)
    prepare_product(item)
    variants = item.stock_items.select_related("variant").order_by("id")
    if request.method == "POST":
        try:
            stock = variants.filter(pk=int(request.POST.get("stock", ""))).first()
            count = int(request.POST.get("quantity", ""))
            basket = request.session.get("basket", {})
            if not stock or count < 1 or basket.get(str(stock.pk), 0) + count > stock.available:
                raise ValueError
        except (ValueError, OverflowError):
            messages.error(request, "Выберите доступное исполнение и целое количество в пределах остатка с учётом корзины.")
        else:
            basket[str(stock.pk)] = basket.get(str(stock.pk), 0) + count
            request.session["basket"] = basket
            return redirect("basket")
    return render(request, "product.html", {"product": item, "variants": variants})


@access()
def basket_view(request):
    basket = request.session.get("basket", {})
    staff = account_context(request)["staff"]
    buyers = User.objects.filter(role__name="Авторизованный пользователь").order_by("last_name")
    if request.method == "POST":
        action = request.POST.get("action")
        key = request.POST.get("stock")
        try:
            if action == "cancel":
                request.session.pop("basket", None)
                return redirect("main")
            if action == "confirm":
                buyer = request.session["shop_user"]
                if staff and request.POST.get("buyer"):
                    try:
                        customer = buyers.get(pk=request.POST["buyer"])
                    except (User.DoesNotExist, ValueError, OverflowError):
                        raise ValueError("Выберите клиента из списка.") from None
                    buyer = customer.pk
                order_id = place_order(buyer, basket)
                request.session.pop("basket", None)
                number = Order.objects.get(pk=order_id).order_number
                messages.success(request, f"Заказ № {number} оформлен.")
                return redirect("order", pk=order_id) if staff else redirect("main")
            if key not in basket:
                raise ValueError("Позиция уже удалена. Обновите корзину.")
            if action == "remove":
                del basket[key]
            elif action == "change":
                raw = request.POST.get("quantity", "")
                stock = get_object_or_404(StockItem, pk=key)
                if not raw.isascii() or not raw.isdigit() or not 0 < int(raw) <= stock.available:
                    raise ValueError("Введите целое количество от 1 до доступного остатка.")
                basket[key] = int(raw)
            request.session["basket"] = basket
            return redirect("basket")
        except (ValueError, OverflowError) as error:
            messages.error(request, str(error) or "Проверьте введённые данные.")
    rows = []
    total = Decimal(0)
    products = priced_products().in_bulk(StockItem.objects.filter(pk__in=basket).values_list("product_id", flat=True))
    for stock in StockItem.objects.select_related("variant").filter(pk__in=basket).order_by("id"):
        item = products[stock.product_id]
        quantity = basket[str(stock.pk)]
        price = Decimal(price_kopecks(item)) / 100
        rows.append((stock, item, quantity, price, price * quantity))
        total += price * quantity
    return render(request, "basket.html", {"rows": rows, "total": total, "buyers": buyers if staff else []})


@access("staff")
def orders(request):
    rows = Order.objects.select_related("user").order_by("-order_date", "-order_number")
    return render(request, "orders.html", {"orders": rows})


@access("staff")
def order(request, pk):
    item = get_object_or_404(Order.objects.select_related("user"), pk=pk)
    lines = item.orderitem_set.select_related("stock_item__product__manufacturer", "stock_item__variant").order_by("id")
    total = sum(Decimal(str(line.price_per_unit)) * line.quantity for line in lines)
    return render(request, "order.html", {"order": item, "lines": lines, "total": total})


def return_line(line):
    StockItem.objects.filter(pk=line.stock_item_id).update(available=F("available") + line.quantity)
    line.delete()


@require_POST
@access("staff")
@transaction.atomic
def remove_order(request, pk):
    item = get_object_or_404(Order, pk=pk)
    for line in item.orderitem_set.all():
        return_line(line)
    item.delete()
    messages.success(request, "Заказ удалён. Товары возвращены на склад.")
    return redirect("orders")


@require_POST
@access("admin_role")
@transaction.atomic
def remove_line(request, pk, line):
    return_line(get_object_or_404(OrderItem, pk=line, order_id=pk))
    messages.success(request, "Позиция удалена. Остаток и сумма обновлены.")
    return redirect("order", pk=pk)


@require_POST
@access("admin_role")
def order_date(request, pk):
    item = get_object_or_404(Order, pk=pk)
    try:
        value = date.fromisoformat(request.POST.get("date", ""))
    except ValueError:
        messages.error(request, "Введите существующую дату в формате ГГГГ-ММ-ДД.")
    else:
        item.order_date = value.isoformat()
        item.save(update_fields=["order_date"])
        messages.success(request, "Дата заказа сохранена.")
    return redirect("order", pk=pk)

