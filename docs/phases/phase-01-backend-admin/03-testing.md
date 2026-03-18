# Phase 01 — Backend + БД + Admin (MVP): тестирование

## Smoke‑тесты
- [ ] `POST /api/reviews`:
  - текст < 20 → 400 + `text_too_short`
  - текст > 800 → 400 + `text_too_long`
  - валидный текст → 200 + `pending`
- [ ] Отзыв появляется в Django Admin как `pending`.
- [ ] Approve в админке:
  - статус меняется на `approved`,
  - `GET /api/reviews` возвращает отзыв.
- [ ] Reject в админке:
  - отзыв не появляется в `GET /api/reviews`.
- [ ] Soft-delete опубликованного:
  - пропадает со стены и из `GET /api/reviews`.

## Проверка антиспама (минимум)
- [ ] При множественных быстрых отправках API возвращает 429.
