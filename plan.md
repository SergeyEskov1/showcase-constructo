# Plan: доведение до production-ready

## Текущее состояние (MVP)

- FastAPI + PostgreSQL + Redis + Jinja2
- Публичная витрина `/s/{slug}` с карточками офферов из leads API
- Конструктор (админка) — CRUD витрин
- Кеш офферов в Redis (TTL 5 минут)
- AI-генерация заголовков через OpenAI Codex (leads proxy)
- Запуск одной командой: `docker compose up`

---

## 1. Авторизация и мультитенантность

**Проблема:** сейчас любой может редактировать любую витрину.

- Добавить модель `Partner` (id, email, api_key, created_at)
- API-ключ в заголовке `X-API-Key` для всех `/admin/api/*` роутов
- Привязать `Showcase.partner_id → Partner.id`
- Партнёр видит только свои витрины

```python
# Dependency для проверки ключа
async def get_current_partner(x_api_key: str = Header(...)) -> Partner:
    partner = await partner_repo.get_by_api_key(x_api_key)
    if not partner:
        raise HTTPException(401)
    return partner
```

---

## 2. Производительность (500к запросов/сутки ≈ 6 RPS среднее, пики до 50+ RPS)

### Кеширование
- Redis уже есть, TTL офферов 5 минут — достаточно для MVP
- Для горячих витрин: кеш HTML-ответа на уровне Redis (`/s/{slug}` → готовый HTML)
- Инвалидация кеша при обновлении витрины

### Горизонтальное масштабирование
```yaml
# docker-compose.prod.yml
app:
  deploy:
    replicas: 3
```
- Stateless сервис — масштабируется без изменений
- Redis и PostgreSQL вынести на managed-сервисы (Redis Cloud, RDS)

### CDN
- Статические ресурсы (шрифты, CSS) через CDN
- Публичные витрины кешировать на уровне CDN (Cloudflare) с TTL 60 сек

---

## 3. База данных

- Connection pooling: PgBouncer перед PostgreSQL
- Индексы: `showcases.slug` (уже есть), `showcases.partner_id`
- Read replica для публичных витрин (только чтение)
- Бэкапы: ежедневный pg_dump + point-in-time recovery

---

## 4. Надёжность

### Health checks
- `/health` — базовый (уже есть)
- `/health/ready` — проверка PostgreSQL + Redis
- `/health/live` — для Kubernetes liveness probe

### Retry и Circuit Breaker для leads API
```python
# При недоступности leads API — показывать кешированные офферы
# или заглушку вместо ошибки 503
```

### Graceful shutdown
- Уже реализован через lifespan — закрываем HTTP клиенты и пул БД

---

## 5. Observability

- **Логирование:** structlog → JSON формат → ELK/Loki
- **Метрики:** Prometheus + Grafana
  - `showcase_requests_total` — счётчик просмотров витрин
  - `offers_cache_hit_ratio` — эффективность кеша
  - `leads_api_latency` — время ответа внешнего API
- **Трейсинг:** OpenTelemetry → Jaeger

---

## 6. Безопасность

- CORS: явные домены (уже сделано, `["*"]` запрещён в production)
- `custom_code` (JS пиксели): санитизация или CSP политика
- Rate limiting на публичные витрины: `slowapi` или nginx limit_req
- HTTPS: nginx reverse proxy с Let's Encrypt
- Секреты: через переменные окружения (не в коде)

---

## 7. CI/CD

```yaml
# .github/workflows/ci.yml
- lint: ruff + mypy
- test: pytest + pytest-asyncio
- build: docker build
- deploy: docker compose pull && up -d (или Kubernetes)
```

---

## 8. Тесты

- Unit: сервисы с моками репозиториев и leads клиента
- Integration: pytest + реальная тестовая БД (PostgreSQL в Docker)
- E2E: httpx.AsyncClient против запущенного приложения

---

## 9. Приоритеты

| Приоритет | Задача | Срок |
|-----------|--------|------|
| P0 | Авторизация партнёров (API-ключ) | Sprint 1 |
| P0 | HTTPS + nginx | Sprint 1 |
| P1 | Тесты (coverage > 80%) | Sprint 1-2 |
| P1 | Метрики Prometheus | Sprint 2 |
| P2 | CDN для статики | Sprint 2 |
| P2 | Read replica PostgreSQL | Sprint 3 |
| P3 | Kubernetes / горизонтальное масштабирование | Sprint 3-4 |
