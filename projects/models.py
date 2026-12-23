from django.db import models
from django.conf import settings


class Skill(models.Model):
    # создает шаблон, лает все че надо
    name = models.CharField(max_length=124, unique=True)

    class Meta:
        verbose_name = "Навыки"

    def __str__(self):
        return self.name


class Project(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects")  # владелец проекта
    created_at = models.DateTimeField(auto_now_add=True)  # дата создания автоматически ставится
    github_url = models.URLField(blank=True, null=True)
    status = models.CharField(
        max_length=10, choices=[
            ("open", "Открыт"), ("closed", "Закрыт")], default="open")  # открыт закрыт статус
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="participated_projects")  # участники команды
    skills = models.ManyToManyField(Skill, blank=True, related_name="projects")  # требуемые навыки

    class Meta:
        verbose_name = "Проекты"

    def __str__(self):
        return self.name
