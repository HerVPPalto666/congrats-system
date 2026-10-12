# Система персонализированных поздравлений

Веб-приложение для учёта адресатов, значимых дат, социального графа и генерации уникальных поздравлений с отправкой по e-mail.

## Стек

- **Backend:** Django 5, Django REST Framework
- **БД:** SQLite локально; PostgreSQL (Docker / Neon в проде)
- **LLM:** OpenRouter (OpenAI-compatible API)
- **Почта:** Gmail SMTP (или console)
- **Деплой:** Render (Web Service) + Neon (Postgres), бесплатный тариф

## Быстрый старт (localhost)

Этот каталог — корень git-репозитория приложения.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
cd app
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Демо: `demo` / `demo1234` (`demo@example.com`).  
Админка: http://127.0.0.1:8000/admin/

**Не коммитьте `.env`.**

## PostgreSQL локально (опционально)

```bash
docker compose up -d db
```

В `.env`: `DB_ENGINE=postgres` и `POSTGRES_*`. Либо задайте `DATABASE_URL`.

## Переменные окружения

| Переменная | Назначение |
|------------|------------|
| `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS` | Режим Django |
| `CSRF_TRUSTED_ORIGINS` | HTTPS-origin для CSRF (прод) |
| `DATABASE_URL` | Neon / Postgres URL (приоритет над `POSTGRES_*`) |
| `DB_ENGINE`, `POSTGRES_*`, `DB_SSL_REQUIRE` | Локальный Postgres |
| `OPENAI_*` | OpenRouter / LLM |
| `EMAIL_*`, `DEFAULT_FROM_EMAIL` | SMTP |
| `SECURE_SSL_REDIRECT` | Редирект на HTTPS при `DEBUG=0` |

## Поздравления и отправка

1. `/greetings/` → сгенерировать текст.
2. Предпросмотр: **В очередь** или **Отправить сейчас**.
3. Отложенные на сегодня:

```bash
cd app
python manage.py send_due_greetings
```

На проде без cron можно нажать «Обработать due» в `/mailer/`.

## Тесты

```bash
cd app
coverage run manage.py test
coverage report
```

## Деплой: Render + Neon (бесплатно)

Схема: браузер → Render (Django/gunicorn) → Neon (Postgres); с Render уходят запросы в OpenRouter и Gmail SMTP.

Free-тариф Render **засыпает** без трафика (cold start ~30–60 с).

### 1. GitHub

1. Создайте репозиторий.
2. Закоммитьте проект **без** `.env`.
3. `git push` сами (агент в remote не пушит).

### 2. Neon

1. Аккаунт на [neon.tech](https://neon.tech).
2. Create project → скопируйте **Connection string** (`postgresql://...?sslmode=require`).

### 3. Render

1. Аккаунт на [render.com](https://render.com), подключите GitHub-репо.
2. **New → Web Service** → этот репозиторий.
3. Runtime: **Docker** (используется корневой `Dockerfile`), либо Blueprint из `render.yaml`.
4. После первого деплоя Render выдаст URL вида `https://ИМЯ.onrender.com`.

#### Environment (Dashboard → Environment)

| Key | Пример значения |
|-----|-----------------|
| `DEBUG` | `0` |
| `SECRET_KEY` | длинная случайная строка |
| `ALLOWED_HOSTS` | `ИМЯ.onrender.com,.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://ИМЯ.onrender.com` |
| `DATABASE_URL` | строка из Neon |
| `DB_ENGINE` | `postgres` |
| `DB_SSL_REQUIRE` | `1` |
| `SECURE_SSL_REDIRECT` | `1` |
| `OPENAI_API_KEY` | ключ OpenRouter |
| `OPENAI_BASE_URL` | `https://openrouter.ai/api/v1` |
| `OPENAI_MODEL` | `deepseek/deepseek-chat-v3.1` |
| `EMAIL_BACKEND_MODE` | `smtp` |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_USE_TLS` | `1` |
| `EMAIL_HOST_USER` | ваш Gmail |
| `EMAIL_HOST_PASSWORD` | app password |
| `DEFAULT_FROM_EMAIL` | тот же Gmail |

Контейнер при старте выполняет `app/start.sh`: `migrate` → `collectstatic` → `gunicorn`.

### 4. После первого успешного деплоя

В **Render Shell** (из каталога приложения в контейнере `/app/app`):

```bash
python manage.py seed_demo
python manage.py createsuperuser
```

Проверьте: главная, логин `demo`, `/admin/`, генерация поздравления, постановка в очередь.

### Файлы деплоя в репозитории

| Файл | Назначение |
|------|------------|
| `Dockerfile` | образ Python 3.12 + зависимости |
| `app/start.sh` | migrate, static, gunicorn на `$PORT` |
| `render.yaml` | Blueprint Render (опционально) |

## Структура приложения

| Приложение | Назначение |
|------------|------------|
| `accounts` | Регистрация и вход |
| `contacts` | Адресаты, события, журнал |
| `social_graph` | Связи |
| `greetings` | Генерация текстов |
| `mailer` | Очередь и SMTP |
