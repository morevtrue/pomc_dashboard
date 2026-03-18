# Phase 01 — Backend + БД + Admin (MVP): что сделано

Реализован MVP backend (Django + DRF) + PostgreSQL (docker-compose) + Django Admin для модерации.

## Что сделано
- Django проект `backend/` + приложение `reviews`.
- Модель `Review` и миграции по `docs/sources-of-truth/01-master-spec.md`.
- Public API:
  - `GET /api/reviews` — только `approved`, пагинация.
  - `POST /api/reviews` — валидация 20–800, создаёт `pending`, rate limit.
- Django Admin:
  - очередь `pending` (в списке идёт первой),
  - approve / reject / soft-delete,
  - аудит: `moderated_by`, `moderated_at`.
- Docker:
  - `docker-compose.yml` с Postgres и backend,
  - опционально `docker-compose.traefik.yml` (dev-заготовка).

## Как проверить (smoke)
1) `docker compose up -d --build`
2) `POST /api/reviews` валидным текстом → `pending`
3) В админке approve → отзыв появляется в `GET /api/reviews`
