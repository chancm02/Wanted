import {
  ArrowRight,
  BadgeDollarSign,
  Bell,
  Handshake,
  SearchCheck,
  ShieldCheck,
  Sparkles
} from "lucide-react";
import Link from "next/link";
import { EmptyState } from "@/components/empty-state";
import { WantedLogo } from "@/components/wanted-logo";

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
    <div className="mx-auto max-w-7xl px-5 pb-12 sm:px-8 lg:px-10">
      <section className="relative isolate min-h-[calc(100vh-116px)] overflow-hidden py-14 sm:py-16 lg:py-20">
        <div className="absolute inset-0 -z-10 rounded-[2rem] border border-line/70 bg-white/60 shadow-[0_1px_0_rgba(17,19,24,0.03)]" />
        <div className="absolute inset-0 -z-10 overflow-hidden rounded-[2rem]">
          <DemandMap />
        </div>
        <div className="relative max-w-3xl px-3 py-10 sm:px-6 lg:px-10">
          <WantedLogo href={null} size="lg" showWordmark={false} />
          <p className="mt-8 inline-flex w-fit items-center gap-2 rounded-full border border-line bg-white/80 px-3 py-2 text-sm font-semibold text-signal shadow-[0_1px_0_rgba(17,19,24,0.04)]">
            <Sparkles aria-hidden="true" size={16} />
            Human-powered reverse marketplace
          </p>
          <h1 className="mt-5 max-w-3xl text-5xl font-black leading-[0.98] text-ink sm:text-6xl lg:text-7xl">
            Wanted
          </h1>
          <p className="mt-6 max-w-2xl text-xl leading-8 text-neutral-700">
            Post what you want. People and businesses compete to make it happen.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link
              href="/app"
              className="inline-flex min-h-12 items-center justify-center gap-2 rounded-lg bg-ink px-5 py-3 text-sm font-semibold text-white shadow-brand transition hover:bg-neutral-800"
            >
              Open workspace
              <ArrowRight aria-hidden="true" size={18} />
            </Link>
            <Link
              href="/app/create-want"
              className="inline-flex min-h-12 items-center justify-center gap-2 rounded-lg border border-line bg-white/85 px-5 py-3 text-sm font-semibold text-ink transition hover:border-signal hover:text-signal"
            >
              Create a Want
              <Bell aria-hidden="true" size={18} />
            </Link>
          </div>
        </div>
      </section>

      <section className="-mt-10 grid gap-4 md:grid-cols-3">
        {roleCards.map((card) => (
          <article
            key={card.title}
            className="rounded-lg border border-line bg-white/95 p-5 shadow-panel"
          >
            <h2 className="text-base font-semibold text-ink">{card.title}</h2>
            <p className="mt-2 text-sm leading-6 text-neutral-700">{card.body}</p>
          </article>
        ))}
      </section>

      <section className="mt-8 grid gap-4 md:grid-cols-3">
        <EmptyState
          icon={<SearchCheck aria-hidden="true" size={22} />}
          title="Structured Wants"
          description="Universal demand records use category requirement schemas."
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
      </section>

      <section className="mt-8 flex items-center gap-3 rounded-lg border border-line bg-white/80 p-4 text-sm text-neutral-700">
        <ShieldCheck aria-hidden="true" className="shrink-0 text-signal" size={20} />
        <span>Trust, auditability, and marketplace integrity are built into the foundation.</span>
      </section>
    </div>
  );
}

function DemandMap() {
  return (
    <div aria-hidden="true" className="absolute inset-0">
      <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(17,19,24,0.055)_1px,transparent_1px),linear-gradient(180deg,rgba(17,19,24,0.055)_1px,transparent_1px)] bg-[size:52px_52px]" />
      <div className="absolute right-6 top-8 hidden w-[42rem] max-w-[58vw] grid-cols-2 gap-4 opacity-95 lg:grid">
        <MapCard label="Want" title="Find a restored vintage turntable" status="18 Finders" />
        <MapCard label="Offer" title="Local repair shop with warranty" status="Fit 92%" />
        <MapCard label="Demand" title="Chicago home services cluster" status="85 joined" />
        <MapCard label="Bounty" title="Hard-to-source equipment lead" status="$250" />
      </div>
      <div className="absolute bottom-10 right-10 hidden h-40 w-72 rounded-xl border border-signal/25 bg-white/30 lg:block" />
      <div className="absolute bottom-20 right-24 hidden h-20 w-48 rounded-xl border border-gold/35 bg-gold/10 lg:block" />
      <div className="absolute bottom-28 right-36 hidden size-4 rounded-sm bg-cobalt shadow-[10px_10px_0_rgba(8,118,106,0.18)] lg:block" />
    </div>
  );
}

function MapCard({
  label,
  title,
  status
}: Readonly<{ label: string; title: string; status: string }>) {
  return (
    <div className="rounded-lg border border-line bg-white/86 p-4 shadow-panel backdrop-blur">
      <div className="flex items-center justify-between gap-3">
        <span className="text-xs font-bold uppercase tracking-normal text-signal">{label}</span>
        <span className="rounded-md bg-paper px-2 py-1 text-xs font-semibold text-neutral-700">
          {status}
        </span>
      </div>
      <p className="mt-3 text-sm font-semibold leading-5 text-ink">{title}</p>
    </div>
  );
}
