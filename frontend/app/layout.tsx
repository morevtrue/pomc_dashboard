import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Стена благодарности — ФМБА ПОМЦ",
  description: "Поблагодарите врачей и отделения ФМБА ПОМЦ.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <body className="bg-slate-50 text-slate-900">
        <div className="mx-auto max-w-4xl px-4 py-8">{children}</div>
      </body>
    </html>
  );
}

