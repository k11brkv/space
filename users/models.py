# чертеж базы данных, тут описываем таблицы на питоне, чтобы не писать SQL запросы

from io import BytesIO

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image, ImageDraw, ImageFont

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=124)
    surname = models.CharField(max_length=124)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    phone = models.CharField(max_length=12, blank=True, default="")
    github_url = models.URLField(blank=True, null=True)
    about = models.TextField(max_length=256, blank=True)  # описание профиля
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # доступ в админку

    objects = UserManager()  # подключаем managers

    class Meta:
        verbose_name = "Пользователи"

    USERNAME_FIELD = "email"  # главный не юзер, а email
    REQUIRED_FIELDS = ["name", "surname", "phone"]

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"

    def save(self, *args, **kwargs):
        if not self.avatar and self.name:  # если нет аватарки
            img = Image.new("RGB", (200, 200), color="#BF4C85")
            draw = ImageDraw.Draw(img)
            font_path = (
                settings.BASE_DIR
                / "static"
                / "fonts"
                / "Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
            )
            font = ImageFont.truetype(str(font_path), size=90)
            draw.text((100, 100), self.name[0].upper(), fill="white", font=font, anchor="mm")
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            self.avatar.save(f"avatar_{self.email}.png", ContentFile(buffer.getvalue()), save=False)
        super().save(*args, **kwargs)  # чтобы в базу сохранилось
