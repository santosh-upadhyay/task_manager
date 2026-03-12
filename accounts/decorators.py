from django.contrib.auth.decorators import user_passes_test


def admin_required(view_func):
    return user_passes_test(
        lambda u: u.is_authenticated and (u.is_superuser or getattr(u, "role", None) == "ADMIN")
    )(view_func)


def employee_required(view_func):
    return user_passes_test(lambda u: u.is_authenticated and (not u.is_superuser) and getattr(u, "role", None) == "EMPLOYEE")(
        view_func
    )
