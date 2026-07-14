"use client";

import {
  BrainCircuit,
  Building2,
  DatabaseZap,
  FolderTree,
  Loader2,
  Network,
  PackageCheck,
  Radar
} from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import type {
  AIProfitabilityEvaluation,
  CategoryExpansionProposal,
  DataImportBatch,
  DataPartner,
  DemandIntelligenceSnapshot,
  EnterpriseAccount,
  ExpansionDashboard
} from "@/lib/expansion";
import { BROWSER_EXPANSION_API_BASE_URL } from "@/lib/expansion";

type ExpansionViewProps = {
  dashboard: ExpansionDashboard;
};

type PendingAction = "category" | "partner" | "import" | "enterprise" | "demand" | "ai" | null;

export function ExpansionView({ dashboard: initialDashboard }: Readonly<ExpansionViewProps>) {
  const [dashboard, setDashboard] = useState(initialDashboard);
  const [pendingAction, setPendingAction] = useState<PendingAction>(null);
  const [error, setError] = useState<string | null>(null);
  const [lastCategory, setLastCategory] = useState<CategoryExpansionProposal | null>(null);
  const [lastPartner, setLastPartner] = useState<DataPartner | null>(null);
  const [lastImport, setLastImport] = useState<DataImportBatch | null>(null);
  const [lastEnterprise, setLastEnterprise] = useState<EnterpriseAccount | null>(null);
  const [lastDemand, setLastDemand] = useState<DemandIntelligenceSnapshot | null>(null);
  const [lastAiEvaluation, setLastAiEvaluation] = useState<AIProfitabilityEvaluation | null>(null);
  const [categoryForm, setCategoryForm] = useState({
    category_slug: "home-services",
    category_name: "Home Services",
    market_signal_score: "82",
    expected_monthly_revenue: "1200",
    expected_monthly_cost: "300"
  });
  const [partnerForm, setPartnerForm] = useState({
    partner_name: "Regional supplier network",
    partner_type: "supply",
    status: "active"
  });
  const [importForm, setImportForm] = useState({
    source_reference: "partner-catalog-july",
    record_count: "120",
    accepted_count: "110"
  });
  const [enterpriseForm, setEnterpriseForm] = useState({
    organization_name: "Acme Procurement",
    tier: "enterprise",
    seats: "25",
    monthly_price: "2499"
  });
  const [demandForm, setDemandForm] = useState({
    segment: "Chicago seekers",
    category_slug: "home-services",
    demand_count: "85",
    matched_supply_count: "31",
    estimated_monthly_revenue: "4200"
  });
  const [aiForm, setAiForm] = useState({
    use_case: "Demand triage assistant",
    expected_monthly_revenue: "1800",
    expected_monthly_cost: "450",
    payback_days: "45"
  });

  const importPartnerId = useMemo(
    () => lastPartner?.id ?? dashboard.recent_data_partners[0]?.id ?? null,
    [dashboard.recent_data_partners, lastPartner]
  );

  async function createCategory(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("category");
    await runAction(async () => {
      const proposal = await postJson<CategoryExpansionProposal>(
        "/api/v1/expansion/categories/proposals",
        {
          ...categoryForm,
          parent_category_slug: null,
          proposed_by_reference: getClientReference(),
          priority: "high",
          market_signal_score: categoryForm.market_signal_score,
          expected_monthly_revenue: categoryForm.expected_monthly_revenue,
          expected_monthly_cost: categoryForm.expected_monthly_cost,
          evidence: { source: "operator", workspace: "expansion" },
          idempotency_key: `category-expansion-${window.crypto.randomUUID()}`
        },
        "Category proposal failed."
      );
      setLastCategory(proposal);
      await refreshDashboard();
    });
  }

  async function createPartner(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("partner");
    await runAction(async () => {
      const partner = await postJson<DataPartner>(
        "/api/v1/expansion/data-partners",
        {
          ...partnerForm,
          contact_reference: getClientReference(),
          allowed_use_cases: {
            demand_intelligence: true,
            supply_coverage: true
          },
          data_scope: { records: "catalog_and_availability" },
          privacy_review_status: "approved",
          commercial_terms_status: "term_sheet",
          idempotency_key: `data-partner-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Data partner failed."
      );
      setLastPartner(partner);
      await refreshDashboard();
    });
  }

  async function recordImport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("import");
    await runAction(async () => {
      if (!importPartnerId) {
        throw new Error("Create a data partner before recording an import batch.");
      }
      const batch = await postJson<DataImportBatch>(
        `/api/v1/expansion/data-partners/${importPartnerId}/imports`,
        {
          source_reference: importForm.source_reference,
          status: "processed",
          record_count: Number(importForm.record_count),
          accepted_count: Number(importForm.accepted_count),
          rejected_count: Math.max(
            Number(importForm.record_count) - Number(importForm.accepted_count),
            0
          ),
          idempotency_key: `data-import-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Data import failed."
      );
      setLastImport(batch);
      await refreshDashboard();
    });
  }

  async function createEnterprise(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("enterprise");
    await runAction(async () => {
      const account = await postJson<EnterpriseAccount>(
        "/api/v1/expansion/enterprise/accounts",
        {
          organization_name: enterpriseForm.organization_name,
          contact_reference: getClientReference(),
          tier: enterpriseForm.tier,
          status: "pipeline",
          seats: Number(enterpriseForm.seats),
          monthly_price: enterpriseForm.monthly_price,
          currency: "USD",
          entitlements: {
            category_intelligence: true,
            private_hunts: true,
            team_seats: Number(enterpriseForm.seats)
          },
          idempotency_key: `enterprise-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Enterprise account failed."
      );
      setLastEnterprise(account);
      await refreshDashboard();
    });
  }

  async function recordDemand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("demand");
    await runAction(async () => {
      const snapshot = await postJson<DemandIntelligenceSnapshot>(
        "/api/v1/expansion/demand-intelligence/snapshots",
        {
          segment: demandForm.segment,
          category_slug: demandForm.category_slug,
          demand_count: Number(demandForm.demand_count),
          matched_supply_count: Number(demandForm.matched_supply_count),
          estimated_monthly_revenue: demandForm.estimated_monthly_revenue,
          idempotency_key: `demand-intelligence-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Demand intelligence snapshot failed."
      );
      setLastDemand(snapshot);
      await refreshDashboard();
    });
  }

  async function recordAiEvaluation(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("ai");
    await runAction(async () => {
      const evaluation = await postJson<AIProfitabilityEvaluation>(
        "/api/v1/expansion/ai/evaluations",
        {
          use_case: aiForm.use_case,
          status: "evaluated",
          expected_monthly_revenue: aiForm.expected_monthly_revenue,
          expected_monthly_cost: aiForm.expected_monthly_cost,
          payback_days: Number(aiForm.payback_days),
          guardrail_policy: {
            no_runtime_enabled: true,
            human_review_required: true,
            cost_cap_required: true,
            provider_neutral: true,
            no_autonomous_outreach: true
          },
          idempotency_key: `ai-evaluation-${window.crypto.randomUUID()}`,
          metadata: { runtime_enabled: false }
        },
        "AI profitability evaluation failed."
      );
      setLastAiEvaluation(evaluation);
      await refreshDashboard();
    });
  }

  async function runAction(action: () => Promise<void>) {
    setError(null);
    try {
      await action();
    } catch (actionError) {
      setError(actionError instanceof Error ? actionError.message : "Action failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function refreshDashboard() {
    const response = await fetch(`${BROWSER_EXPANSION_API_BASE_URL}/api/v1/expansion/dashboard`);
    const payload = await readJsonOrThrow<ExpansionDashboard>(
      response,
      "Expansion dashboard refresh failed."
    );
    setDashboard(payload);
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">
            Iteration 12+
          </p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Expansion intelligence</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          {dashboard.profit_justified_ai_evaluations} profit-justified AI plans
        </span>
      </div>

      <section className="mb-6 grid gap-4 md:grid-cols-4 xl:grid-cols-6">
        <MetricCard
          icon={<FolderTree aria-hidden="true" size={19} />}
          label="Categories"
          value={String(dashboard.category_proposals)}
        />
        <MetricCard
          icon={<DatabaseZap aria-hidden="true" size={19} />}
          label="Partners"
          value={String(dashboard.active_data_partners)}
        />
        <MetricCard
          icon={<PackageCheck aria-hidden="true" size={19} />}
          label="Imports"
          value={String(dashboard.data_import_batches)}
        />
        <MetricCard
          icon={<Building2 aria-hidden="true" size={19} />}
          label="Pipeline MRR"
          value={`$${dashboard.enterprise_pipeline_mrr}`}
        />
        <MetricCard
          icon={<Radar aria-hidden="true" size={19} />}
          label="Demand"
          value={String(dashboard.demand_snapshots)}
        />
        <MetricCard
          icon={<BrainCircuit aria-hidden="true" size={19} />}
          label="AI approved"
          value={String(dashboard.ai_evaluations_approved)}
        />
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <section className="grid content-start gap-4">
          <ActionCard icon={<FolderTree aria-hidden="true" size={20} />} title="Category">
            <form className="grid gap-4" onSubmit={createCategory}>
              <TextInput
                label="Category slug"
                required
                value={categoryForm.category_slug}
                onChange={(value) =>
                  setCategoryForm((current) => ({ ...current, category_slug: value }))
                }
              />
              <TextInput
                label="Category name"
                required
                value={categoryForm.category_name}
                onChange={(value) =>
                  setCategoryForm((current) => ({ ...current, category_name: value }))
                }
              />
              <TextInput
                label="Market signal"
                required
                type="number"
                value={categoryForm.market_signal_score}
                onChange={(value) =>
                  setCategoryForm((current) => ({ ...current, market_signal_score: value }))
                }
              />
              <SubmitButton active={pendingAction === "category"} label="Propose Category" />
            </form>
          </ActionCard>

          <ActionCard icon={<DatabaseZap aria-hidden="true" size={20} />} title="Data partner">
            <form className="grid gap-4" onSubmit={createPartner}>
              <TextInput
                label="Partner name"
                required
                value={partnerForm.partner_name}
                onChange={(value) =>
                  setPartnerForm((current) => ({ ...current, partner_name: value }))
                }
              />
              <TextInput
                label="Partner type"
                required
                value={partnerForm.partner_type}
                onChange={(value) =>
                  setPartnerForm((current) => ({ ...current, partner_type: value }))
                }
              />
              <SubmitButton active={pendingAction === "partner"} label="Add Partner" />
            </form>
          </ActionCard>

          <ActionCard icon={<PackageCheck aria-hidden="true" size={20} />} title="Partner import">
            <form className="grid gap-4" onSubmit={recordImport}>
              <TextInput
                label="Source reference"
                required
                value={importForm.source_reference}
                onChange={(value) =>
                  setImportForm((current) => ({ ...current, source_reference: value }))
                }
              />
              <TextInput
                label="Records"
                required
                type="number"
                value={importForm.record_count}
                onChange={(value) =>
                  setImportForm((current) => ({ ...current, record_count: value }))
                }
              />
              <TextInput
                label="Accepted"
                required
                type="number"
                value={importForm.accepted_count}
                onChange={(value) =>
                  setImportForm((current) => ({ ...current, accepted_count: value }))
                }
              />
              <SubmitButton active={pendingAction === "import"} label="Record Import" />
            </form>
          </ActionCard>

          <ActionCard icon={<Building2 aria-hidden="true" size={20} />} title="Enterprise">
            <form className="grid gap-4" onSubmit={createEnterprise}>
              <TextInput
                label="Organization"
                required
                value={enterpriseForm.organization_name}
                onChange={(value) =>
                  setEnterpriseForm((current) => ({ ...current, organization_name: value }))
                }
              />
              <TextInput
                label="Seats"
                required
                type="number"
                value={enterpriseForm.seats}
                onChange={(value) => setEnterpriseForm((current) => ({ ...current, seats: value }))}
              />
              <TextInput
                label="Monthly price"
                required
                type="number"
                value={enterpriseForm.monthly_price}
                onChange={(value) =>
                  setEnterpriseForm((current) => ({ ...current, monthly_price: value }))
                }
              />
              <SubmitButton active={pendingAction === "enterprise"} label="Add Account" />
            </form>
          </ActionCard>

          <ActionCard icon={<Radar aria-hidden="true" size={20} />} title="Demand signal">
            <form className="grid gap-4" onSubmit={recordDemand}>
              <TextInput
                label="Segment"
                required
                value={demandForm.segment}
                onChange={(value) => setDemandForm((current) => ({ ...current, segment: value }))}
              />
              <TextInput
                label="Demand count"
                required
                type="number"
                value={demandForm.demand_count}
                onChange={(value) =>
                  setDemandForm((current) => ({ ...current, demand_count: value }))
                }
              />
              <TextInput
                label="Matched supply"
                required
                type="number"
                value={demandForm.matched_supply_count}
                onChange={(value) =>
                  setDemandForm((current) => ({ ...current, matched_supply_count: value }))
                }
              />
              <SubmitButton active={pendingAction === "demand"} label="Record Demand" />
            </form>
          </ActionCard>

          <ActionCard icon={<BrainCircuit aria-hidden="true" size={20} />} title="AI evaluation">
            <form className="grid gap-4" onSubmit={recordAiEvaluation}>
              <TextInput
                label="Use case"
                required
                value={aiForm.use_case}
                onChange={(value) => setAiForm((current) => ({ ...current, use_case: value }))}
              />
              <TextInput
                label="AI revenue"
                required
                type="number"
                value={aiForm.expected_monthly_revenue}
                onChange={(value) =>
                  setAiForm((current) => ({ ...current, expected_monthly_revenue: value }))
                }
              />
              <TextInput
                label="AI cost"
                required
                type="number"
                value={aiForm.expected_monthly_cost}
                onChange={(value) =>
                  setAiForm((current) => ({ ...current, expected_monthly_cost: value }))
                }
              />
              <TextInput
                label="Payback days"
                required
                type="number"
                value={aiForm.payback_days}
                onChange={(value) => setAiForm((current) => ({ ...current, payback_days: value }))}
              />
              <SubmitButton active={pendingAction === "ai"} label="Evaluate AI" />
            </form>
          </ActionCard>
        </section>

        <section className="grid content-start gap-4">
          <SummaryCard title="Category proposals">
            {dashboard.recent_category_proposals.map((proposal) => (
              <RowItem
                key={proposal.id}
                title={`${proposal.category_name} (${proposal.category_slug})`}
                detail={`${proposal.priority}, ${proposal.market_signal_score} signal, $${proposal.expected_monthly_revenue} MRR`}
              />
            ))}
            {dashboard.recent_category_proposals.length === 0 ? (
              <EmptyText text="No category proposals yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Data partnerships">
            {dashboard.recent_data_partners.map((partner) => (
              <RowItem
                key={partner.id}
                title={partner.partner_name}
                detail={`${partner.partner_type}, ${partner.status}, privacy ${partner.privacy_review_status}`}
              />
            ))}
            {dashboard.recent_data_import_batches.map((batch) => (
              <RowItem
                key={batch.id}
                title={batch.source_reference}
                detail={`${batch.status}, ${batch.accepted_count}/${batch.record_count} accepted`}
              />
            ))}
            {dashboard.recent_data_partners.length + dashboard.recent_data_import_batches.length ===
            0 ? (
              <EmptyText text="No partner or import records yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Enterprise accounts">
            {dashboard.recent_enterprise_accounts.map((account) => (
              <RowItem
                key={account.id}
                title={account.organization_name}
                detail={`${account.tier}, ${account.seats} seats, $${account.monthly_price} ${account.status}`}
              />
            ))}
            {dashboard.recent_enterprise_accounts.length === 0 ? (
              <EmptyText text="No enterprise accounts yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Demand intelligence">
            {dashboard.recent_demand_snapshots.map((snapshot) => (
              <RowItem
                key={snapshot.id}
                title={`${snapshot.segment}: ${snapshot.category_slug}`}
                detail={`${snapshot.unmet_demand_score}% unmet, ${snapshot.liquidity_score}% liquidity`}
              />
            ))}
            {dashboard.recent_demand_snapshots.length === 0 ? (
              <EmptyText text="No demand intelligence snapshots yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="AI profitability">
            {dashboard.recent_ai_evaluations.map((evaluation) => (
              <RowItem
                key={evaluation.id}
                title={evaluation.use_case}
                detail={`${evaluation.decision}, $${evaluation.gross_margin_delta} margin delta, ${evaluation.payback_days} day payback`}
              />
            ))}
            {dashboard.recent_ai_evaluations.length === 0 ? (
              <EmptyText text="No AI evaluations yet." />
            ) : null}
          </SummaryCard>
        </section>
      </div>

      {error ? <p className="mt-4 text-sm font-semibold text-berry">{error}</p> : null}
      {lastCategory ? (
        <ResultText text={`Category ${lastCategory.category_slug} proposed.`} />
      ) : null}
      {lastPartner ? <ResultText text={`Partner ${lastPartner.partner_name} recorded.`} /> : null}
      {lastImport ? <ResultText text={`Import ${lastImport.source_reference} processed.`} /> : null}
      {lastEnterprise ? (
        <ResultText text={`Enterprise account ${lastEnterprise.organization_name} in pipeline.`} />
      ) : null}
      {lastDemand ? (
        <ResultText text={`Demand snapshot ${lastDemand.unmet_demand_score}% unmet.`} />
      ) : null}
      {lastAiEvaluation ? (
        <ResultText text={`AI evaluation ${lastAiEvaluation.decision}.`} />
      ) : null}
    </div>
  );
}

function ActionCard({
  icon,
  title,
  children
}: Readonly<{ icon: React.ReactNode; title: string; children: React.ReactNode }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-5">
      <div className="mb-4 flex items-center gap-2 text-signal">
        {icon}
        <h2 className="text-lg font-semibold text-ink">{title}</h2>
      </div>
      {children}
    </article>
  );
}

function SummaryCard({ title, children }: Readonly<{ title: string; children: React.ReactNode }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-5">
      <h2 className="text-lg font-semibold text-ink">{title}</h2>
      <div className="mt-4 grid gap-3">{children}</div>
    </article>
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
      <p className="mt-3 break-words text-2xl font-semibold text-ink">{value}</p>
    </article>
  );
}

function RowItem({ title, detail }: Readonly<{ title: string; detail: string }>) {
  return (
    <div className="rounded-md border border-line p-4">
      <div className="flex items-start gap-2">
        <Network aria-hidden="true" className="mt-0.5 text-signal" size={16} />
        <div>
          <p className="break-words text-sm font-semibold text-ink">{title}</p>
          <p className="mt-1 break-words text-sm text-neutral-700">{detail}</p>
        </div>
      </div>
    </div>
  );
}

function TextInput({
  label,
  value,
  onChange,
  required = false,
  type = "text"
}: Readonly<{
  label: string;
  value: string;
  onChange: (value: string) => void;
  required?: boolean;
  type?: string;
}>) {
  return (
    <label className="grid gap-2 text-sm font-semibold text-ink">
      {label}
      <input
        className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
        required={required}
        step={type === "number" ? "0.01" : undefined}
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    </label>
  );
}

function SubmitButton({ active, label }: Readonly<{ active: boolean; label: string }>) {
  return (
    <button
      className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
      disabled={active}
      type="submit"
    >
      {active ? <Loader2 aria-hidden="true" className="animate-spin" size={18} /> : null}
      {label}
    </button>
  );
}

function EmptyText({ text }: Readonly<{ text: string }>) {
  return <p className="text-sm leading-6 text-neutral-700">{text}</p>;
}

function ResultText({ text }: Readonly<{ text: string }>) {
  return <p className="mt-2 text-sm font-semibold text-neutral-700">{text}</p>;
}

async function postJson<T>(
  path: string,
  body: Record<string, unknown>,
  fallback: string
): Promise<T> {
  const response = await fetch(`${BROWSER_EXPANSION_API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body)
  });
  return readJsonOrThrow<T>(response, fallback);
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
