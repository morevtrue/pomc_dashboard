# 02. Локальная разработка (гайд)

> Этот документ описывает ожидаемый способ локального запуска после появления кода и `docker-compose.yml`.

## 1) Требования
- Windows 10+
- Docker Desktop

---

## 2) Переменные окружения
Ожидается файл `.env` (не коммитится) со значениями:
- `DATABASE_URL` или параметры подключения к Postgres
- `GITHUB_MODELS_TOKEN` (PAT) — токен GitHub Models для `POST /api/reviews` (см. master spec, раздел “AI‑модерация”)
- `DJANGO_SECRET_KEY`

---

## 3) Запуск (ожидаемый)

После появления compose:
- `docker compose up -d --build`

Ожидаемые адреса:
- Frontend (Next.js): `http://localhost:3000`
- Backend (Django): `http://localhost:8000`
- Admin: `http://localhost:8000/admin`

---

## 4) Тестовый сценарий (smoke)
- Отправить отзыв через форму → получить `pending` или `blocked_*`.
- Зайти в админку → увидеть `pending`.
- Approve → отзыв появился на стене.
