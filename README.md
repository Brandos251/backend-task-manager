# Backend Task Manager v2

[![Backend CI](https://github.com/Brandos251/backend-task-manager/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Brandos251/backend-task-manager/actions/workflows/ci.yml)

Асинхронное backend-приложение на FastAPI для управления пользователями, проектами, задачами и комментариями

Проект разработан для практического изучения Python Backend Development и применения современных подходов к разработке REST API

## Возможности

- Регистрация и аутентификация пользователей
- Авторизация на основе JWT-токенов
- Хеширование паролей с использованием Argon2
- Управление собственным профилем пользователя
- CRUD для проектов, задач и комментариев
- Архивация и фильтрация проектов
- Управление статусами и приоритетами задач
- Разграничение доступа на основе принадлежности ресурсов пользователю
- Асинхронное взаимодействие с PostgreSQL и Redis
- Кеширование списков проектов и cache invalidation
- Rate limiting для неудачных попыток входа
- Валидация входных данных через Pydantic
- Обработка HTTP-ошибок и ошибок базы данных
- Миграции схемы базы данных через Alembic
- Автоматизированное тестирование через pytest
- Continuous Integration через GitHub Actions
- Контейнеризация приложения через Docker Compose

## Технологии

| Категория | Технологии |
| --- | --- |
| ЯП | Python 3.12 |
| Web Framework | FastAPI |
| ASGI Server | Uvicorn |
| БД | PostgreSQL 18 |
| ORM | SQLAlchemy (Async) |
| Драйвер PostgreSQL | Psycopg 3 |
| Миграции | Alembic |
| Валидация | Pydantic |
| Аутентификация | JWT, PyJWT |
| Хеширование паролей | Pwdlib, Argon2 |
| Кеширование и Rate Limiting | Redis |
| Тестирование | pytest, pytest-asyncio, HTTPX |
| Контейнеризация | Docker, Docker Compose |
| CI | GitHub Actions |

## Архитектура

В проекте используется многослойная архитектура:

```text
Client
  | 
  v
Router
  |
  v
Service
  |
  v
Repository
  |
  v
PostgreSQL
```

- Router - обработка HTTP-запросов и формирование ответов
- Service - реализация бизнес-логики
- Repository - взаимодействие с базой данных
- Models - описание ORM-моделей
- Schemas - валидация и сериализация данных
- Dependencies - зависимости FastAPI, аутентификация и rate limiting
- Core - общие компоненты приложения, безопасность и подключение к Redis

## Структура проекта

```text
backend_task_manager/
├── .github/
│   └── workflows/
│       └── ci.yml
├── alembic/
│   └── versions/
├── app/
│   ├── core/
│   ├── db/
│   ├── dependencies/
│   ├── models/
│   ├── repositories/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_authorization.py
│   ├── test_comments.py
│   ├── test_database.py
│   ├── test_projects.py
│   ├── test_redis.py
│   ├── test_tasks.py
│   └── test_users.py
├── .dockerignore
├── .env.example
├── .gitignore
├── alembic.ini
├── compose.yaml
├── Dockerfile
├── pytest.ini
├── requirements.txt
└── README.md
```

## Модель данных

```text
User
  └── Project
        └── Task
              └── Comment
```

- User - пользователь приложения
- Project - проект, принадлежащий пользователю
- Task - задача внутри проекта
- Comment - комментарий к задаче

Между сущностями используются связи One-to-Many

## Authentication и Authorization

Для аутентификации используется JWT

- При регистрации пароль хешируется через Argon2
- При успешном входе пользователь получает access token
- Срок действия токена составляет 30 минут
- Защищенные endpoints требуют Bearer-токен
- Пользователь может работать только со своими ресурсами
- При запросе чужого проекта, задачи или комментария возвращается HTTP 404

## Redis

Redis используется для решения двух задач

### Кеширование

Реализован подход Cache-Aside для списков проектов

- Кеш формируется отдельно для каждого пользователя и фильтра архивации
- TTL составляет 60 секунд
- При создании, обновлении или удалении проекта выполняется cache invalidation
- При недоступности Redis приложение обращается напрямую к PostgreSQL

### Rate Limiting

Ограничение применяется к неудачным попыткам входа

- Лимит - 5 неудачных попыток
- Временное окно - 60 секунд
- Ограничение определяется по IP-адресу клиента
- При превышении лимита возвращается HTTP 429
- При успешном входе счетчик сбрасывается

При недоступности Redis используется подход Fail-Open:
аутентификация продолжает работать без ограничения частоты запросов

## Основные API endpoints

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Получение JWT-токена |
| GET | `/db/users/me` | Получение своего профиля |
| PATCH | `/db/users/me` | Обновление профиля |
| DELETE | `/db/users/me` | Удаление профиля |
| GET, POST | `/db/projects/` | Список и создание проектов |
| GET, PATCH, DELETE | `/db/projects/{project_id}` | Управление проектом |
| GET | `/db/projects/{project_id}/tasks` | Задачи проекта |
| GET, POST | `/db/tasks/` | Список и создание задач |
| GET, PATCH, DELETE | `/db/tasks/{task_id}` | Управление задачей |
| GET, POST | `/db/tasks/{task_id}/comments` | Список и создание комментариев |
| GET, PATCH, DELETE | `/db/tasks/{task_id}/comments/{comment_id}` | Управление комментарием |

## Настройка окружения

Клонировать репозиторий:

```bash
git clone https://github.com/Brandos251/backend-task-manager.git
cd backend-task-manager
```

Создать файл `.env` на основе `.env.example`

Указать необходимые переменные окружения:

| Переменная | Назначение |
| --- | --- |
| DB_HOST | Адрес PostgreSQL |
| DB_PORT | Порт PostgreSQL |
| DB_NAME | Основная база данных |
| DB_USER | Пользователь PostgreSQL |
| DB_PASSWORD | Пароль PostgreSQL |
| JWT_SECRET_KEY | Секретный ключ для JWT |
| REDIS_URL | Адрес основного Redis |
| TEST_DB_NAME | Тестовая база данных |
| TEST_REDIS_URL | Адрес тестового Redis |

Для генерации JWT_SECRET_KEY можно использовать:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Файл `.env` не должен попадать в Git

## Локальный запуск

Для локального запуска необходимы Python 3.12, PostgreSQL и Redis

### 1. Создать виртуальное окружение

```bash
python -m venv .venv
```

Активация на Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Активация на Linux/macOS:

```bash
source .venv/bin/activate
```

### 2. Установить зависимости

```bash
python -m pip install -r requirements.txt
```

### 3. Подготовить PostgreSQL и Redis

Создать основную базу данных PostgreSQL с именем,
указанным в DB_NAME

Запустить Redis на порту 6379

При необходимости Redis можно запустить через Docker:

```bash
docker run -d --name task-manager-redis -p 127.0.0.1:6379:6379 redis:alpine
```

### 4. Применить миграции

```bash
python -m alembic upgrade head
```

### 5. Запустить приложение

```bash
python -m uvicorn app.main:app --reload
```

Документация API доступна по адресу:

http://127.0.0.1:8000/docs

## Запуск через Docker

Перед запуском необходимо создать и настроить файл `.env`

### 1. Собрать и запустить контейнеры

```bash
docker compose up -d --build
```

Docker Compose запустит три сервиса:

- api - FastAPI-приложение
- db - PostgreSQL
- redis - Redis

Для PostgreSQL и Redis настроены healthchecks

FastAPI взаимодействует с PostgreSQL и Redis внутри Docker-сети
по именам соответствующих сервисов

### 2. Применить миграции

```bash
docker compose exec api alembic upgrade head
```

### 3. Проверить состояние контейнеров

```bash
docker compose ps
```

Swagger UI доступен по адресу:

http://127.0.0.1:8000/docs

### 4. Остановить приложение

```bash
docker compose down
```

Данные PostgreSQL сохраняются в именованном Docker volume

## Использование API

После запуска приложения:

1. Зарегистрировать пользователя через POST /auth/register
2. Нажать Authorize в Swagger UI
3. Ввести email в поле username и пароль в поле password
4. Создать проект
5. Создать задачу внутри проекта
6. Добавить комментарий к задаче

## Тестирование

В проекте реализовано 72 автоматизированных теста

Проверяются:

- Подключение к базе данных
- Регистрация и аутентификация
- Управление профилем
- CRUD для проектов, задач и комментариев
- Разграничение доступа между пользователями
- Кеширование и cache invalidation
- Rate limiting
- Поведение приложения при недоступности Redis

### Подготовка тестового окружения

Создать отдельную базу данных PostgreSQL:

```sql
CREATE DATABASE backend_task_manager_test;
```

Запустить отдельный контейнер Redis:

```bash
docker run -d --name redis-test -p 127.0.0.1:6380:6379 redis:alpine
```

Указать в файле `.env`:

```env
TEST_DB_NAME=backend_task_manager_test
TEST_REDIS_URL=redis://127.0.0.1:6380/0
```

Тестовые миграции применяются автоматически через pytest-фикстуру

Для изоляции тестов используются:

- Отдельная тестовая база данных PostgreSQL
- Отдельный экземпляр Redis
- Transaction rollback и SAVEPOINT
- Подмена зависимостей FastAPI
- Pytest-фикстуры

Тестовый Redis очищается перед тестами и после них
Не используйте для тестирования основной Redis

### Запуск тестов

```bash
python -m pytest -v
```

Результат последней полной проверки:

```text
72 passed
```

## Continuous Integration

В проекте настроен CI через GitHub Actions

Workflow автоматически запускается:

- При создании и обновлении Pull Request в main
- При push в main

Этапы CI:

1. Получение исходного кода
2. Настройка Python 3.12
3. Запуск тестовых PostgreSQL и Redis
4. Установка зависимостей
5. Запуск pytest

Это позволяет автоматически проверять изменения перед их объединением с основной веткой