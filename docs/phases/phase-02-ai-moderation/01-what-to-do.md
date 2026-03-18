# Phase 02 — AI‑модерация (GitHub Models): что надо сделать

## Цель фазы
Добавить предмодерацию (правила + GitHub Models) для `POST /api/reviews`:
- авто‑блок `block_insult` и `block_sensitive`,
- всё остальное → `pending`,
- fail‑safe: при сбое AI → `pending` + `needs_human_review`.

## Источники истины
- `docs/sources-of-truth/01-master-spec.md`

## Список задач
- [ ] Реализовать клиент GitHub Models (POST inference запрос).
- [ ] Реализовать строгий JSON‑парсинг ответа.
- [ ] Привязать вердикт к `user_message_key` (не показывать текст от AI).
- [ ] Логировать и сохранять AI‑метаданные (для модератора).

## Конфигурация (env, MVP)
- `GITHUB_MODELS_TOKEN` — GitHub token (PAT) с правом `models: read` для локального запуска.
- Endpoint: `https://models.github.ai/inference/chat/completions`
- Model id: `openai/gpt-4o-mini`
- Таймаут запроса (MVP): 5 секунд, иначе fail‑safe.
