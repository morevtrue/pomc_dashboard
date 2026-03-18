"use client";

import { useMemo, useState } from "react";
import type {
  RateLimitedResponse,
  SubmitReviewResponse,
  ValidationErrorResponse,
} from "@/lib/apiTypes";
import { formPrivacyNotice, uiCopy, type UserMessageKey } from "@/lib/uiCopy";

const TEXT_MIN = 20;
const TEXT_MAX = 800;

type SubmitState =
  | { kind: "idle" }
  | { kind: "submitting" }
  | { kind: "done"; messageKey: UserMessageKey }
  | { kind: "error"; messageKey: UserMessageKey };

export function ReviewForm() {
  const [text, setText] = useState("");
  const [authorName, setAuthorName] = useState("");
  const [doctorName, setDoctorName] = useState("");
  const [department, setDepartment] = useState("");
  const [state, setState] = useState<SubmitState>({ kind: "idle" });

  const textLen = useMemo(() => text.trim().length, [text]);
  const localValidationKey = useMemo<UserMessageKey | null>(() => {
    if (text.trim().length === 0) return null; // покажем только после submit
    if (textLen < TEXT_MIN) return "text_too_short";
    if (textLen > TEXT_MAX) return "text_too_long";
    return null;
  }, [textLen, text]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();

    const trimmed = text.trim();
    if (trimmed.length < TEXT_MIN) {
      setState({ kind: "error", messageKey: "text_too_short" });
      return;
    }
    if (trimmed.length > TEXT_MAX) {
      setState({ kind: "error", messageKey: "text_too_long" });
      return;
    }

    setState({ kind: "submitting" });

    try {
      const res = await fetch("/api/reviews", {
        method: "POST",
        headers: { "Content-Type": "application/json; charset=utf-8" },
        body: JSON.stringify({
          text: trimmed,
          author_name: authorName.trim() || undefined,
          doctor_name: doctorName.trim() || undefined,
          department: department.trim() || undefined,
        }),
      });

      if (res.status === 429) {
        const data = (await res.json()) as RateLimitedResponse;
        setState({ kind: "error", messageKey: data.user_message_key });
        return;
      }

      if (res.status === 400) {
        const data = (await res.json()) as ValidationErrorResponse;
        setState({ kind: "error", messageKey: data.fields.text });
        return;
      }

      if (!res.ok) {
        setState({ kind: "error", messageKey: "submit_failed_generic" });
        return;
      }

      const data = (await res.json()) as SubmitReviewResponse;
      setState({ kind: "done", messageKey: data.user_message_key });
      setText("");
      setAuthorName("");
      setDoctorName("");
      setDepartment("");
    } catch {
      setState({ kind: "error", messageKey: "submit_failed_generic" });
    }
  }

  const banner =
    state.kind === "done" || state.kind === "error" ? uiCopy[state.messageKey] : null;

  return (
    <section className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <h2 className="text-xl font-semibold">Оставить благодарность</h2>
      <p className="mt-2 text-sm text-slate-600">{formPrivacyNotice}</p>

      {banner ? (
        <div
          className={[
            "mt-4 rounded-xl p-4 text-sm",
            state.kind === "done"
              ? "bg-emerald-50 text-emerald-900 ring-1 ring-emerald-200"
              : "bg-amber-50 text-amber-900 ring-1 ring-amber-200",
          ].join(" ")}
        >
          {banner}
        </div>
      ) : null}

      <form onSubmit={onSubmit} className="mt-4 space-y-4">
        <div>
          <label className="text-sm font-medium">Текст отзыва *</label>
          <textarea
            className="mt-2 w-full rounded-xl border border-slate-300 bg-white p-3 text-sm outline-none focus:border-slate-500"
            rows={6}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Напишите благодарность…"
            maxLength={TEXT_MAX + 50}
          />
          <div className="mt-2 flex items-center justify-between text-xs text-slate-500">
            <span>
              {localValidationKey ? uiCopy[localValidationKey] : "\u00A0"}
            </span>
            <span>
              {textLen}/{TEXT_MAX}
            </span>
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium">Ваше имя (опционально)</label>
            <input
              className="mt-2 w-full rounded-xl border border-slate-300 bg-white p-3 text-sm outline-none focus:border-slate-500"
              value={authorName}
              onChange={(e) => setAuthorName(e.target.value)}
              placeholder="Анонимно"
            />
          </div>
          <div>
            <label className="text-sm font-medium">Врач (опционально)</label>
            <input
              className="mt-2 w-full rounded-xl border border-slate-300 bg-white p-3 text-sm outline-none focus:border-slate-500"
              value={doctorName}
              onChange={(e) => setDoctorName(e.target.value)}
              placeholder="Иванов И.И."
            />
          </div>
          <div className="sm:col-span-2">
            <label className="text-sm font-medium">Отделение (опционально)</label>
            <input
              className="mt-2 w-full rounded-xl border border-slate-300 bg-white p-3 text-sm outline-none focus:border-slate-500"
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              placeholder="Терапия"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={state.kind === "submitting"}
          className="inline-flex items-center justify-center rounded-xl bg-slate-900 px-4 py-3 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-60"
        >
          {state.kind === "submitting" ? "Отправляем…" : "Отправить"}
        </button>
      </form>
    </section>
  );
}

