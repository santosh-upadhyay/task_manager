import secrets
import string

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie

from .decorators import admin_required
from .forms import EmployeeCreateForm


User = get_user_model()


@method_decorator(ensure_csrf_cookie, name="dispatch")
class AppLoginView(LoginView):
    template_name = "registration/login.html"


def _generate_password(length=12):
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


@login_required
def home(request):
    if request.user.is_superuser or getattr(request.user, "role", None) == "ADMIN":
        return redirect("admin_dashboard")
    return redirect("employee_task_list")


@admin_required
def employee_list(request):
    employees = User.objects.filter(role="EMPLOYEE").order_by("first_name", "last_name", "email")
    return render(request, "accounts/employee_list.html", {"employees": employees})


@admin_required
def employee_create(request):
    if request.method == "POST":
        form = EmployeeCreateForm(request.POST)
        if form.is_valid():
            password = _generate_password()
            employee = form.save(commit=False)
            employee.role = "EMPLOYEE"
            employee.set_password(password)
            employee.save()

            login_url = request.build_absolute_uri(reverse("login"))
            subject = "Your Task Manager Login"
            body = f"Login URL: {login_url}\nUsername/Email: {employee.email}\nPassword: {password}\n"
            try:
                send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [employee.email])
                messages.success(request, f"Employee created. Credentials sent to {employee.email}.")
            except Exception:
                messages.warning(request, f"Employee created, but email failed. Temporary password: {password}")
            return redirect("employee_list")
    else:
        form = EmployeeCreateForm()
    return render(request, "accounts/employee_create.html", {"form": form})


@admin_required
def employee_reset_password(request, user_id: int):
    employee = get_object_or_404(User, pk=user_id, role="EMPLOYEE")
    password = _generate_password()
    employee.set_password(password)
    employee.save(update_fields=["password"])

    login_url = request.build_absolute_uri(reverse("login"))
    subject = "Your Task Manager Password Reset"
    body = f"Login URL: {login_url}\nUsername/Email: {employee.email}\nNew password: {password}\n"
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [employee.email])
        messages.success(request, f"Password reset. Credentials sent to {employee.email}.")
    except Exception:
        messages.warning(request, f"Password reset, but email failed. Temporary password: {password}")
    return redirect("employee_list")


# Create your views here.
