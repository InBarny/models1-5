from django.urls import path
from shop.views import main_view
from shop import account, orders

urlpatterns = [
    path("", main_view, name="main"),
    path("login/", account.login, name="login"),
    path("logout/", account.logout, name="logout"),
    path("product/<int:pk>/", orders.product, name="product"),
    path("basket/", orders.basket_view, name="basket"),
    path("orders/", orders.orders, name="orders"),
    path("orders/<int:pk>/", orders.order, name="order"),
    path("orders/<int:pk>/delete/", orders.remove_order, name="remove_order"),
    path("orders/<int:pk>/date/", orders.order_date, name="order_date"),
    path("orders/<int:pk>/lines/<int:line>/delete/", orders.remove_line, name="remove_line"),
]