"use client";

import { Bookmark, CalendarClock, Loader2, MapPin, RadioTower } from "lucide-react";
import { useState } from "react";
import { BROWSER_API_BASE_URL, type WantInteraction, type WantPage } from "@/lib/wants";

type WantPageViewProps = {
  page: WantPage;
};

export function WantPageView({ page }: Readonly<WantPageViewProps>) {
  const [interaction, setInteraction] = useState<WantInteraction | null>(null);
  const [pendingAction, setPendingAction] = useState<"follow" | "save" | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const want = page.want;
  const followerCount = interaction?.follower_count ?? page.follower_count;
  const saveCount = interaction?.save_count ?? page.save_count;
  const isFollowing = interaction?.is_following ?? false;
  const isSaved = interaction?.is_saved ?? false;
  const canInteract = want.status === "published" && want.visibility === "public";

  async function postInteraction(kind: "follow" | "save") {
    setPendingAction(kind);
    setActionError(null);

    try {
      const response = await fetch(
        `${BROWSER_API_BASE_URL}/api/v1/wants/${encodeURIComponent(want.slug)}/${kind}`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ client_reference: getClientReference() })
        }
      );

      if (!response.ok) {
        const payload = (await response.json()) as { error?: { message?: string } };
        throw new Error(payload.error?.message ?? "Action failed.");
      }

      setInteraction((await response.json()) as WantInteraction);
    } catch (error) {
      setActionError(error instanceof Error ? error.message : "Action failed.");
    } finally {
      setPendingAction(null);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="grid gap-6 lg:grid-cols-[1.25fr_0.75fr]">
        <section>
          <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
            <span>{want.category_slug.replaceAll("-", " ")}</span>
            <span>{want.status}</span>
            <span>{want.visibility}</span>
          </div>
          <h1 className="mt-3 text-4xl font-semibold leading-tight text-ink">{want.title}</h1>
          <p className="mt-4 max-w-3xl text-lg leading-8 text-neutral-700">{want.description}</p>

          <div className="mt-6 grid gap-3 sm:grid-cols-3">
            <Metric label="Budget" value={formatBudget(want.budget_max, want.currency)} />
            <Metric label="Location" value={want.location_label ?? "Flexible"} />
            <Metric label="Urgency" value={want.urgency} />
          </div>

          <section className="mt-6 rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Original request</h2>
            <p className="mt-3 text-sm leading-6 text-neutral-700">{want.original_request}</p>
          </section>

          {want.success_criteria ? (
            <section className="mt-4 rounded-lg border border-line bg-white p-5">
              <h2 className="text-lg font-semibold text-ink">Success criteria</h2>
              <p className="mt-3 text-sm leading-6 text-neutral-700">{want.success_criteria}</p>
            </section>
          ) : null}

          <section className="mt-4 rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Requirements</h2>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              {want.requirements.map((requirement) => (
                <article
                  key={requirement.id}
                  className="rounded-md border border-line bg-paper p-4"
                >
                  <p className="text-sm font-semibold text-ink">
                    {requirement.field_key.replaceAll("_", " ")}
                  </p>
                  <p className="mt-2 text-sm text-neutral-700">
                    {requirement.operator} {formatRequirementValue(requirement.desired_value.value)}
                  </p>
                  <p className="mt-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                    {requirement.importance}
                  </p>
                </article>
              ))}
            </div>
          </section>
        </section>

        <aside className="grid content-start gap-4">
          <section className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Demand signals</h2>
            <div className="mt-4 grid gap-3">
              <span className="inline-flex items-center gap-2 text-sm text-neutral-700">
                <RadioTower aria-hidden="true" className="text-signal" size={18} />
                {followerCount} following
              </span>
              <span className="inline-flex items-center gap-2 text-sm text-neutral-700">
                <Bookmark aria-hidden="true" className="text-signal" size={18} />
                {saveCount} saved
              </span>
              <span className="inline-flex items-center gap-2 text-sm text-neutral-700">
                <MapPin aria-hidden="true" className="text-signal" size={18} />
                {want.remote_allowed ? "Remote allowed" : "Local or shipped"}
              </span>
              {want.deadline ? (
                <span className="inline-flex items-center gap-2 text-sm text-neutral-700">
                  <CalendarClock aria-hidden="true" className="text-signal" size={18} />
                  {formatDate(want.deadline)}
                </span>
              ) : null}
            </div>

            {canInteract ? (
              <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-1">
                <button
                  className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-4 py-3 text-sm font-semibold text-white disabled:opacity-60"
                  disabled={pendingAction !== null}
                  type="button"
                  onClick={() => postInteraction("follow")}
                >
                  {pendingAction === "follow" ? (
                    <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                  ) : (
                    <RadioTower aria-hidden="true" size={18} />
                  )}
                  {isFollowing ? "Following" : "Follow"}
                </button>
                <button
                  className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md border border-line px-4 py-3 text-sm font-semibold text-ink disabled:opacity-60"
                  disabled={pendingAction !== null}
                  type="button"
                  onClick={() => postInteraction("save")}
                >
                  {pendingAction === "save" ? (
                    <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                  ) : (
                    <Bookmark aria-hidden="true" size={18} />
                  )}
                  {isSaved ? "Saved" : "Save"}
                </button>
              </div>
            ) : null}
            {actionError ? (
              <p className="mt-3 text-sm font-semibold text-berry">{actionError}</p>
            ) : null}
          </section>

          <section className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Activity</h2>
            <div className="mt-4 grid gap-3">
              {page.activity.map((event) => (
                <article key={event.id} className="rounded-md border border-line bg-paper p-4">
                  <p className="text-sm font-semibold text-ink">{event.summary}</p>
                  <p className="mt-1 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                    {formatDate(event.created_at)}
                  </p>
                </article>
              ))}
            </div>
          </section>
        </aside>
      </div>
    </div>
  );
}

function Metric({ label, value }: Readonly<{ label: string; value: string }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-4">
      <p className="text-xs font-semibold uppercase tracking-normal text-neutral-600">{label}</p>
      <p className="mt-2 text-lg font-semibold text-ink">{value}</p>
    </article>
  );
}

function getClientReference() {
  const key = "wanted.client_reference";
  const existing = window.localStorage.getItem(key);
  if (existing) {
    return existing;
  }
  const nextValue = `local-${window.crypto.randomUUID()}`;
  window.localStorage.setItem(key, nextValue);
  return nextValue;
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

function formatRequirementValue(value: unknown) {
  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }
  return String(value);
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric"
  }).format(new Date(value));
}
