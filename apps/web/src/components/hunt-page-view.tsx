"use client";

import { Crosshair, Gauge, LinkIcon, Loader2, Send, UsersRound } from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { BROWSER_HUNTS_API_BASE_URL, type HuntPage, type MatchSubmission } from "@/lib/hunts";

type HuntPageViewProps = {
  page: HuntPage;
};

type MatchFormState = {
  source_url: string;
  source_name: string;
  candidate_title: string;
  description: string;
  price: string;
  currency: string;
  location_label: string;
};

export function HuntPageView({ page }: Readonly<HuntPageViewProps>) {
  const [participantCount, setParticipantCount] = useState(page.participant_count);
  const [matchCount, setMatchCount] = useState(page.match_count);
  const [matches, setMatches] = useState(page.matches);
  const [isJoined, setIsJoined] = useState(Boolean(page.participant));
  const [pendingAction, setPendingAction] = useState<"join" | "submit" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState<MatchFormState>({
    source_url: "",
    source_name: "",
    candidate_title: "",
    description: "",
    price: "",
    currency: page.want.currency,
    location_label: page.want.location_label ?? ""
  });
  const [attributeValues, setAttributeValues] = useState<Record<string, string>>({});

  const requirementFields = useMemo(
    () => page.want.requirements.map((requirement) => requirement.field_key),
    [page.want.requirements]
  );

  async function joinHunt() {
    setPendingAction("join");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_HUNTS_API_BASE_URL}/api/v1/hunts/${encodeURIComponent(page.want.slug)}/join`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ client_reference: getClientReference() })
        }
      );
      if (!response.ok) {
        const payload = (await response.json()) as { error?: { message?: string } };
        throw new Error(payload.error?.message ?? "Could not join Hunt.");
      }
      const nextPage = (await response.json()) as HuntPage;
      setParticipantCount(nextPage.participant_count);
      setMatchCount(nextPage.match_count);
      setMatches(nextPage.matches);
      setIsJoined(Boolean(nextPage.participant));
    } catch (joinError) {
      setError(joinError instanceof Error ? joinError.message : "Could not join Hunt.");
    } finally {
      setPendingAction(null);
    }
  }

  async function submitMatch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("submit");
    setError(null);

    try {
      const response = await fetch(
        `${BROWSER_HUNTS_API_BASE_URL}/api/v1/hunts/${encodeURIComponent(page.want.slug)}/matches`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            ...form,
            source_url: form.source_url || null,
            source_name: form.source_name || null,
            price: form.price || null,
            location_label: form.location_label || null,
            client_reference: getClientReference(),
            structured_attributes: cleanAttributes(attributeValues),
            evidence: form.source_url ? { source_url: form.source_url } : {}
          })
        }
      );

      if (!response.ok) {
        const payload = (await response.json()) as { error?: { message?: string } };
        throw new Error(payload.error?.message ?? "Match could not be submitted.");
      }

      const match = (await response.json()) as MatchSubmission;
      setMatches((current) => [match, ...current.filter((item) => item.id !== match.id)]);
      setMatchCount((current) => current + 1);
      setIsJoined(true);
      setForm({
        source_url: "",
        source_name: "",
        candidate_title: "",
        description: "",
        price: "",
        currency: page.want.currency,
        location_label: page.want.location_label ?? ""
      });
      setAttributeValues({});
    } catch (submitError) {
      setError(
        submitError instanceof Error ? submitError.message : "Match could not be submitted."
      );
    } finally {
      setPendingAction(null);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <section>
          <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
            <span>{page.want.category_slug.replaceAll("-", " ")}</span>
            <span>{page.hunt.status}</span>
            <span>{page.hunt.coverage_status}</span>
          </div>
          <h1 className="mt-3 text-4xl font-semibold leading-tight text-ink">{page.want.title}</h1>
          <p className="mt-4 text-lg leading-8 text-neutral-700">{page.want.description}</p>

          <div className="mt-6 grid gap-3 sm:grid-cols-3">
            <Metric
              icon={<UsersRound aria-hidden="true" size={18} />}
              label="Finders"
              value={String(participantCount)}
            />
            <Metric
              icon={<Crosshair aria-hidden="true" size={18} />}
              label="Matches"
              value={String(matchCount)}
            />
            <Metric
              icon={<Gauge aria-hidden="true" size={18} />}
              label="Best fit"
              value={page.best_fit_score ? `${page.best_fit_score}%` : "Open"}
            />
          </div>

          <section className="mt-6 rounded-lg border border-line bg-white p-5">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <h2 className="text-lg font-semibold text-ink">Hunt participation</h2>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null || isJoined}
                type="button"
                onClick={joinHunt}
              >
                {pendingAction === "join" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <UsersRound aria-hidden="true" size={18} />
                )}
                {isJoined ? "Joined" : "Join Hunt"}
              </button>
            </div>
            {error ? <p className="mt-3 text-sm font-semibold text-berry">{error}</p> : null}
          </section>

          <section className="mt-4 rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Submitted Matches</h2>
            <div className="mt-4 grid gap-3">
              {matches.map((match) => (
                <article key={match.id} className="rounded-md border border-line bg-paper p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="text-base font-semibold text-ink">{match.candidate_title}</h3>
                    <span className="text-sm font-semibold text-signal">
                      {match.fit_score}% fit
                    </span>
                  </div>
                  <p className="mt-2 text-sm leading-6 text-neutral-700">{match.description}</p>
                  <div className="mt-3 flex flex-wrap gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                    <span>{match.duplicate_status}</span>
                    <span>{match.evaluation_status}</span>
                    <span>{formatBudget(match.price, match.currency)}</span>
                  </div>
                </article>
              ))}
              {matches.length === 0 ? (
                <p className="text-sm leading-6 text-neutral-700">No Matches submitted yet.</p>
              ) : null}
            </div>
          </section>
        </section>

        <section className="rounded-lg border border-line bg-white p-5">
          <h2 className="text-lg font-semibold text-ink">Submit Match</h2>
          <form className="mt-4 grid gap-4" onSubmit={submitMatch}>
            <label className="grid gap-2 text-sm font-semibold text-ink">
              Candidate title
              <input
                className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                required
                value={form.candidate_title}
                onChange={(event) =>
                  setForm((current) => ({ ...current, candidate_title: event.target.value }))
                }
              />
            </label>
            <label className="grid gap-2 text-sm font-semibold text-ink">
              Description
              <textarea
                className="min-h-28 rounded-md border border-line p-3 text-sm font-normal"
                required
                value={form.description}
                onChange={(event) =>
                  setForm((current) => ({ ...current, description: event.target.value }))
                }
              />
            </label>
            <div className="grid gap-4 md:grid-cols-2">
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Source URL
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  type="url"
                  value={form.source_url}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, source_url: event.target.value }))
                  }
                />
              </label>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Source name
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  value={form.source_name}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, source_name: event.target.value }))
                  }
                />
              </label>
            </div>
            <div className="grid gap-4 md:grid-cols-3">
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Price
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  min="0"
                  step="0.01"
                  type="number"
                  value={form.price}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, price: event.target.value }))
                  }
                />
              </label>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Currency
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  maxLength={3}
                  value={form.currency}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, currency: event.target.value }))
                  }
                />
              </label>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Location
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  value={form.location_label}
                  onChange={(event) =>
                    setForm((current) => ({ ...current, location_label: event.target.value }))
                  }
                />
              </label>
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              {requirementFields.map((fieldKey) => (
                <label key={fieldKey} className="grid gap-2 text-sm font-semibold text-ink">
                  {fieldKey.replaceAll("_", " ")}
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={attributeValues[fieldKey] ?? ""}
                    onChange={(event) =>
                      setAttributeValues((current) => ({
                        ...current,
                        [fieldKey]: event.target.value
                      }))
                    }
                  />
                </label>
              ))}
            </div>
            <button
              className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
              disabled={pendingAction !== null}
              type="submit"
            >
              {pendingAction === "submit" ? (
                <Loader2 aria-hidden="true" className="animate-spin" size={18} />
              ) : (
                <Send aria-hidden="true" size={18} />
              )}
              Submit Match
            </button>
            {form.source_url ? (
              <span className="inline-flex items-center gap-2 text-sm text-neutral-700">
                <LinkIcon aria-hidden="true" className="text-signal" size={16} />
                Source attached
              </span>
            ) : null}
          </form>
        </section>
      </div>
    </div>
  );
}

function Metric({
  icon,
  label,
  value
}: Readonly<{ icon: ReactNode; label: string; value: string }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-4">
      <div className="text-signal">{icon}</div>
      <p className="mt-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
        {label}
      </p>
      <p className="mt-1 text-lg font-semibold text-ink">{value}</p>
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

function cleanAttributes(attributes: Record<string, string>) {
  return Object.fromEntries(
    Object.entries(attributes).filter(([, value]) => value !== undefined && value !== "")
  );
}

function formatBudget(value: string | null, currency: string) {
  if (!value) {
    return "Price open";
  }
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(Number(value));
}
