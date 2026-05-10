# Hotel Booking (Backend + SPA)

Проект для курсовой по бэкенд-разработке: серверная часть системы управления бронированием отелей.

## Стек
- Backend: FastAPI + Strawberry GraphQL
- БД: PostgreSQL
- ORM: SQLAlchemy
- Frontend: React + TypeScript (Vite)

## Быстрый старт (Docker)

```bash
docker compose up --build
```

Сервисы:
- GraphQL API: http://localhost:8000/graphql
- SPA: http://localhost:5173

Остановка:

```bash
docker compose down
```

## Локальный запуск (без Docker)

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

При необходимости задай DATABASE_URL (по умолчанию postgres/postgres@localhost:5432/hotel_booking):

```bash
export DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/hotel_booking
```

Запуск API:

```bash
make runserver
```

### Frontend

```bash
cd project
npm install
npm run dev
```

## Команды Makefile

```bash
make runserver   # только backend
make spa-install # установка зависимостей SPA
make spa-dev     # запуск SPA
make dev         # backend + SPA
make docker-up   # docker compose up --build
make docker-down # docker compose down
```

## Примечания
- Таблицы БД создаются автоматически при старте backend.
- GraphQL endpoint доступен по /graphql.
