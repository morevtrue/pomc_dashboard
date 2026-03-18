"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import type { ReviewItem, ReviewsListResponse } from "@/lib/apiTypes";

function formatDate(iso: string) {
  // ISO приходит с Z, показываем аккуратно для RU
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return new Intl.DateTimeFormat("ru-RU", { dateStyle: "medium" }).format(d);
}

function hashToUnit(input: string) {
  // Детерминированный «рандом» (0..1) для стабильной раскладки.
  let h = 2166136261;
  for (let i = 0; i < input.length; i++) {
    h ^= input.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  // unsigned → 0..1
  return (h >>> 0) / 0xffffffff;
}

function clamp(n: number, min: number, max: number) {
  return Math.max(min, Math.min(max, n));
}

export function ReviewsWall() {
  const [items, setItems] = useState<ReviewItem[]>([]);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  const [total, setTotal] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selected, setSelected] = useState<ReviewItem | null>(null);

  const canLoadMore = useMemo(() => {
    if (total === null) return false;
    return items.length < total;
  }, [items.length, total]);

  const scrollRef = useRef<HTMLDivElement | null>(null);
  const loadingRef = useRef(false);
  const canLoadMoreRef = useRef(false);
  const pageRef = useRef(1);

  async function load(p: number, replace: boolean) {
    setLoading(true);
    setError(null);
    loadingRef.current = true;
    try {
      const res = await fetch(`/api/reviews?page=${p}&page_size=${pageSize}`, { cache: "no-store" });
      if (!res.ok) {
        setError("Не удалось загрузить отзывы. Попробуйте обновить страницу.");
        setLoading(false);
        loadingRef.current = false;
        return;
      }
      const data = (await res.json()) as ReviewsListResponse;
      setTotal(data.total);
      setItems((prev) => (replace ? data.items : [...prev, ...data.items]));
      setPage(data.page);
      pageRef.current = data.page;
      canLoadMoreRef.current = (replace ? data.items.length : items.length + data.items.length) < data.total;
    } catch {
      setError("Не удалось загрузить отзывы. Попробуйте обновить страницу.");
    } finally {
      setLoading(false);
      loadingRef.current = false;
    }
  }

  useEffect(() => {
    void load(1, true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    canLoadMoreRef.current = canLoadMore;
  }, [canLoadMore]);

  useEffect(() => {
    pageRef.current = page;
  }, [page]);

  // Гибридное поведение колеса: когда курсор над стеной — колесо двигает по X.
  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;

    const onWheel = (e: WheelEvent) => {
      // Трекпад может отдавать deltaX — учитываем его тоже.
      const dx = e.deltaX;
      const dy = e.deltaY;
      if (dx === 0 && dy === 0) return;

      // Преобразуем вертикальную прокрутку в горизонтальную.
      const delta = Math.abs(dy) > Math.abs(dx) ? dy : dx;
      el.scrollLeft += delta;
      e.preventDefault();
    };

    el.addEventListener("wheel", onWheel, { passive: false });
    return () => el.removeEventListener("wheel", onWheel as EventListener);
  }, []);

  // Бесконечная подгрузка вправо.
  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;

    const onScroll = () => {
      if (!canLoadMoreRef.current) return;
      if (loadingRef.current) return;
      const nearEnd = el.scrollLeft + el.clientWidth >= el.scrollWidth - 500;
      if (!nearEnd) return;
      void load(pageRef.current + 1, false);
    };

    el.addEventListener("scroll", onScroll, { passive: true });
    return () => el.removeEventListener("scroll", onScroll as EventListener);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ESC закрывает модалку
  useEffect(() => {
    if (!selected) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setSelected(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [selected]);

  const scene = useMemo(() => {
    const SCENE_H = 420;
    const CARD_W = 280;
    const CARD_H = 190;
    const GAP = 22;
    const PAD_X = 24;
    const PAD_Y = 18;

    const width = PAD_X * 2 + items.length * (CARD_W + GAP) + 220;
    const height = SCENE_H;

    const positioned = items.map((r, idx) => {
      const baseX = PAD_X + idx * (CARD_W + GAP);
      const u1 = hashToUnit(r.id + ":y");
      const u2 = hashToUnit(r.id + ":r");
      const u3 = hashToUnit(r.id + ":xj");
      const y = Math.round(PAD_Y + u1 * (SCENE_H - CARD_H - PAD_Y * 2));
      const rot = (u2 * 2 - 1) * 1.2; // -1.2..1.2 deg
      const x = Math.round(baseX + (u3 * 2 - 1) * 10); // небольшой jitter

      return { r, x, y, rot, w: CARD_W };
    });

    return { width, height, positioned, SCENE_H, PAD_X };
  }, [items]);

  return (
    <section className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold">Стена благодарности</h2>
          <p className="mt-1 text-sm text-slate-600">
            Публикуются только отзывы, прошедшие модерацию. Наведи курсор на стену и прокручивай колесо — она поедет
            вправо/влево.
          </p>
        </div>
        <div className="text-sm text-slate-500">{total !== null ? `Всего: ${total}` : ""}</div>
      </div>

      {error ? (
        <div className="mt-4 rounded-xl bg-amber-50 p-4 text-sm text-amber-900 ring-1 ring-amber-200">{error}</div>
      ) : null}

      <div
        ref={scrollRef}
        className="relative mt-6 overflow-x-auto overflow-y-hidden rounded-2xl border border-slate-200 bg-gradient-to-br from-slate-50 via-white to-slate-100"
        style={{ height: scene.height }}
      >
        <div
          className="relative h-full"
          style={{
            width: scene.width,
          }}
        >
          {/* легкая «пыль/искры» без новогодней темы */}
          <div className="pointer-events-none absolute inset-0 opacity-50">
            <div className="absolute left-10 top-10 h-1.5 w-1.5 rounded-full bg-slate-300 blur-[0.2px]" />
            <div className="absolute left-40 top-32 h-1 w-1 rounded-full bg-slate-300 blur-[0.2px]" />
            <div className="absolute left-80 top-20 h-1 w-1 rounded-full bg-slate-300 blur-[0.2px]" />
            <div className="absolute left-[60%] top-14 h-1.5 w-1.5 rounded-full bg-slate-300 blur-[0.2px]" />
            <div className="absolute left-[75%] top-40 h-1 w-1 rounded-full bg-slate-300 blur-[0.2px]" />
          </div>

          {items.length === 0 && !loading ? (
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="rounded-xl border border-dashed border-slate-300 bg-white/70 p-6 text-sm text-slate-700">
                Пока нет опубликованных отзывов.
              </div>
            </div>
          ) : null}

          {scene.positioned.map(({ r, x, y, rot, w }) => (
            <button
              key={r.id}
              type="button"
              onClick={() => setSelected(r)}
              className="absolute rounded-2xl border border-slate-200 bg-white p-4 text-left shadow-sm transition hover:-translate-y-0.5 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-slate-400"
              style={{
                width: w,
                transform: `translate(${x}px, ${y}px) rotate(${rot}deg)`,
              }}
              aria-label="Открыть отзыв"
            >
              <div className="flex items-center justify-between gap-2">
                <div className="truncate text-sm font-medium">{r.author_name || "Анонимно"}</div>
                <div className="shrink-0 text-[11px] text-slate-500">{formatDate(r.created_at)}</div>
              </div>
              <p className="mt-2 line-clamp-4 whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{r.text}</p>
              {(r.doctor_name || r.department) ? (
                <div className="mt-3 flex flex-wrap gap-2 text-[11px] text-slate-600">
                  {r.doctor_name ? <span className="rounded-full bg-slate-100 px-2 py-1">Врач: {r.doctor_name}</span> : null}
                  {r.department ? (
                    <span className="rounded-full bg-slate-100 px-2 py-1">Отделение: {r.department}</span>
                  ) : null}
                </div>
              ) : null}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-6 flex items-center justify-between">
        <button
          type="button"
          className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-60"
          onClick={() => {
            scrollRef.current?.scrollTo({ left: 0, behavior: "smooth" });
            void load(1, true);
          }}
          disabled={loading}
        >
          Обновить
        </button>

        <button
          type="button"
          className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-60"
          onClick={() => void load(page + 1, false)}
          disabled={loading || !canLoadMore}
        >
          {loading ? "Загрузка…" : canLoadMore ? "Загрузить ещё" : "Больше нет"}
        </button>
      </div>

      {selected ? (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget) setSelected(null);
          }}
          role="dialog"
          aria-modal="true"
          aria-label="Просмотр отзыва"
        >
          <div className="w-full max-w-2xl rounded-2xl bg-white p-6 shadow-xl">
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="text-lg font-semibold">{selected.author_name || "Анонимно"}</div>
                <div className="mt-1 text-sm text-slate-500">{formatDate(selected.created_at)}</div>
              </div>
              <button
                type="button"
                className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm hover:bg-slate-50"
                onClick={() => setSelected(null)}
              >
                Закрыть
              </button>
            </div>

            <p className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-slate-800">{selected.text}</p>

            {(selected.doctor_name || selected.department) ? (
              <div className="mt-4 flex flex-wrap gap-2 text-xs text-slate-700">
                {selected.doctor_name ? (
                  <span className="rounded-full bg-slate-100 px-3 py-1">Врач: {selected.doctor_name}</span>
                ) : null}
                {selected.department ? (
                  <span className="rounded-full bg-slate-100 px-3 py-1">Отделение: {selected.department}</span>
                ) : null}
              </div>
            ) : null}
          </div>
        </div>
      ) : null}
    </section>
  );
}

