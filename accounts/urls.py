from django.urls import path
from . import views


urlpatterns = [
    path("login/", views.AppLoginView.as_view(), name="login"),
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/new/", views.employee_create, name="employee_create"),
    path("employees/<int:user_id>/reset-password/", views.employee_reset_password, name="employee_reset_password"),
]
