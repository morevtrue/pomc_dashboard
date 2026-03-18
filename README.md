# Стена благодарности — ФМБА ПОМЦ

Публичный сайт, на котором посетители могут оставить благодарность врачам/отделениям. После ручной модерации благодарности появляются на интерактивной стене на этом же сайте.

---

## Ключевой функционал (MVP)
- **Интерактивная стена**: отображает только подтверждённые (`approved`) отзывы.
- **Форма отправки**: создаёт отзыв и отправляет его на модерацию (`pending`).
- **AI‑предмодерация (GitHub Models → OpenAI `gpt-4o-mini`)**:
  - **авто‑блок** только для:
    - мата/оскорблений/угроз,
    - раскрытия чувствительных данных (ПДн/контакты/медицинская информация),
  - всё остальное уходит в `pending` на ручную модерацию.
- **Админ‑панель**: модерация очереди `pending` (approve/reject), soft-delete опубликованных, аудит действий.

---

## Технологии (выбранный стек)
- **Frontend**: Next.js (React) + TypeScript
- **Backend**: Django + DRF (Python)
- **DB**: PostgreSQL
- **Reverse proxy / TLS**: Traefik
- **Деплой**: Docker + docker-compose

---

## Документация

Вся документация находится в `docs/`.

- **Источники истины**: `docs/sources-of-truth/` — обязательны к чтению перед разработкой.
- **Руководства**: `docs/guides/` — как запускать/деплоить/эксплуатировать.
- **Фазы**: `docs/phases/` — текущая фаза, сделанное, тестирование.

Стартовая точка: `docs/00-START-HERE.md`.

---

## Локальный запуск backend (Phase 01, MVP)

1) Скопируй `.env.example` → `.env` и задай `DJANGO_SECRET_KEY`.
2) Запусти:

```bash
docker compose up -d --build
```

3) Открой:
- Backend: `http://localhost:8000`
- Admin: `http://localhost:8000/admin`

### Создание администратора (superuser)

```bash
docker compose exec backend python manage.py createsuperuser
```

Далее зайди в `http://localhost:8000/admin` и введи **Username** и **Password**, которые указал при создании.

### Smoke-запросы без Postman

PowerShell:

```powershell
$body = @{
  text = "Спасибо врачам за профессионализм! Очень помогли."
  author_name = "Алексей"
  doctor_name = "Иванов И.И."
  department = "Терапия"
} | ConvertTo-Json -Depth 5

# В Windows PowerShell 5.1 иногда важно явно отправлять UTF-8 байты, иначе кириллица может стать "????" в БД.
$utf8 = [System.Text.Encoding]::UTF8
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/reviews" -ContentType "application/json; charset=utf-8" -Body $utf8.GetBytes($body)
Invoke-RestMethod -Method Get  -Uri "http://localhost:8000/api/reviews?page=1&page_size=20"
```

curl:

```bash
curl -X POST "http://localhost:8000/api/reviews" ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"Спасибо врачам за профессионализм! Очень помогли.\",\"author_name\":\"Алексей\",\"doctor_name\":\"Иванов И.И.\",\"department\":\"Терапия\"}"
```

### AI-модерация (Phase 02)

По умолчанию AI включается автоматически, **если задан** `GITHUB_MODELS_TOKEN` в `.env`.
Таймаут запроса к GitHub Models: `AI_TIMEOUT_SECONDS` (по умолчанию 5).

### Traefik (опционально, dev)

```bash
docker compose -f docker-compose.yml -f docker-compose.traefik.yml up -d --build
```

Traefik dashboard: `http://localhost:8080`
