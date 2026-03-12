from django.contrib import admin

from .models import Task, TaskSession


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "assigned_to", "created_by", "created_at", "completed_at")
    list_filter = ("status",)
    search_fields = ("title", "description", "assigned_to__email")


@admin.register(TaskSession)
class TaskSessionAdmin(admin.ModelAdmin):
    list_display = ("task", "employee", "started_at", "ended_at", "duration_seconds")
    list_filter = ("ended_at",)

# Register your models here.
