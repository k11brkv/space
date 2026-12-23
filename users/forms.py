from django import forms
from .models import User
import re
from urllib.parse import urlparse


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)


class RegisterForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "surname", "email", "password")
        widgets = {
            "password": forms.PasswordInput(),
        }


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "surname", "avatar", "about", "phone", "github_url")

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        if not phone:
            return phone
        if not re.fullmatch(r"^(8|\+7)\d{10}$", phone):
            raise forms.ValidationError("Неверный номер")
        if phone.startswith("+7"):
            phone = "8" + phone[2:]

        rezult = User.objects.exclude(pk=self.instance.pk).filter(
            phone=phone).exists()  # смотрим чтобы но ера не повторялись
        if rezult:
            raise forms.ValidationError("Пользователь с таким номером уже существует")
        return phone

    def clean_github_url(self):
        github_url = self.cleaned_data.get("github_url")
        if not github_url:
            return github_url
        parsed = urlparse(github_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc.lower(
        ).removeprefix("www.") == "github.com":
            raise forms.ValidationError("Проверьте корректность ссылки")

        return github_url
