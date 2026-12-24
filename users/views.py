from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render

from team_finder.service import paginate_queryset
from users.forms import EditProfileForm, LoginForm, RegisterForm
from users.models import User


def register(request):
    """Регистрирует нового пользователя."""
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data["password"])
        user.save()
        return redirect("users:login")
    return render(request, "users/register.html", {"form": form})


def user_login(request):
    """Выполняет вход пользователя по email и паролю."""
    form = LoginForm(request.POST or None)
    if form.is_valid():
        email = form.cleaned_data.get("email")
        password = form.cleaned_data.get("password")
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return redirect("projects:list")
        form.add_error(None, "Неверный имейл или пароль")

    return render(request, "users/login.html", {"form": form})


def user_logout(request):
    """Выполняет выход текущего пользователя."""
    logout(request)
    return redirect("projects:list")


def user_list(request):
    """Отображает список всех пользователей с пагинацией."""
    users = User.objects.order_by("-id")
    page_obj = paginate_queryset(request, users)
    context = {"participants": page_obj, "page_obj": page_obj}
    return render(request, "users/participants.html", context)


def user_detail(request, user_id):
    """Отображает публичный профиль пользователя."""
    profile_user = get_object_or_404(User, pk=user_id)
    return render(request, "users/user-details.html", {"user": profile_user})


@login_required
def edit_profile(request):
    """Редактирует профиль текущего пользователя."""
    form = EditProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )
    if form.is_valid():
        form.save()
        return redirect("users:detail", user_id=request.user.id)
    return render(
        request,
        "users/edit_profile.html",
        {"from": form, "form": form},
    )


@login_required
def change_password(request):
    """Изменяет пароль текущего пользователя."""
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect("users:detail", user_id=request.user.id)
    return render(
        request,
        "users/change_password.html",
        {"from": form, "form": form},
    )
