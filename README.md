# Showcase Constructor

MVP конструктора витрин финансовых офферов (МФО/займы).

## Запуск

```bash
cp .env.example .env
# Вставить CODEX_API_KEY в .env
docker compose up --build
```

Приложение доступно на http://localhost:8000

- Конструктор (админка): http://localhost:8000/admin/
- Публичная витрина: http://localhost:8000/s/{slug}
- API docs: http://localhost:8000/docs

## Миграции

```bash
docker compose exec app alembic upgrade head
```
