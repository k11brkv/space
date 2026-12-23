from urllib.parse import urlparse
from django import forms
from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
        labels = {
            "name": "Название проекта",
            "description": "Описание проекта",
            "github_url": "Ссылка на GitHub",
            "status": "Статус",
        }
        widgets = {
            "status": forms.Select(
                choices=[("open", "Открыт"), ("closed", "Закрыт")]
            ),
        }

    def clean_github_url(self):
        github_url = self.cleaned_data.get("github_url")
        if not github_url:
            return github_url
        parsed = urlparse(github_url)
        if (
            parsed.scheme not in ("http", "https")
            or parsed.netloc.lower() not in ("github.com", "www.github.com")
        ):
            raise forms.ValidationError("Введите корректную ссылку на GitHub.")
        return github_url
