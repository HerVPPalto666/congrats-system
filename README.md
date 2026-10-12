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

## Деплой: Amvera + Neon (рекомендуется для РФ)

Схема: браузер → Amvera (Docker/Django) → Neon (Postgres) + OpenRouter + Gmail SMTP.

### 1. GitHub

Репозиторий уже с кодом (без `.env`). После добавления `amvera.yaml`:

```bash
git add amvera.yaml
git commit -m "Add Amvera config (port 8000)"
git push
```

### 2. Neon

Connection string → переменная `DATABASE_URL` (см. ниже).

### 3. Amvera

1. [amvera.ru](https://amvera.ru) → создать **приложение**, окружение **Docker**.
2. Подключить GitHub-репозиторий `product` (корень с `Dockerfile`).
3. В проекте есть `amvera.yaml` с `containerPort: 8000` (gunicorn слушает 8000).
4. Вкладка **Переменные** (секреты для паролей):

| Key | Пример |
|-----|--------|
| `DEBUG` | `0` |
| `SECRET_KEY` | длинная случайная строка |
| `PORT` | `8000` |
| `ALLOWED_HOSTS` | `.amvera.io` или точный хост из Amvera |
| `CSRF_TRUSTED_ORIGINS` | `https://ваш-проект.amvera.io` |
| `DATABASE_URL` | строка Neon |
| `DB_ENGINE` | `postgres` |
| `DB_SSL_REQUIRE` | `1` |
| `SECURE_SSL_REDIRECT` | `1` |
| `OPENAI_API_KEY` | OpenRouter |
| `OPENAI_BASE_URL` | `https://openrouter.ai/api/v1` |
| `OPENAI_MODEL` | `deepseek/deepseek-chat-v3.1` |
| `EMAIL_BACKEND_MODE` | `smtp` |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_USE_TLS` | `1` |
| `EMAIL_HOST_USER` | Gmail |
| `EMAIL_HOST_PASSWORD` | app password |
| `DEFAULT_FROM_EMAIL` | тот же Gmail |

5. Запустить деплой / дождаться статуса «Работает».
6. В настройках **включить домен** Amvera, открыть URL.

`ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS` уточни по фактическому URL из Amvera (часто `*.amvera.io`).

### 4. После первого деплоя

Через консоль/SSH Amvera (если есть) или management one-off:

```bash
cd /app/app
python manage.py seed_demo
python manage.py createsuperuser
```

Если shell недоступен — напиши, сделаем авто-seed при старте по флагу env.

### Файлы деплоя

| Файл | Назначение |
|------|------------|
| `Dockerfile` | образ Python 3.12 |
| `amvera.yaml` | Docker + порт 8000 |
| `app/start.sh` | migrate, static, gunicorn |
| `render.yaml` | устаревший вариант (Render из РФ часто недоступен) |

## Структура приложения

| Приложение | Назначение |
|------------|------------|
| `accounts` | Регистрация и вход |
| `contacts` | Адресаты, события, журнал |
| `social_graph` | Связи |
| `greetings` | Генерация текстов |
| `mailer` | Очередь и SMTP |
