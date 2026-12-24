from urllib.parse import urlparse

from django import forms


class GithubUrlValidationMixin:
    """Миксин для валидации ссылки на GitHub."""

    def clean_github_url(self):
        github_url = self.cleaned_data.get("github_url")
        if not github_url:
            return github_url
        parsed = urlparse(github_url)
        if (
            parsed.scheme not in ("http", "https")
            or parsed.netloc.lower().removeprefix("www.") != "github.com"
        ):
            raise forms.ValidationError("Введите корректную ссылку на GitHub.")
        return github_url
