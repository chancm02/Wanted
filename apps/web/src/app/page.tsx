import { ArrowRight, BadgeDollarSign, Handshake, SearchCheck, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { EmptyState } from "@/components/empty-state";

const roleCards = [
  {
    title: "Seekers",
    body: "Post structured demand, compare responses, and record outcomes."
  },
  {
    title: "Finders",
    body: "Hunt for matches, attach evidence, and build contextual reputation."
  },
  {
    title: "Providers",
    body: "Respond to real demand with offers, terms, and outcome history."
  }
];

export default function HomePage() {
  return (
    <div className="mx-auto flex min-h-[calc(100vh-72px)] max-w-7xl flex-col px-5 py-10 sm:px-8 lg:px-10">
      <section className="grid flex-1 items-center gap-10 lg:grid-cols-[1.05fr_0.95fr]">
        <div className="max-w-3xl">
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">
            Human-powered reverse marketplace
          </p>
          <h1 className="mt-4 text-5xl font-semibold leading-tight text-ink sm:text-6xl">Wanted</h1>
          <p className="mt-5 max-w-2xl text-xl leading-8 text-neutral-700">
            Post what you want. People and businesses compete to make it happen.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link
              href="/app"
              className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-neutral-800"
            >
              Open app shell
              <ArrowRight aria-hidden="true" size={18} />
            </Link>
            <Link
              href="/status"
              className="inline-flex min-h-11 items-center justify-center rounded-md border border-line px-5 py-3 text-sm font-semibold text-ink transition hover:border-signal hover:text-signal"
            >
              System status
            </Link>
          </div>
        </div>

        <div className="rounded-lg border border-line bg-white p-5 shadow-panel">
          <div className="flex items-center justify-between gap-4 border-b border-line pb-4">
            <div>
              <p className="text-sm font-semibold text-ink">Demand loop</p>
              <p className="text-sm text-neutral-600">Iteration 3 create surface</p>
            </div>
            <span className="rounded-md bg-signal px-3 py-1 text-sm font-semibold text-white">
              Ready
            </span>
          </div>
          <div className="mt-5 grid gap-3">
            <EmptyState
              icon={<SearchCheck aria-hidden="true" size={22} />}
              title="Structured Wants"
              description="Universal demand records now use category requirement schemas."
            />
            <EmptyState
              icon={<Handshake aria-hidden="true" size={22} />}
              title="Matches and Offers"
              description="Human Finders and Providers stay separate by design."
            />
            <EmptyState
              icon={<BadgeDollarSign aria-hidden="true" size={22} />}
              title="Economics"
              description="Monetization is designed around human work, not launch AI costs."
            />
          </div>
        </div>
      </section>

      <section className="mt-8 grid gap-4 md:grid-cols-3">
        {roleCards.map((card) => (
          <article key={card.title} className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-base font-semibold text-ink">{card.title}</h2>
            <p className="mt-2 text-sm leading-6 text-neutral-700">{card.body}</p>
          </article>
        ))}
      </section>

      <section className="mt-8 flex items-center gap-3 text-sm text-neutral-700">
        <ShieldCheck aria-hidden="true" className="text-signal" size={20} />
        <span>Trust, auditability, and marketplace integrity are foundation concerns.</span>
      </section>
    </div>
  );
}
