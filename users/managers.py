# фабрика пользователей типо

from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    # обычный пользователь
    def create_user(self, email, name, surname, phone, password=None, **extra_fields):
        if not email:
            raise ValueError("Укажите email")
        email = self.normalize_email(email)
        # по дефолту три флага (что есть ниже) стоят False у обычных пользователей
        user = self.model(email=email, name=name, surname=surname, phone=phone, **extra_fields)
        user.set_password(password)  # шифруем пароль
        user.save(using=self._db)  # сохраняем юзера этого и отправляем в SQL
        return user

    # супер пользователь
    def create_superuser(self, email, name, surname, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if extra_fields.get("is_staff") is not True or extra_fields.get("is_superuser") is not True:
            raise ValueError()

        return self.create_user(email, name, surname, phone, password, **extra_fields)
