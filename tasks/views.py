from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required, employee_required
from .forms import TaskForm
from .models import Task, TaskSession


@admin_required
def admin_task_list(request):
    tasks = Task.objects.select_related("assigned_to").order_by("-created_at")
    return render(request, "tasks/admin_task_list.html", {"tasks": tasks})


@admin_required
def admin_task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            messages.success(request, "Task created.")
            return redirect("admin_task_list")
    else:
        form = TaskForm()
    return render(request, "tasks/admin_task_form.html", {"form": form, "mode": "create"})


@admin_required
def admin_task_edit(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated.")
            return redirect("admin_task_list")
    else:
        form = TaskForm(instance=task)
    return render(request, "tasks/admin_task_form.html", {"form": form, "mode": "edit", "task": task})


@admin_required
def admin_task_delete(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("admin_task_list")
    return render(request, "tasks/admin_task_delete.html", {"task": task})


@employee_required
@ensure_csrf_cookie
def employee_task_list(request):
    tasks = Task.objects.filter(assigned_to=request.user).order_by("-updated_at")
    active_session = TaskSession.objects.filter(employee=request.user, ended_at__isnull=True).select_related("task").first()
    return render(request, "tasks/employee_task_list.html", {"tasks": tasks, "active_session": active_session})


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


@employee_required
@require_POST
def task_start(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id, assigned_to=request.user)
    if TaskSession.objects.filter(employee=request.user, ended_at__isnull=True).exists():
        msg = "Stop your current task before starting another."
        if _is_ajax(request):
            return JsonResponse({"ok": False, "error": msg}, status=400)
        messages.error(request, msg)
        return redirect("employee_task_list")

    TaskSession.objects.create(task=task, employee=request.user)
    Task.objects.filter(pk=task.pk).update(status=Task.Status.IN_PROGRESS)
    if _is_ajax(request):
        return JsonResponse({"ok": True})
    messages.success(request, "Task started.")
    return redirect("employee_task_list")


@employee_required
@require_POST
def task_stop(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id, assigned_to=request.user)
    session = TaskSession.objects.filter(task=task, employee=request.user, ended_at__isnull=True).first()
    if not session:
        msg = "No running session for this task."
        if _is_ajax(request):
            return JsonResponse({"ok": False, "error": msg}, status=400)
        messages.error(request, msg)
        return redirect("employee_task_list")

    session.stop()
    if _is_ajax(request):
        return JsonResponse({"ok": True, "duration_seconds": session.duration_seconds})
    messages.success(request, "Task stopped.")
    return redirect("employee_task_list")


@employee_required
@require_POST
def task_mark_done(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id, assigned_to=request.user)
    if TaskSession.objects.filter(task=task, employee=request.user, ended_at__isnull=True).exists():
        messages.error(request, "Stop the task before marking it done.")
        return redirect("employee_task_list")

    Task.objects.filter(pk=task.pk).update(status=Task.Status.DONE, completed_at=timezone.now())
    messages.success(request, "Task marked done.")
    return redirect("employee_task_list")


# Create your views here.
