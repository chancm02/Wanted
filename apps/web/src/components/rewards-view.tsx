"use client";

import {
  ArrowRight,
  BadgeDollarSign,
  CheckCircle2,
  Landmark,
  Loader2,
  Medal,
  Trophy
} from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import type { Bounty, BountyAwardResult, OutcomeRecord, RewardsDashboard } from "@/lib/rewards";
import { BROWSER_REWARDS_API_BASE_URL } from "@/lib/rewards";

type RewardsViewProps = {
  dashboard: RewardsDashboard;
};

type BountyFormState = {
  want_identifier: string;
  amount: string;
  currency: string;
  terms_summary: string;
};

type AwardFormState = {
  bounty_id: string;
  finder_client_reference: string;
  match_id: string;
  decision_reason: string;
};

type OutcomeFormState = {
  want_identifier: string;
  selected_result_type: "manual" | "match" | "offer";
  selected_result_id: string;
  status: "fulfilled" | "partial" | "unfulfilled";
  final_price: string;
  currency: string;
  satisfaction_score: string;
  review_summary: string;
  participant_role: string;
  participant_reference: string;
};

export function RewardsView({ dashboard: initialDashboard }: Readonly<RewardsViewProps>) {
  const [dashboard, setDashboard] = useState(initialDashboard);
  const [lastBounty, setLastBounty] = useState<Bounty | null>(null);
  const [lastAward, setLastAward] = useState<BountyAwardResult | null>(null);
  const [lastOutcome, setLastOutcome] = useState<OutcomeRecord | null>(null);
  const [pendingAction, setPendingAction] = useState<"bounty" | "award" | "outcome" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [bountyForm, setBountyForm] = useState<BountyFormState>({
    want_identifier: initialDashboard.recent_bounties[0]?.want.slug ?? "",
    amount: "",
    currency: initialDashboard.recent_bounties[0]?.bounty.currency ?? "USD",
    terms_summary: ""
  });
  const [awardForm, setAwardForm] = useState<AwardFormState>({
    bounty_id: initialDashboard.recent_bounties[0]?.bounty.id ?? "",
    finder_client_reference: "",
    match_id: "",
    decision_reason: ""
  });
  const [outcomeForm, setOutcomeForm] = useState<OutcomeFormState>({
    want_identifier: initialDashboard.recent_bounties[0]?.want.slug ?? "",
    selected_result_type: "manual",
    selected_result_id: "",
    status: "fulfilled",
    final_price: "",
    currency: initialDashboard.recent_bounties[0]?.bounty.currency ?? "USD",
    satisfaction_score: "5",
    review_summary: "",
    participant_role: "finder",
    participant_reference: ""
  });

  const totalBountyAmount = useMemo(
    () =>
      dashboard.recent_bounties.reduce(
        (total, summary) => total + Number(summary.bounty.amount),
        0
      ),
    [dashboard.recent_bounties]
  );

  async function createBounty(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!bountyForm.want_identifier.trim()) {
      setError("Want slug is required.");
      return;
    }
    setPendingAction("bounty");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_REWARDS_API_BASE_URL}/api/v1/rewards/wants/${encodeURIComponent(
          bountyForm.want_identifier.trim()
        )}/bounties`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            client_reference: getClientReference(),
            amount: bountyForm.amount,
            currency: bountyForm.currency.toUpperCase(),
            terms_summary: bountyForm.terms_summary || null,
            acceptance_criteria: {},
            idempotency_key: `bounty-${window.crypto.randomUUID()}`
          })
        }
      );
      const payload = await readJsonOrThrow<Bounty>(response, "Bounty intent failed.");
      setLastBounty(payload);
      setAwardForm((current) => ({ ...current, bounty_id: payload.id }));
      await refreshDashboard();
      setBountyForm((current) => ({ ...current, amount: "", terms_summary: "" }));
    } catch (bountyError) {
      setError(bountyError instanceof Error ? bountyError.message : "Bounty intent failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function awardBounty(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!awardForm.bounty_id.trim() || !awardForm.finder_client_reference.trim()) {
      setError("Bounty id and Finder reference are required.");
      return;
    }
    setPendingAction("award");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_REWARDS_API_BASE_URL}/api/v1/rewards/bounties/${awardForm.bounty_id.trim()}/awards`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            finder_client_reference: awardForm.finder_client_reference,
            match_id: awardForm.match_id || null,
            decision_reason: awardForm.decision_reason || null,
            payout_provider: "manual",
            idempotency_key: `award-${window.crypto.randomUUID()}`
          })
        }
      );
      const payload = await readJsonOrThrow<BountyAwardResult>(response, "Bounty award failed.");
      setLastAward(payload);
      await refreshDashboard();
      setAwardForm((current) => ({
        ...current,
        finder_client_reference: "",
        match_id: "",
        decision_reason: ""
      }));
    } catch (awardError) {
      setError(awardError instanceof Error ? awardError.message : "Bounty award failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function recordOutcome(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!outcomeForm.want_identifier.trim()) {
      setError("Want slug is required.");
      return;
    }
    setPendingAction("outcome");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_REWARDS_API_BASE_URL}/api/v1/rewards/wants/${encodeURIComponent(
          outcomeForm.want_identifier.trim()
        )}/outcomes`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            recorded_by_client_reference: getClientReference(),
            selected_result_type: outcomeForm.selected_result_type,
            selected_result_id: outcomeForm.selected_result_id || null,
            status: outcomeForm.status,
            final_price: outcomeForm.final_price || null,
            currency: outcomeForm.currency.toUpperCase(),
            satisfaction_score: outcomeForm.satisfaction_score
              ? Number(outcomeForm.satisfaction_score)
              : null,
            review_summary: outcomeForm.review_summary || null,
            fulfillment_notes: null,
            idempotency_key: `outcome-${window.crypto.randomUUID()}`,
            attributions: outcomeForm.participant_reference
              ? [
                  {
                    participant_role: outcomeForm.participant_role,
                    participant_reference: outcomeForm.participant_reference,
                    attribution_type: "supporting",
                    weight: "1.00"
                  }
                ]
              : []
          })
        }
      );
      const payload = await readJsonOrThrow<OutcomeRecord>(response, "Outcome record failed.");
      setLastOutcome(payload);
      await refreshDashboard();
      setOutcomeForm((current) => ({
        ...current,
        selected_result_id: "",
        final_price: "",
        review_summary: "",
        participant_reference: ""
      }));
    } catch (outcomeError) {
      setError(outcomeError instanceof Error ? outcomeError.message : "Outcome record failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function refreshDashboard() {
    const response = await fetch(`${BROWSER_REWARDS_API_BASE_URL}/api/v1/rewards/dashboard`);
    const payload = await readJsonOrThrow<RewardsDashboard>(response, "Rewards refresh failed.");
    setDashboard(payload);
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Rewards</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Bounties and outcomes</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          {dashboard.ledger.entry_count} ledger entries
        </span>
      </div>

      <section className="mb-6 grid gap-4 md:grid-cols-4">
        <MetricCard
          icon={<BadgeDollarSign aria-hidden="true" size={19} />}
          label="Recent bounties"
          value={formatMoney(String(totalBountyAmount), dashboard.ledger.currency)}
        />
        <MetricCard
          icon={<Landmark aria-hidden="true" size={19} />}
          label="Escrow"
          value={formatMoney(dashboard.ledger.escrow_balance, dashboard.ledger.currency)}
        />
        <MetricCard
          icon={<Trophy aria-hidden="true" size={19} />}
          label="Payable"
          value={formatMoney(dashboard.ledger.payable_balance, dashboard.ledger.currency)}
        />
        <MetricCard
          icon={<Medal aria-hidden="true" size={19} />}
          label="Leaders"
          value={String(dashboard.finder_leaderboard.length)}
        />
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <section className="grid gap-4">
          <article className="rounded-lg border border-line bg-white p-5">
            <div className="flex items-center gap-2 text-signal">
              <BadgeDollarSign aria-hidden="true" size={20} />
              <h2 className="text-lg font-semibold text-ink">Create bounty</h2>
            </div>
            <form className="mt-4 grid gap-4" onSubmit={createBounty}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Want slug
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  required
                  value={bountyForm.want_identifier}
                  onChange={(event) =>
                    setBountyForm((current) => ({
                      ...current,
                      want_identifier: event.target.value
                    }))
                  }
                />
              </label>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Amount
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    min="1"
                    required
                    step="0.01"
                    type="number"
                    value={bountyForm.amount}
                    onChange={(event) =>
                      setBountyForm((current) => ({ ...current, amount: event.target.value }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Currency
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    maxLength={3}
                    required
                    value={bountyForm.currency}
                    onChange={(event) =>
                      setBountyForm((current) => ({ ...current, currency: event.target.value }))
                    }
                  />
                </label>
              </div>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Terms
                <textarea
                  className="min-h-20 rounded-md border border-line p-3 text-sm font-normal"
                  value={bountyForm.terms_summary}
                  onChange={(event) =>
                    setBountyForm((current) => ({
                      ...current,
                      terms_summary: event.target.value
                    }))
                  }
                />
              </label>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null}
                type="submit"
              >
                {pendingAction === "bounty" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <ArrowRight aria-hidden="true" size={18} />
                )}
                Create Bounty
              </button>
            </form>
          </article>

          <article className="rounded-lg border border-line bg-white p-5">
            <div className="flex items-center gap-2 text-signal">
              <Trophy aria-hidden="true" size={20} />
              <h2 className="text-lg font-semibold text-ink">Award bounty</h2>
            </div>
            <form className="mt-4 grid gap-4" onSubmit={awardBounty}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Bounty id
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  required
                  value={awardForm.bounty_id}
                  onChange={(event) =>
                    setAwardForm((current) => ({ ...current, bounty_id: event.target.value }))
                  }
                />
              </label>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Finder reference
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    required
                    value={awardForm.finder_client_reference}
                    onChange={(event) =>
                      setAwardForm((current) => ({
                        ...current,
                        finder_client_reference: event.target.value
                      }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Match id
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={awardForm.match_id}
                    onChange={(event) =>
                      setAwardForm((current) => ({ ...current, match_id: event.target.value }))
                    }
                  />
                </label>
              </div>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Decision reason
                <textarea
                  className="min-h-20 rounded-md border border-line p-3 text-sm font-normal"
                  value={awardForm.decision_reason}
                  onChange={(event) =>
                    setAwardForm((current) => ({
                      ...current,
                      decision_reason: event.target.value
                    }))
                  }
                />
              </label>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null}
                type="submit"
              >
                {pendingAction === "award" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <Trophy aria-hidden="true" size={18} />
                )}
                Award Bounty
              </button>
            </form>
          </article>

          <article className="rounded-lg border border-line bg-white p-5">
            <div className="flex items-center gap-2 text-signal">
              <CheckCircle2 aria-hidden="true" size={20} />
              <h2 className="text-lg font-semibold text-ink">Record outcome</h2>
            </div>
            <form className="mt-4 grid gap-4" onSubmit={recordOutcome}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Want slug
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  required
                  value={outcomeForm.want_identifier}
                  onChange={(event) =>
                    setOutcomeForm((current) => ({
                      ...current,
                      want_identifier: event.target.value
                    }))
                  }
                />
              </label>
              <div className="grid gap-4 md:grid-cols-3">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Result type
                  <select
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={outcomeForm.selected_result_type}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        selected_result_type: event.target
                          .value as OutcomeFormState["selected_result_type"]
                      }))
                    }
                  >
                    <option value="manual">Manual</option>
                    <option value="match">Match</option>
                    <option value="offer">Offer</option>
                  </select>
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Result id
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={outcomeForm.selected_result_id}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        selected_result_id: event.target.value
                      }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Status
                  <select
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={outcomeForm.status}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        status: event.target.value as OutcomeFormState["status"]
                      }))
                    }
                  >
                    <option value="fulfilled">Fulfilled</option>
                    <option value="partial">Partial</option>
                    <option value="unfulfilled">Unfulfilled</option>
                  </select>
                </label>
              </div>
              <div className="grid gap-4 md:grid-cols-3">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Final price
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    min="0"
                    step="0.01"
                    type="number"
                    value={outcomeForm.final_price}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        final_price: event.target.value
                      }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Currency
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    maxLength={3}
                    value={outcomeForm.currency}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({ ...current, currency: event.target.value }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Score
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    max="5"
                    min="1"
                    type="number"
                    value={outcomeForm.satisfaction_score}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        satisfaction_score: event.target.value
                      }))
                    }
                  />
                </label>
              </div>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Participant role
                  <select
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={outcomeForm.participant_role}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        participant_role: event.target.value
                      }))
                    }
                  >
                    <option value="finder">Finder</option>
                    <option value="provider">Provider</option>
                    <option value="seeker">Seeker</option>
                  </select>
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Participant reference
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={outcomeForm.participant_reference}
                    onChange={(event) =>
                      setOutcomeForm((current) => ({
                        ...current,
                        participant_reference: event.target.value
                      }))
                    }
                  />
                </label>
              </div>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Review
                <textarea
                  className="min-h-20 rounded-md border border-line p-3 text-sm font-normal"
                  value={outcomeForm.review_summary}
                  onChange={(event) =>
                    setOutcomeForm((current) => ({
                      ...current,
                      review_summary: event.target.value
                    }))
                  }
                />
              </label>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null}
                type="submit"
              >
                {pendingAction === "outcome" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <CheckCircle2 aria-hidden="true" size={18} />
                )}
                Record Outcome
              </button>
            </form>
          </article>
        </section>

        <section className="grid gap-4 content-start">
          <article className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Recent bounties</h2>
            <div className="mt-4 grid gap-3">
              {dashboard.recent_bounties.map((summary) => (
                <article key={summary.bounty.id} className="rounded-md border border-line p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-normal text-neutral-600">
                        {summary.bounty.funding_status.replaceAll("_", " ")}
                      </p>
                      <h3 className="mt-1 text-base font-semibold text-ink">
                        {summary.want.title}
                      </h3>
                    </div>
                    <span className="text-sm font-semibold text-ink">
                      {formatMoney(summary.bounty.amount, summary.bounty.currency)}
                    </span>
                  </div>
                  <div className="mt-3 grid gap-2 text-sm text-neutral-700 sm:grid-cols-2">
                    <span>
                      Reward{" "}
                      {formatMoney(summary.bounty.finder_reward_amount, summary.bounty.currency)}
                    </span>
                    <span>
                      Fee {formatMoney(summary.bounty.platform_fee_amount, summary.bounty.currency)}
                    </span>
                    <span className="break-all sm:col-span-2">{summary.bounty.id}</span>
                  </div>
                </article>
              ))}
              {dashboard.recent_bounties.length === 0 ? (
                <p className="text-sm leading-6 text-neutral-700">
                  Bounty intents will appear after one is created for a public Want.
                </p>
              ) : null}
            </div>
          </article>

          <article className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Finder leaderboard</h2>
            <div className="mt-4 grid gap-3">
              {dashboard.finder_leaderboard.map((entry) => (
                <div
                  key={`${entry.subject_reference}-${entry.rank}`}
                  className="grid grid-cols-[auto_1fr_auto] items-center gap-3 rounded-md border border-line p-3"
                >
                  <span className="inline-flex size-9 items-center justify-center rounded-md bg-paper text-sm font-semibold text-ink">
                    {entry.rank}
                  </span>
                  <div>
                    <p className="font-semibold text-ink">{entry.subject_reference}</p>
                    <p className="text-sm text-neutral-700">{entry.event_count} events</p>
                  </div>
                  <span className="text-sm font-semibold text-signal">
                    {entry.reputation_score}
                  </span>
                </div>
              ))}
              {dashboard.finder_leaderboard.length === 0 ? (
                <p className="text-sm leading-6 text-neutral-700">
                  Finder ranking starts after bounty awards or outcomes.
                </p>
              ) : null}
            </div>
          </article>

          <article className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Recent outcomes</h2>
            <div className="mt-4 grid gap-3">
              {dashboard.recent_outcomes.map((summary) => (
                <article key={summary.outcome.id} className="rounded-md border border-line p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-normal text-neutral-600">
                        {summary.outcome.selected_result_type}
                      </p>
                      <h3 className="mt-1 text-base font-semibold text-ink">
                        {summary.want.title}
                      </h3>
                    </div>
                    <span className="text-sm font-semibold text-ink">{summary.outcome.status}</span>
                  </div>
                  <p className="mt-3 text-sm leading-6 text-neutral-700">
                    {summary.outcome.review_summary ?? "Outcome recorded without review text."}
                  </p>
                </article>
              ))}
              {dashboard.recent_outcomes.length === 0 ? (
                <p className="text-sm leading-6 text-neutral-700">
                  Completed or partial Want outcomes will appear here.
                </p>
              ) : null}
            </div>
          </article>
        </section>
      </div>

      {error ? <p className="mt-4 text-sm font-semibold text-berry">{error}</p> : null}
      {lastBounty ? (
        <p className="mt-4 text-sm font-semibold text-neutral-700">
          Bounty created for {formatMoney(lastBounty.amount, lastBounty.currency)}.
        </p>
      ) : null}
      {lastAward ? (
        <p className="mt-2 text-sm font-semibold text-neutral-700">
          Payout intent queued for{" "}
          {formatMoney(lastAward.payout_intent.amount, lastAward.payout_intent.currency)}.
        </p>
      ) : null}
      {lastOutcome ? (
        <p className="mt-2 text-sm font-semibold text-neutral-700">
          Outcome recorded with status {lastOutcome.status}.
        </p>
      ) : null}
    </div>
  );
}

function MetricCard({
  icon,
  label,
  value
}: Readonly<{ icon: React.ReactNode; label: string; value: string }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-4">
      <div className="flex items-center gap-2 text-signal">
        {icon}
        <span className="text-sm font-semibold text-neutral-700">{label}</span>
      </div>
      <p className="mt-3 text-2xl font-semibold text-ink">{value}</p>
    </article>
  );
}

async function readJsonOrThrow<T>(response: Response, fallback: string): Promise<T> {
  const payload = (await response.json()) as T & { error?: { message?: string } };
  if (!response.ok) {
    throw new Error(payload.error?.message ?? fallback);
  }
  return payload;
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

function formatMoney(value: string, currency: string) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(Number(value));
}
