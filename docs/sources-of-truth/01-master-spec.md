# 01. MASTER SPEC — единый источник истины (MVP)

> Это **единственный** документ, который обязателен для чтения AI‑агентом перед разработкой.
> Он заменяет PRD/Tech Stack/Architecture/API/DB/Moderation/AI/UI/Security/Constants в разрозненных файлах.

---

## 1) Цель продукта
Публичный сайт ФМБА ПОМЦ, где пользователь оставляет благодарность врачам/отделениям. После ручной модерации благодарность появляется на интерактивной стене.

---

## 2) Инварианты (нельзя “случайно” нарушить)

### 2.1 Публичная стена
- Стена отображает **только** отзывы со статусом `approved`.
- **Поиска/фильтров на MVP нет.**

### 2.2 Модерация
- Любой принятый отзыв создаётся со статусом `pending`.
- Негатив/претензии **не блокируются автоматически** → уходят в `pending` (решает модератор).
- Авто‑блок только по “жёстким причинам”:
  - мат/оскорбления/угрозы → `block_insult`
  - чувствительные данные (ПДн/контакты/медицинская информация) → `block_sensitive`
- Заблокированные отзывы (`blocked_*`) **не сохраняем** (приватность).
- Пользовательские сообщения показываем **только** из раздела “UI copy” (по ключам), не из текста модели.

---

## 3) Стек (утверждено)
- **Frontend**: Next.js (React) + TypeScript
- **Backend**: Django + DRF (Python)
- **DB**: PostgreSQL
- **Reverse proxy / TLS**: Traefik
- **Деплой**: Docker + docker-compose
- **Админ‑панель**: Django Admin

---

## 4) Поля формы (MVP)

Поля (все включены в MVP):
- `text` (обязательно)
- `author_name` (опционально; если пусто → показываем “Анонимно”)
- `doctor_name` (опционально)
- `department` (опционально)

Предупреждение в форме (обязательно): см. UI copy → `form_privacy_notice`.

---

## 5) Константы и перечисления (единое место)

### 5.1 Лимиты текста
- `TEXT_MIN_LENGTH = 20`
- `TEXT_MAX_LENGTH = 800`

### 5.2 Пагинация публичного API
- `DEFAULT_PAGE = 1`
- `DEFAULT_PAGE_SIZE = 20`
- `MAX_PAGE_SIZE = 50`

### 5.3 Enum
- `ReviewStatus`: `pending | approved | rejected | deleted`
- `AiVerdict`: `allow | block_insult | block_sensitive | needs_human_review`

### 5.4 UserMessageKey (ключи сообщений)
- `review_submitted_pending`
- `blocked_insult`
- `blocked_sensitive`
- `rate_limited`
- `submit_failed_generic`
- `moderation_unavailable` (если используется)
- `text_too_short`
- `text_too_long`

### 5.5 ValidationErrorKey (ключи ошибок валидации)
- `text_required`
- `text_too_short`
- `text_too_long`

---

## 6) Таблица “что происходит при отправке отзыва”

### 6.1 Валидация до AI
| Ситуация | HTTP | Ответ | Что сохраняем |
|---|---:|---|---|
| `text` отсутствует | 400 | `validation_error` + `text_required` | ничего |
| `len(text) < TEXT_MIN_LENGTH` | 400 | `validation_error` + `text_too_short` | ничего |
| `len(text) > TEXT_MAX_LENGTH` | 400 | `validation_error` + `text_too_long` | ничего |
| превышен rate limit | 429 | `rate_limited` (по ключу) | ничего |

### 6.2 Вердикт AI и результат
| `ai_verdict` | API `result` | `user_message_key` | `Review.status` | Что сохраняем |
|---|---|---|---|---|
| `block_insult` | `blocked` | `blocked_insult` | — | **не сохраняем** |
| `block_sensitive` | `blocked` | `blocked_sensitive` | — | **не сохраняем** |
| `allow` | `pending` | `review_submitted_pending` | `pending` | сохраняем `Review` + AI‑метаданные |
| `needs_human_review` | `pending` | `review_submitted_pending` | `pending` | сохраняем `Review` + AI‑метаданные (флаг сомнения) |

### 6.3 Модератор
| Действие | Итоговый статус | Видимость на стене |
|---|---|---|
| approve | `approved` | да |
| reject | `rejected` | нет |
| soft-delete | `deleted` | нет |

---

## 7) API (MVP)

### 7.1 GET `/api/reviews`
Возвращает отзывы для стены (только `approved`).

**Query (опционально):**
- `page` (default `DEFAULT_PAGE`)
- `page_size` (default `DEFAULT_PAGE_SIZE`, max `MAX_PAGE_SIZE`)

**Response 200 (пример):**
```json
{
  "page": 1,
  "page_size": 20,
  "total": 123,
  "items": [
    {
      "id": "uuid-or-int",
      "created_at": "2026-01-31T12:00:00Z",
      "text": "Спасибо врачу...",
      "author_name": "Анонимно",
      "doctor_name": "Иванов И.И.",
      "department": "Хирургия"
    }
  ]
}
```

### 7.2 POST `/api/reviews`
Принимает отзыв и выполняет предмодерацию.

**Request body (пример):**
```json
{
  "text": "Спасибо врачам за профессионализм!",
  "author_name": "Алексей",
  "doctor_name": "Иванов И.И.",
  "department": "Терапия"
}
```

**Response 200 (pending):**
```json
{
  "result": "pending",
  "user_message_key": "review_submitted_pending"
}
```

**Response 200 (blocked):**
```json
{
  "result": "blocked",
  "user_message_key": "blocked_sensitive"
}
```

**Response 400 (валидация):**
```json
{
  "error": "validation_error",
  "fields": {
    "text": "text_too_short | text_too_long | text_required"
  }
}
```

**Response 429:** rate limit (антиспам).

---

## 8) Схема БД (логическая, MVP)

### Таблица `reviews`

**Основные поля:**
- `id` (PK)
- `created_at`, `updated_at`
- `text` (required)
- `author_name` (nullable)
- `doctor_name` (nullable)
- `department` (nullable)

**Модерация:**
- `status` (`pending|approved|rejected|deleted`)
- `moderated_by_id` (nullable)
- `moderated_at` (nullable)
- `moderator_comment` (nullable)

**AI‑метаданные:**
- `ai_verdict` (nullable)
- `ai_reason_codes` (json/array, nullable)
- `ai_explanation_for_moderator` (nullable)
- `ai_confidence` (nullable)
- `ai_model` (nullable)
- `prompt_version` (nullable)
- `ai_checked_at` (nullable)

**Антиспам (опционально, без хранения ПДн):**
- `submitter_ip_hash` (nullable)
- `user_agent_hash` (nullable)

**Индексы (рекомендуемые):**
- по (`status`, `created_at desc`)

---

## 9) Политика модерации (кратко)

### Что отклоняем без исключений
- мат/оскорбления/угрозы
- чувствительные данные (ПДн/контакты/медицинская информация)
- реклама/спам/ссылки
- травля/дискриминация

### Негатив
- не блокируем автоматически (идёт в `pending`)
- на стене благодарности, как правило, отклоняем (решение модератора)

### Редактирование текста
MVP: **не редактируем** (approve как есть или reject).

---

## 10) AI‑модерация (GitHub Models → OpenAI `gpt-4o-mini`) — контракт

### Правило
AI классифицирует только “жёсткие причины” для авто‑блока.

### Выход (строго JSON)
```json
{
  "verdict": "allow | block_insult | block_sensitive | needs_human_review",
  "reason_codes": ["string"],
  "explanation_for_moderator": "string",
  "confidence": 0.0
}
```

### Интеграция (GitHub Models)
- Endpoint inference: `https://models.github.ai/inference/chat/completions`
- Аутентификация: GitHub token в заголовке `Authorization: Bearer <TOKEN>`
  - локально: PAT с правом `models: read` (или `models` scope, в зависимости от типа токена)
  - в GitHub Actions: `GITHUB_TOKEN` + `permissions: models: read`
- Model id (MVP): `openai/gpt-4o-mini`
- Рекомендуемый режим ответа: `response_format: {"type":"json_object"}` (чтобы получить корректный JSON без “болтовни”)

### Fail‑safe
Если AI недоступен/таймаут/невалидный JSON:
- **не блокируем** пользователя ошибкой,
- сохраняем как `pending` + `needs_human_review`.

---

## 11) UI copy (тексты по ключам)

**form_privacy_notice**  
«Пожалуйста, не указывайте в отзыве диагнозы, номера телефонов, адреса, ФИО пациентов и другие персональные или медицинские данные.»

**review_submitted_pending**  
«Спасибо! Ваш отзыв отправлен на модерацию. После проверки он появится на стене благодарности.»

**blocked_insult**  
«Мы не можем принять отзыв: в нём есть оскорбления или ненормативная лексика. Попробуйте переформулировать текст в уважительном тоне.»

**blocked_sensitive**  
«Похоже, в тексте есть персональные или медицинские данные (например, диагноз, телефон, адрес, ФИО пациента). Чтобы защитить вашу приватность, мы не можем принять такой отзыв. Пожалуйста, уберите эти сведения и отправьте текст ещё раз.»

**text_too_short**  
«Пожалуйста, напишите чуть подробнее (минимум 20 символов).»

**text_too_long**  
«Текст слишком длинный (максимум 800 символов). Пожалуйста, сократите отзыв.»

**rate_limited**  
«Слишком много попыток за короткое время. Пожалуйста, попробуйте ещё раз чуть позже.»

**submit_failed_generic**  
«Не получилось отправить отзыв. Пожалуйста, попробуйте ещё раз позже.»

**moderation_unavailable** (если используется)  
«Сейчас проверка текста временно недоступна. Мы всё равно отправили отзыв на модерацию.»

---

## 12) Безопасность (минимальный чек‑лист)
- HTTPS через Traefik, HTTP→HTTPS.
- Админка: сильные пароли, 2FA по возможности, желательно ограничение IP/VPN.
- Rate limit на `POST /api/reviews`.
- Бэкапы PostgreSQL и проверка восстановления.
- Не логировать токены/секреты.

---

## 13) Фазы работ (где живой план/тесты)
См. `docs/phases/README.md`.

