import { ReviewForm } from "@/components/ReviewForm";
import { ReviewsWall } from "@/components/ReviewsWall";

export default function HomePage() {
  return (
    <main className="space-y-8">
      <header className="rounded-2xl bg-slate-900 px-6 py-10 text-white">
        <h1 className="text-2xl font-semibold sm:text-3xl">Стена благодарности — ФМБА ПОМЦ</h1>
        <p className="mt-3 max-w-2xl text-sm text-slate-200">
          Здесь можно оставить слова благодарности врачам и отделениям. После модерации отзыв появится на стене.
        </p>
      </header>

      <ReviewsWall />
      <ReviewForm />

      <footer className="pt-2 text-center text-xs text-slate-500">
        MVP. Поиск и фильтры не предусмотрены.
      </footer>
    </main>
  );
}

