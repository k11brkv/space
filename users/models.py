from io import BytesIO

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import (
    AVATAR_BG_COLOR,
    AVATAR_FONT_SIZE,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
    AVATAR_TEXT_COORDS,
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
    USER_SURNAME_MAX_LENGTH,
)
from users.managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Электронная почта", unique=True)
    name = models.CharField("Имя", max_length=USER_NAME_MAX_LENGTH)
    surname = models.CharField("Фамилия", max_length=USER_SURNAME_MAX_LENGTH)
    avatar = models.ImageField("Аватар", upload_to="avatars/", blank=True)
    phone = models.CharField(
        "Телефон",
        max_length=USER_PHONE_MAX_LENGTH,
        blank=True,
        default="",
    )
    github_url = models.URLField("Ссылка на GitHub", blank=True, null=True)
    about = models.TextField(
        "О себе",
        max_length=USER_ABOUT_MAX_LENGTH,
        blank=True,
    )
    is_active = models.BooleanField("Активен", default=True)
    is_staff = models.BooleanField("Персонал", default=False)

    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname", "phone"]

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"

    def save(self, *args, **kwargs):
        if not self.avatar and self.name:
            img = Image.new("RGB", AVATAR_SIZE, color=AVATAR_BG_COLOR)
            draw = ImageDraw.Draw(img)
            font_path = (
                settings.BASE_DIR
                / "static"
                / "fonts"
                / "Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
            )
            font = ImageFont.truetype(str(font_path), size=AVATAR_FONT_SIZE)
            draw.text(
                AVATAR_TEXT_COORDS,
                self.name[0].upper(),
                fill=AVATAR_TEXT_COLOR,
                font=font,
                anchor="mm",
            )
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            self.avatar.save(
                f"avatar_{self.email}.png",
                ContentFile(buffer.getvalue()),
                save=False,
            )
        super().save(*args, **kwargs)
