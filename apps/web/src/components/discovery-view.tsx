import { ArrowRight, Bookmark, MapPin, RadioTower } from "lucide-react";
import Link from "next/link";
import type { Category } from "@/lib/foundation";
import type { DiscoveryWant } from "@/lib/wants";

type DiscoveryViewProps = {
  wants: DiscoveryWant[];
  categories: Category[];
};

export function DiscoveryView({ wants, categories }: Readonly<DiscoveryViewProps>) {
  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Discovery</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Active public Wants</h1>
        </div>
        <Link
          href="/app/create-want"
          className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-neutral-800"
        >
          Create Want
          <ArrowRight aria-hidden="true" size={18} />
        </Link>
      </div>

      <div className="mb-5 flex flex-wrap gap-2">
        <Link
          href="/app/discover"
          className="rounded-md border border-signal bg-white px-3 py-2 text-sm font-semibold text-signal"
        >
          All
        </Link>
        {categories.map((category) => (
          <Link
            key={category.slug}
            href={`/app/discover?category=${category.slug}`}
            className="rounded-md border border-line bg-white px-3 py-2 text-sm font-semibold text-neutral-700 transition hover:border-signal hover:text-signal"
          >
            {category.name}
          </Link>
        ))}
      </div>

      {wants.length > 0 ? (
        <section className="grid gap-4 lg:grid-cols-2">
          {wants.map((want) => (
            <article key={want.id} className="rounded-lg border border-line bg-white p-5">
              <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                <span>{want.category_slug.replaceAll("-", " ")}</span>
                <span>{want.urgency}</span>
                <span>{want.status}</span>
              </div>
              <h2 className="mt-3 text-xl font-semibold text-ink">
                <Link href={`/wants/${want.slug}`} className="transition hover:text-signal">
                  {want.title}
                </Link>
              </h2>
              <div className="mt-4 grid gap-3 text-sm text-neutral-700 sm:grid-cols-3">
                <span className="inline-flex items-center gap-2">
                  <Bookmark aria-hidden="true" className="text-signal" size={16} />
                  {want.save_count} saved
                </span>
                <span className="inline-flex items-center gap-2">
                  <RadioTower aria-hidden="true" className="text-signal" size={16} />
                  {want.follower_count} following
                </span>
                <span className="inline-flex items-center gap-2">
                  <MapPin aria-hidden="true" className="text-signal" size={16} />
                  {want.location_label ?? "Flexible"}
                </span>
              </div>
              <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                <span className="text-sm font-semibold text-ink">
                  {formatBudget(want.budget_max, want.currency)}
                </span>
                <Link
                  href={`/wants/${want.slug}`}
                  className="inline-flex min-h-10 items-center gap-2 rounded-md border border-line px-3 py-2 text-sm font-semibold text-ink transition hover:border-signal hover:text-signal"
                >
                  Open
                  <ArrowRight aria-hidden="true" size={16} />
                </Link>
              </div>
            </article>
          ))}
        </section>
      ) : (
        <section className="rounded-lg border border-line bg-white p-6">
          <h2 className="text-lg font-semibold text-ink">No public Wants yet</h2>
          <p className="mt-2 text-sm leading-6 text-neutral-700">
            Published public Wants will appear here as the demand network starts moving.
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
