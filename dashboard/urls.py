from django.urls import path
from . import views


urlpatterns = [
    path("", views.admin_dashboard, name="admin_dashboard"),
    path("report/", views.report_completed_tasks, name="report_completed_tasks"),
]

