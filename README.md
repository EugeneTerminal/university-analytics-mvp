# University Analytics MVP

MVP веб-ориентированной информационно-аналитической системы для ВУЗа. Проект покрывает базовый пользовательский сценарий: авторизация, загрузка файла, preview и валидация набора данных, подтверждение или отклонение, запуск mock-аналитики, построение графиков, генерация текстового пояснения и создание версионируемых черновиков отчётов.

## Цель проекта

- быстро получить рабочий прототип для дипломного проекта или предпроектной демонстрации;
- заложить расширяемую архитектуру для будущей интеграции с 1С:Университет ПРОФ и 1С:БГУ;
- предусмотреть точки подключения для Power BI Embedded и реального LLM API без переделки базовых слоёв приложения.

## Архитектура

### Backend

- `FastAPI` для REST API
- `SQLAlchemy` для ORM
- `PostgreSQL` как основная БД в `docker-compose`
- `pandas` для импорта и аналитических преобразований
- JWT-аутентификация
- слои разделены на `routers`, `services`, `repositories`, `importers`, `analytics`, `ai`

### Frontend

- `React + TypeScript + Vite`
- `react-router-dom` для маршрутизации
- `axios` для API
- `recharts` для MVP-графиков
- отдельный `PowerBIEmbedStub` для будущего перехода на `powerbi-client`

### Интеграционные расширения

- `DataSource.source_type` и слои импорта уже предусматривают `file | onec_api | odata`
- `AiExplanationService` выделен в отдельный интерфейсный слой и пока работает в mock-режиме
- Power BI пока подключён как UI placeholder-компонент

## Структура проекта

```text
/backend
  /app
    main.py
    config.py
    database.py
    /models
    /schemas
    /routers
    /services
    /repositories
    /analytics
    /ai
    /importers
/frontend
  /src
    /api
    /components
    /pages
    /routes
    /types
    /widgets
/docker-compose.yml
/README.md
```

## Что уже реализовано в MVP

- JWT auth:
  - `POST /auth/register`
  - `POST /auth/login`
  - `GET /auth/me`
- datasets:
  - загрузка `CSV`, `XLSX`, базовая поддержка `JSON`
  - определение колонок и типов
  - подсчёт строк
  - поиск пустых значений
  - поиск дублей
  - preview первых 20 строк
  - `verify/reject`
- analytics:
  - `aggregation`
  - `dynamics`
  - `comparison`
  - `deviations`
  - `kpi`
  - `mixed`
- AI:
  - mock-пояснение только по агрегированным данным
- reports:
  - создание черновика из анализа
  - редактирование
  - новая версия
  - approve
- frontend:
  - sidebar
  - stepper процесса
  - экран preview
  - экран настройки анализа
  - экран результатов
  - редактор отчёта

## Роли и доступ

- `admin`: полный доступ
- `analyst`: загрузка, проверка, анализ, AI-пояснения, отчёты
- `manager`: просмотр отчётов и дашбордов

Ограничения применяются на backend endpoint-ах.

## Демоданные

Файл демоданных расположен в:

- `demo_data/university_indicators.csv`

Колонки:

- `period`
- `department`
- `activity_type`
- `indicator_name`
- `indicator_value`
- `unit`
- `funding_source`

Для пересоздания файла можно выполнить:

```bash
python backend/scripts/generate_demo_data.py
```

## Seed users

- `admin@example.com / admin123`
- `analyst@example.com / analyst123`
- `manager@example.com / manager123`

## Запуск через docker-compose

```bash
docker-compose up --build
```

После запуска:

- frontend: [http://localhost:5173](http://localhost:5173)
- backend: [http://localhost:8000](http://localhost:8000)
- Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)

## Локальный запуск без Docker

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

По умолчанию backend может стартовать и на SQLite для локальной разработки. В `docker-compose` он переключается на PostgreSQL через `DATABASE_URL`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Основные API endpoints

### Auth

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

### Datasets

- `POST /datasets/upload`
- `GET /datasets`
- `GET /datasets/{id}`
- `GET /datasets/{id}/preview`
- `POST /datasets/{id}/verify`
- `POST /datasets/{id}/reject`
- `GET /datasets/{id}/validation`

### Analytics

- `GET /analytics/options`
- `POST /analytics/run`
- `GET /analytics/runs/{id}`
- `GET /analytics/runs/{id}/charts`

### AI

- `POST /ai/explain-analysis/{analysis_run_id}`
- `POST /ai/explain-chart/{chart_id}`
- `GET /ai/explanations/{id}`

### Reports

- `POST /reports/from-analysis/{analysis_run_id}`
- `GET /reports`
- `GET /reports/{id}`
- `PUT /reports/{id}`
- `POST /reports/{id}/approve`
- `POST /reports/{id}/new-version`

### Power BI

- `GET /powerbi/config`

Возвращает mock-конфиг и комментарий о том, что реальная интеграция подключается позже.

## Пользовательский сценарий

1. Пользователь входит в систему.
2. Загружает файл.
3. Открывает карточку набора данных.
4. Просматривает preview и validation summary.
5. Подтверждает набор.
6. Выбирает тип анализа и параметры.
7. Запускает анализ.
8. Просматривает таблицы и графики.
9. Генерирует mock-пояснение.
10. Создаёт черновик отчёта.
11. Редактирует и сохраняет версии.

## Особенности безопасности и ИИ

- авторизация на JWT;
- роли ограничивают доступ к endpoint-ам;
- AI-модуль не использует сырые персональные данные;
- `AiExplanationService` получает только агрегированные `analysis_result` и chart summary.

## Дальнейшие этапы

1. Реальная интеграция с 1С через OData и HTTP-сервисы.
2. Подключение Power BI Embedded через `powerbi-client`.
3. Подключение реального LLM API вместо mock AI.
4. Экспорт отчётов в PDF/DOCX.
5. Расширение аналитических сценариев и более гибкая настройка показателей.

## Что можно улучшить дальше

- добавить Alembic для миграций;
- вынести auth/session state на более зрелую схему;
- поддержать асинхронные задачи для тяжёлых аналитических расчётов;
- добавить тесты backend и frontend;
- улучшить UX фильтров на основе реально доступных значений набора данных;
- добавить полноценный status lifecycle для dataset processing pipeline.
