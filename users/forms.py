import re

from django import forms

from team_finder.mixins import GithubUrlValidationMixin
from users.models import User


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


class EditProfileForm(GithubUrlValidationMixin, forms.ModelForm):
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

        result = User.objects.exclude(pk=self.instance.pk).filter(
            phone=phone
        ).exists()
        if result:
            raise forms.ValidationError(
                "Пользователь с таким номером уже существует"
            )
        return phone
