# Быстрый старт POMC Dashboard

## 1. Настрой переменные окружения

```bash
cd ~/pomc_dashboard
cp .env.example .env
nano .env
```

Обязательно измени:
- `DJANGO_SECRET_KEY` - сгенерируй: `openssl rand -base64 50`
- `POSTGRES_PASSWORD` - надёжный пароль
- `DATABASE_URL` - обнови пароль в строке подключения

## 2. Запусти проект

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

## 3. Создай суперпользователя

```bash
docker exec -it pomc_backend python manage.py createsuperuser
```

## 4. Проверь работу

- Frontend: https://pomc.morevslava.duckdns.org
- Backend API: https://pomc-api.morevslava.duckdns.org/api/reviews
- Admin: https://pomc-api.morevslava.duckdns.org/admin

## Логи

```bash
docker compose -f docker-compose.prod.yml logs -f
```
