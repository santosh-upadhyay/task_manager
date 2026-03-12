from django.urls import path
from . import views


urlpatterns = [
    path("", views.employee_task_list, name="employee_task_list"),
    path("admin/", views.admin_task_list, name="admin_task_list"),
    path("admin/new/", views.admin_task_create, name="admin_task_create"),
    path("admin/<int:task_id>/edit/", views.admin_task_edit, name="admin_task_edit"),
    path("admin/<int:task_id>/delete/", views.admin_task_delete, name="admin_task_delete"),
    path("<int:task_id>/start/", views.task_start, name="task_start"),
    path("<int:task_id>/stop/", views.task_stop, name="task_stop"),
    path("<int:task_id>/done/", views.task_mark_done, name="task_mark_done"),
]

