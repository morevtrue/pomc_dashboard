# Phase 03 — Frontend (Next.js): что сделано

Реализован MVP frontend (Next.js + TypeScript + Tailwind):
- стена благодарности “как сцена” (только `approved`, горизонтальная бесконечная прокрутка),
- форма отправки (валидация 20–800, pending/blocked/400/429),
- UI copy строго по ключам из master spec,
- прокси `/api/reviews` через Next API route (без CORS).

## Как проверить
1) `docker compose up -d --build`
2) Открыть `http://localhost:3000`
3) Проверить стену:
   - навести курсор на стену и прокрутить колесо → скролл по X
   - прокрутить вправо → подгружаются следующие отзывы
   - кликнуть карточку → открывается модалка, закрывается кнопкой/кликом вне/ESC
4) Отправить отзыв → увидеть `review_submitted_pending`

## Изменённые файлы (основное)
- `frontend/src/components/ReviewsWall.tsx` — «сцена», горизонтальный скролл, бесконечная подгрузка, модалка
- `docs/phases/phase-03-frontend/01-what-to-do.md`, `03-testing.md` — обновлены под новый UX
