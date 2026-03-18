# Phase 01 — Backend + БД + Admin (MVP): что надо сделать

## Цель фазы
Поднять backend, БД и админ‑панель, чтобы уже можно было:
- принимать отзывы (`POST /api/reviews`),
- отдавать стене `approved` отзывы (`GET /api/reviews`),
- модерировать очередь `pending` через Django Admin.

## Источники истины (обязательно следовать)
- `docs/sources-of-truth/01-master-spec.md`

## Список задач (план)
- [ ] Создать Django проект и настройки окружения.
- [ ] Подключить PostgreSQL, миграции.
- [ ] Модель `Review` по `docs/sources-of-truth/01-master-spec.md` (раздел “Схема БД”).
- [ ] Django Admin:
  - список `pending`,
  - approve/reject/soft-delete,
  - аудит (кто/когда/что).
- [ ] Public API:
  - `GET /api/reviews` (только `approved`, пагинация),
  - `POST /api/reviews` (валидация 20–800, создаёт `pending`).
- [ ] Антиспам минимум: rate limit на `POST /api/reviews`.

## Критерий завершения фазы
- Можно отправить отзыв → он в `pending`.
- Можно approve в админке → отзыв появляется в `GET /api/reviews`.
