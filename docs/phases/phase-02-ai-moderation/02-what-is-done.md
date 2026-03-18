# Phase 02 — AI‑модерация (GitHub Models): что сделано

Реализована предмодерация для `POST /api/reviews` через быстрые правила + GitHub Models (модель `openai/gpt-4o-mini`).

## Что сделано
- Интеграция GitHub Models:
  - endpoint: `https://models.github.ai/inference/chat/completions`
  - model: `openai/gpt-4o-mini`
  - env: `GITHUB_MODELS_TOKEN`, `AI_TIMEOUT_SECONDS` (default 5)
- Строгий JSON-парсинг ответа модели по контракту master spec.
- Fail-safe: при недоступном AI/таймауте/невалидном JSON → `pending` + `needs_human_review` (пользователю всё равно возвращаем `pending`).
- Политика “без regex”:
  - `block_sensitive` от AI → всегда авто-блок (и не сохраняем).
  - `block_insult` от AI → авто-блок только при подтверждении (evidence):
    - если AI вернул `block_insult`, делаем 2-й запрос к модели и просим вернуть массив точных цитат/фрагментов из исходного текста (evidence),
    - если evidence пустой или цитаты не находятся в исходном тексте → понижаем до `needs_human_review` (pending),
    - если evidence подтверждён → блокируем и НЕ сохраняем отзыв.
- Словарь оскорблений:
  - если в тексте найдено слово/основа из словаря → `block_insult` сразу, без вызова AI.

## Где в коде
- `backend/reviews/ai_moderation.py` — правила + вызов GitHub Models + парсинг
- `backend/reviews/insult_dictionary.py` — словарь оскорблений
- `backend/reviews/views.py` — использование вердикта в `POST /api/reviews`
