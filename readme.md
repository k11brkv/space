# Настройка и запуск проекта TeamFinder (Вариант 3)

## 1. Виртуальное окружение

1. **Создайте виртуальное окружение (в папке проекта):**
   ```bash
   python3 -m venv venv
   ```

2. **Активируйте окружение:**
   - **Windows (PowerShell):**
     ```powershell
     venv\Scripts\Activate.ps1
     ```
   - **Windows (cmd):**
     ```cmd
     venv\Scripts\activate
     ```
   - **Windows (Git Bash):**
     ```bash
     source venv/Scripts/activate
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

3. **Установите зависимости из `requirements.txt`:**
   ```bash
   pip install -r requirements.txt
   ```

## 2. Создание `.env`

В репозитории есть пример `.env_example`, который нужно скопировать и заполнить:

```bash
cp .env_example .env
```

После этого откройте `.env` и укажите свои значения. Для данного проекта используется **Вариант 3** (`TASK_VERSION=3`).

| Переменная | Назначение |
| --- | --- |
| **DJANGO_SECRET_KEY** | Секретный ключ Django, используемый для подписи cookie и токенов. Можно сгенерировать при помощи `get_random_secret_key` из `django.core.management.utils` |
| **DJANGO_DEBUG** | Режим отладки. Установите `True` во время разработки. |
| **POSTGRES_DB** | Имя базы данных PostgreSQL, которую будет использовать Django. |
| **POSTGRES_USER** | Имя пользователя PostgreSQL. |
| **POSTGRES_PASSWORD** | Пароль пользователя PostgreSQL. |
| **POSTGRES_HOST** | Адрес сервера БД. В случае локальной разработки `localhost`. |
| **POSTGRES_PORT** | Порт подключения к БД (по умолчанию `5432`). |
| **TASK_VERSION** | Номер варианта задания (`3`). Шаблоны находятся в папке `templates/`. |

---

## 3. Запуск PostgreSQL

Для работы приложения **TeamFinder** используется база данных **PostgreSQL** в контейнере Docker.

Запустите контейнер с базой данных:

```bash
docker compose up -d
```

Чтобы остановить контейнер:

```bash
docker compose down
```

Если возникает ошибка `permission denied while trying to connect to the Docker daemon socket`, добавьте `sudo` перед командой.

После запуска база данных доступна по адресу `localhost:5432`. Данные сохраняются в Docker volume при перезапуске контейнера.

> Если на компьютере уже занят порт `5432`, измените порт слева в паре портов в `docker-compose.yml` (например, `"5433":"5432"`) и укажите этот же порт в `.env`.

## 4. Миграции и запуск Django

После заполнения `.env` и запуска PostgreSQL примените миграции:

```bash
python manage.py migrate
```

При необходимости создайте суперпользователя для доступа в админ-панель:

```bash
python manage.py createsuperuser
```

Запустите сервер разработки:

```bash
python manage.py runserver
```

После запуска проект доступен по адресам:
- Главная страница (список проектов): [http://localhost:8000/](http://localhost:8000/)
- Админ-панель Django: [http://localhost:8000/admin/](http://localhost:8000/admin/)
