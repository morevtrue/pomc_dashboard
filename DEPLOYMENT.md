# Деплой POMC Dashboard в Traefik

## Архитектура

- **Frontend**: Next.js (порт 3000) → `pomc.morevslava.duckdns.org`
- **Backend**: Django REST API (порт 8000) → `pomc-api.morevslava.duckdns.org`
- **Database**: PostgreSQL 16
- **Reverse Proxy**: Traefik с автоматическими SSL сертификатами

## Переменные окружения

Перед запуском обязательно настрой `.env` файл:

```bash
# Django Configuration
DJANGO_SECRET_KEY=<сгенерируй: openssl rand -base64 50>
DJANGO_DEBUG=0

# PostgreSQL Configuration
POSTGRES_DB=pomc
POSTGRES_USER=pomc
POSTGRES_PASSWORD=<надёжный пароль>

# Backend Database URL
DATABASE_URL=postgresql://pomc:<пароль>@db:5432/pomc

# AI Configuration (опционально)
GITHUB_MODELS_TOKEN=<GitHub PAT с правом models:read>
AI_TIMEOUT_SECONDS=5
```

## Запуск

```bash
cd ~/pomc_dashboard
docker compose -f docker-compose.prod.yml up -d --build
```

## Создание суперпользователя Django

```bash
docker exec -it pomc_backend python manage.py createsuperuser
```

Админка доступна по адресу: `https://pomc-api.morevslava.duckdns.org/admin`

## Проверка работы

```bash
# Проверка сертификатов
echo | openssl s_client -servername pomc.morevslava.duckdns.org -connect pomc.morevslava.duckdns.org:443 2>/dev/null | openssl x509 -noout -dates
echo | openssl s_client -servername pomc-api.morevslava.duckdns.org -connect pomc-api.morevslava.duckdns.org:443 2>/dev/null | openssl x509 -noout -dates

# Проверка API
curl https://pomc-api.morevslava.duckdns.org/api/reviews

# Логи
docker compose -f docker-compose.prod.yml logs -f
```

## Остановка

```bash
docker compose -f docker-compose.prod.yml down
```

## Обновление

```bash
cd ~/pomc_dashboard
git pull
docker compose -f docker-compose.prod.yml up -d --build
```
