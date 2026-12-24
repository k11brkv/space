from django import forms

from projects.models import Project
from team_finder.mixins import GithubUrlValidationMixin


class ProjectForm(GithubUrlValidationMixin, forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
