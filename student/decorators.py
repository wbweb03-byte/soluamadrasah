
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Student, Teacher


def get_user_role(user):

    if not user.is_authenticated or not user.is_active:
        return None

    if user.is_superuser:
        return "admin"

    if user.groups.filter(name="Admin").exists():
        return "admin"

    if user.groups.filter(name="Teacher").exists():

        if Teacher.objects.filter(
            user=user,
            is_active=True
        ).exists():
            return "teacher"

    if user.groups.filter(name="Student").exists():

        if Student.objects.filter(
            user=user,
            status="registered"
        ).exists():
            return "student"

    return None


def role_required(*allowed_roles):

    def decorator(view_func):

        @login_required(login_url="login_view")
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            role = get_user_role(request.user)

            if role not in allowed_roles:
                raise PermissionDenied(
                    "You do not have permission "
                    "to access this page."
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


admin_required = role_required("admin")

teacher_required = role_required("teacher")

student_required = role_required("student")
