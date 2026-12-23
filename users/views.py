# файл отвечающий за 7 действий: регистрация, вход, выход,
# просмотр списка участников, просмотр чужого профиля,
# редактирование своего профиля и смена пароля

from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EditProfileForm, LoginForm, RegisterForm
from .models import User

'''форма регистрации'''


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data["password"])
        user.save()
        return redirect("users:login")
    return render(request, "users/register.html", {"form": form})


'''вход'''


def user_login(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        email = form.cleaned_data.get("email")
        password = form.cleaned_data.get("password")
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return redirect("/projects/list/")
        else:
            form.add_error(None, "Неверный имейл или пароль")

    return render(request, "users/login.html", {"form": form})


'''выход'''


def user_logout(request):
    logout(request)
    return redirect("/projects/list/")


'''список участников'''


def user_list(request):
    users = User.objects.order_by("-id")
    paginator = Paginator(users, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {"participants": page_obj, "page_obj": page_obj}
    return render(request, "users/participants.html", context)


'''смотреть профиль '''


def user_detail(request, user_id):
    profile_user = get_object_or_404(User, pk=user_id)
    return render(request, "users/user-details.html", {"user": profile_user})


"редактирование своего профиля"


@login_required
def edit_profile(request):
    form = EditProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect("users:detail", user_id=request.user.id)
    return render(request, "users/edit_profile.html", {"from": form, "form": form})


"смена пароля"


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect("users:detail", user_id=request.user.id)
    return render(request, "users/change_password.html", {"from": form, "form": form})
