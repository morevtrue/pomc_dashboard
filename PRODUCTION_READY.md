# POMC Dashboard - Production Ready ✓

## Статус деплоя

✅ Frontend: https://pomc.morevslava.duckdns.org  
✅ Backend API: https://pomc-api.morevslava.duckdns.org/api/reviews  
✅ Admin: https://pomc-api.morevslava.duckdns.org/admin  
✅ SSL сертификаты получены (действительны до 16 июня 2026)  
✅ PostgreSQL запущен и работает  
✅ Gunicorn (4 worker'а) обрабатывает запросы  

## Что было сделано

1. Созданы production Dockerfile'ы:
   - `backend/Dockerfile.prod` - с gunicorn вместо dev-сервера
   - `frontend/Dockerfile.prod` - standalone build для production

2. Настроен `docker-compose.prod.yml`:
   - Интеграция с Traefik (labels для роутинга и SSL)
   - Внутренняя сеть `pomc_internal` для DB
   - Внешняя сеть `traefik_public` для доступа через Traefik

3. Обновлён Django settings:
   - Добавлены домены в `ALLOWED_HOSTS`
   - Настроены `CSRF_TRUSTED_ORIGINS`
   - Добавлены `SECURE_PROXY_SSL_HEADER` и `USE_X_FORWARDED_HOST`
   - Настроен `STATIC_ROOT` для collectstatic

4. Созданы недостающие модули frontend:
   - `src/lib/apiTypes.ts` - типы для API
   - `src/lib/uiCopy.ts` - тексты интерфейса

5. Обновлён API route:
   - Трансформация ответа Django в формат для frontend

## Следующие шаги

### 1. Создай суперпользователя

```bash
docker exec -it pomc_backend python manage.py createsuperuser
```

### 2. Обнови секретные ключи в .env

```bash
cd ~/pomc_dashboard
nano .env
```

Замени:
- `DJANGO_SECRET_KEY` - сгенерируй: `openssl rand -base64 50`
- `POSTGRES_PASSWORD` - надёжный пароль
- Обнови пароль в `DATABASE_URL`

После изменения .env:
```bash
docker compose -f docker-compose.prod.yml up -d --force-recreate
```

### 3. Настрой AI-модерацию (опционально)

Если нужна автоматическая предмодерация отзывов:
- Получи GitHub Personal Access Token с правом `models:read`
- Добавь в .env: `GITHUB_MODELS_TOKEN=твой_токен`
- Перезапусти backend

## Проверка работы

```bash
# Логи
docker compose -f docker-compose.prod.yml logs -f

# Проверка API
curl https://pomc-api.morevslava.duckdns.org/api/reviews

# Тест отправки отзыва
curl -X POST https://pomc-api.morevslava.duckdns.org/api/reviews \
  -H "Content-Type: application/json" \
  -d '{"text":"Спасибо врачам за профессионализм и заботу!","author_name":"Тестовый пользователь"}'
```

## Управление

```bash
# Остановка
docker compose -f docker-compose.prod.yml down

# Перезапуск
docker compose -f docker-compose.prod.yml restart

# Обновление после git pull
docker compose -f docker-compose.prod.yml up -d --build
```
