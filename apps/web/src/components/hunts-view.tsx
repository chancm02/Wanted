import { ArrowRight, Crosshair, Gauge, UsersRound } from "lucide-react";
import Link from "next/link";
import type { HuntSummary } from "@/lib/hunts";

type HuntsViewProps = {
  hunts: HuntSummary[];
};

export function HuntsView({ hunts }: Readonly<HuntsViewProps>) {
  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Hunts</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Finder workspace</h1>
        </div>
        <Link
          href="/app/discover"
          className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md border border-line bg-white px-5 py-3 text-sm font-semibold text-ink transition hover:border-signal hover:text-signal"
        >
          Discover
          <ArrowRight aria-hidden="true" size={18} />
        </Link>
      </div>

      {hunts.length > 0 ? (
        <section className="grid gap-4 lg:grid-cols-2">
          {hunts.map((summary) => (
            <article key={summary.hunt.id} className="rounded-lg border border-line bg-white p-5">
              <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                <span>{summary.want.category_slug.replaceAll("-", " ")}</span>
                <span>{summary.hunt.coverage_status}</span>
                <span>{summary.hunt.status}</span>
              </div>
              <h2 className="mt-3 text-xl font-semibold text-ink">
                <Link
                  href={`/app/hunts/${summary.want.slug}`}
                  className="transition hover:text-signal"
                >
                  {summary.want.title}
                </Link>
              </h2>
              <div className="mt-4 grid gap-3 text-sm text-neutral-700 sm:grid-cols-3">
                <span className="inline-flex items-center gap-2">
                  <UsersRound aria-hidden="true" className="text-signal" size={16} />
                  {summary.participant_count} finders
                </span>
                <span className="inline-flex items-center gap-2">
                  <Crosshair aria-hidden="true" className="text-signal" size={16} />
                  {summary.match_count} matches
                </span>
                <span className="inline-flex items-center gap-2">
                  <Gauge aria-hidden="true" className="text-signal" size={16} />
                  {summary.best_fit_score ? `${summary.best_fit_score}%` : "No score"}
                </span>
              </div>
              <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                <span className="text-sm font-semibold text-ink">
                  {formatBudget(summary.want.budget_max, summary.want.currency)}
                </span>
                <Link
                  href={`/app/hunts/${summary.want.slug}`}
                  className="inline-flex min-h-10 items-center gap-2 rounded-md bg-ink px-3 py-2 text-sm font-semibold text-white transition hover:bg-neutral-800"
                >
                  Open Hunt
                  <ArrowRight aria-hidden="true" size={16} />
                </Link>
              </div>
            </article>
          ))}
        </section>
      ) : (
        <section className="rounded-lg border border-line bg-white p-6">
          <h2 className="text-lg font-semibold text-ink">No active Hunts</h2>
          <p className="mt-2 text-sm leading-6 text-neutral-700">
            Published public Wants will become Hunts for Finders.
          </p>
        </section>
      )}
    </div>
  );
}

function formatBudget(value: string | null, currency: string) {
  if (!value) {
    return "Budget open";
  }
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(Number(value));
}
