import { ArrowRight, GitBranch, ShoppingBasket, UsersRound } from "lucide-react";
import Link from "next/link";
import type { DemandClusterSummary } from "@/lib/demand";

type DemandViewProps = {
  clusters: DemandClusterSummary[];
};

export function DemandView({ clusters }: Readonly<DemandViewProps>) {
  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Demand</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Demand clusters</h1>
        </div>
        <Link
          href="/app/discover"
          className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md border border-line bg-white px-5 py-3 text-sm font-semibold text-ink transition hover:border-signal hover:text-signal"
        >
          Discover
          <ArrowRight aria-hidden="true" size={18} />
        </Link>
      </div>

      {clusters.length > 0 ? (
        <section className="grid gap-4 lg:grid-cols-2">
          {clusters.map((summary) => (
            <article
              key={summary.cluster.id}
              className="rounded-lg border border-line bg-white p-5"
            >
              <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                <span>{summary.root_want.category_slug.replaceAll("-", " ")}</span>
                <span>{summary.cluster.status}</span>
                <span>{summary.cluster.buying_group_status}</span>
              </div>
              <h2 className="mt-3 text-xl font-semibold text-ink">
                <Link
                  href={`/wants/${summary.root_want.slug}`}
                  className="transition hover:text-signal"
                >
                  {summary.root_want.title}
                </Link>
              </h2>
              <div className="mt-4 grid gap-3 text-sm text-neutral-700 sm:grid-cols-3">
                <span className="inline-flex items-center gap-2">
                  <UsersRound aria-hidden="true" className="text-signal" size={16} />
                  {summary.cluster.demand_count} demand
                </span>
                <span className="inline-flex items-center gap-2">
                  <GitBranch aria-hidden="true" className="text-signal" size={16} />
                  {summary.derived_want_count} derived
                </span>
                <span className="inline-flex items-center gap-2">
                  <ShoppingBasket aria-hidden="true" className="text-signal" size={16} />
                  {summary.buying_group ? summary.buying_group.current_count : 0} group
                </span>
              </div>
              <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                <span className="text-sm font-semibold text-ink">
                  {formatBudget(summary.root_want.budget_max, summary.root_want.currency)}
                </span>
                <Link
                  href={`/wants/${summary.root_want.slug}`}
                  className="inline-flex min-h-10 items-center gap-2 rounded-md bg-ink px-3 py-2 text-sm font-semibold text-white transition hover:bg-neutral-800"
                >
                  Open Want
                  <ArrowRight aria-hidden="true" size={16} />
                </Link>
              </div>
            </article>
          ))}
        </section>
      ) : (
        <section className="rounded-lg border border-line bg-white p-6">
          <h2 className="text-lg font-semibold text-ink">No demand clusters</h2>
          <p className="mt-2 text-sm leading-6 text-neutral-700">
            Published public Wants will start demand clusters.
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
