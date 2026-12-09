from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import User


def account_context(request):
    if hasattr(request, "shop_context"):
        return request.shop_context
    key = request.session.get("shop_user")
    user = User.objects.select_related("role").filter(pk=key).first() if key else None
    role = user.role.name if user and user.role else ""
    request.shop_context = {"account": user, "staff": role in ("Администратор", "Менеджер"), "admin_role": role == "Администратор"}
    return request.shop_context


def access(level="account"):
    def decorate(view):
        @wraps(view)
        def checked(request, *args, **kwargs):
            context = account_context(request)
            if not context["account"]:
                messages.error(request, "Для этого действия войдите по логину.")
                return redirect("login")
            if not context[level]:
                return render(request, "forbidden.html", status=403)
            return view(request, *args, **kwargs)
        return checked
    return decorate


def login(request):
    if request.method == "POST":
        user = User.objects.filter(login=request.POST.get("login", "").strip()).first()
        if user:
            request.session.flush()
            request.session["shop_user"] = user.pk
            return redirect("main")
        messages.error(request, "Такой логин не найден. Проверьте написание и попробуйте ещё раз.")
    return render(request, "login.html")


@require_POST
def logout(request):
    request.session.flush()
    return redirect("main")

