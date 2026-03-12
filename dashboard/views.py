from datetime import timedelta

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import render
from django.utils import timezone

from accounts.decorators import admin_required
from tasks.models import Task, TaskSession


def _format_hms(total_seconds: int) -> str:
    total_seconds = int(total_seconds or 0)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


@admin_required
def admin_dashboard(request):
    status_counts = {row["status"]: row["c"] for row in Task.objects.values("status").annotate(c=Count("id"))}

    since = timezone.now().date() - timedelta(days=6)
    completed_by_day_qs = (
        Task.objects.filter(status=Task.Status.DONE, completed_at__date__gte=since)
        .annotate(day=TruncDate("completed_at"))
        .values("day")
        .annotate(c=Count("id"))
        .order_by("day")
    )
    completed_by_day = [{"day": x["day"].isoformat(), "count": x["c"]} for x in completed_by_day_qs]

    time_by_employee_qs = (
        TaskSession.objects.filter(ended_at__isnull=False)
        .values("employee__first_name", "employee__last_name", "employee__email")
        .annotate(seconds=Sum("duration_seconds"))
        .order_by("-seconds")[:10]
    )
    time_by_employee = [
        {
            "name": (f'{x["employee__first_name"]} {x["employee__last_name"]}'.strip() or x["employee__email"]),
            "seconds": int(x["seconds"] or 0),
            "hms": _format_hms(x["seconds"] or 0),
        }
        for x in time_by_employee_qs
    ]

    context = {
        "status_counts": status_counts,
        "completed_by_day": completed_by_day,
        "time_by_employee": time_by_employee,
    }
    return render(request, "dashboard/admin_dashboard.html", context)


@admin_required
def report_completed_tasks(request):
    tasks = Task.objects.filter(status=Task.Status.DONE).select_related("assigned_to").order_by("-completed_at")
    rows = []
    for task in tasks:
        seconds = task.total_seconds()
        rows.append({"task": task, "seconds": seconds, "hms": _format_hms(seconds)})
    return render(request, "dashboard/report_completed_tasks.html", {"rows": rows})


# Create your views here.
