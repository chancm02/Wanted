"use client";

import {
  BellRing,
  CheckCircle2,
  CircleDollarSign,
  ClipboardCheck,
  Loader2,
  MessageSquare,
  Scale,
  ShieldAlert,
  ShieldCheck
} from "lucide-react";
import { FormEvent, useState } from "react";
import type {
  Conversation,
  EconomicsSnapshot,
  ModerationReport,
  OperationsDashboard,
  VerificationCheck
} from "@/lib/operations";
import { BROWSER_OPERATIONS_API_BASE_URL } from "@/lib/operations";

type OperationsViewProps = {
  dashboard: OperationsDashboard;
};

export function OperationsView({ dashboard: initialDashboard }: Readonly<OperationsViewProps>) {
  const [dashboard, setDashboard] = useState(initialDashboard);
  const [pendingAction, setPendingAction] = useState<
    "conversation" | "report" | "verification" | "economics" | null
  >(null);
  const [error, setError] = useState<string | null>(null);
  const [lastConversation, setLastConversation] = useState<Conversation | null>(null);
  const [lastReport, setLastReport] = useState<ModerationReport | null>(null);
  const [lastVerification, setLastVerification] = useState<VerificationCheck | null>(null);
  const [lastSnapshot, setLastSnapshot] = useState<EconomicsSnapshot | null>(null);
  const [conversationForm, setConversationForm] = useState({
    subject: "Question about a Want",
    participant_reference: "",
    resource_type: "want",
    resource_reference: "",
    initial_message: "Can we coordinate details here?"
  });
  const [reportForm, setReportForm] = useState({
    target_type: "message",
    target_reference: "",
    reason: "spam",
    details: ""
  });
  const [verificationForm, setVerificationForm] = useState({
    subject_type: "provider",
    subject_reference: "",
    verification_type: "business_identity"
  });
  const [economicsForm, setEconomicsForm] = useState({
    variable_costs: "0.00",
    fixed_costs: "0.00",
    expected_next_month_operating_costs: "0.00"
  });

  async function openConversation(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("conversation");
    await runAction(async () => {
      const conversation = await postJson<Conversation>(
        "/api/v1/operations/conversations",
        {
          subject: conversationForm.subject,
          resource_type: conversationForm.resource_type,
          resource_reference: conversationForm.resource_reference || null,
          created_by_reference: getClientReference(),
          created_by_role: "seeker",
          participant_references: [conversationForm.participant_reference],
          initial_message: conversationForm.initial_message,
          idempotency_key: `conversation-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Conversation failed."
      );
      setLastConversation(conversation);
      await refreshDashboard();
    });
  }

  async function submitReport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("report");
    await runAction(async () => {
      const report = await postJson<ModerationReport>(
        "/api/v1/operations/moderation/reports",
        {
          reporter_reference: getClientReference(),
          reporter_role: "seeker",
          target_type: reportForm.target_type,
          target_reference: reportForm.target_reference,
          reason: reportForm.reason,
          details: reportForm.details || null,
          priority: "normal",
          queue: "marketplace",
          idempotency_key: `report-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Report failed."
      );
      setLastReport(report);
      await refreshDashboard();
    });
  }

  async function requestVerification(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("verification");
    await runAction(async () => {
      const verification = await postJson<VerificationCheck>(
        "/api/v1/operations/verification/checks",
        {
          subject_type: verificationForm.subject_type,
          subject_reference: verificationForm.subject_reference,
          verification_type: verificationForm.verification_type,
          requested_by_reference: getClientReference(),
          evidence: {},
          risk_flags: {},
          idempotency_key: `verification-${window.crypto.randomUUID()}`
        },
        "Verification failed."
      );
      setLastVerification(verification);
      await refreshDashboard();
    });
  }

  async function recordEconomicsSnapshot(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("economics");
    await runAction(async () => {
      const now = new Date();
      const periodStart = new Date(now);
      periodStart.setUTCDate(1);
      periodStart.setUTCHours(0, 0, 0, 0);
      const snapshot = await postJson<EconomicsSnapshot>(
        "/api/v1/operations/economics/snapshots",
        {
          period_start: periodStart.toISOString(),
          period_end: now.toISOString(),
          currency: "USD",
          variable_costs: economicsForm.variable_costs,
          fixed_costs: economicsForm.fixed_costs,
          expected_next_month_operating_costs: economicsForm.expected_next_month_operating_costs,
          active_seekers: 0,
          active_finders: 0,
          idempotency_key: `economics-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Economics snapshot failed."
      );
      setLastSnapshot(snapshot);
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
    const response = await fetch(`${BROWSER_OPERATIONS_API_BASE_URL}/api/v1/operations/dashboard`);
    const payload = await readJsonOrThrow<OperationsDashboard>(
      response,
      "Operations refresh failed."
    );
    setDashboard(payload);
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Operations</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Trust command center</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          {dashboard.economics.operating_target_met ? "Target met" : "Target not met"}
        </span>
      </div>

      <section className="mb-6 grid gap-4 md:grid-cols-5">
        <MetricCard
          icon={<MessageSquare aria-hidden="true" size={19} />}
          label="Conversations"
          value={String(dashboard.open_conversations)}
        />
        <MetricCard
          icon={<BellRing aria-hidden="true" size={19} />}
          label="Unread"
          value={String(dashboard.unread_notifications)}
        />
        <MetricCard
          icon={<ShieldAlert aria-hidden="true" size={19} />}
          label="Reports"
          value={String(dashboard.open_moderation_reports)}
        />
        <MetricCard
          icon={<ClipboardCheck aria-hidden="true" size={19} />}
          label="Verifications"
          value={String(dashboard.pending_verifications)}
        />
        <MetricCard
          icon={<CircleDollarSign aria-hidden="true" size={19} />}
          label="Coverage"
          value={`${dashboard.economics.operating_cost_coverage_ratio}x`}
        />
      </section>

      <section className="mb-6 grid gap-4 md:grid-cols-4">
        <EconomicsCard
          label="Revenue intent"
          value={formatMoney(
            dashboard.economics.revenue_intent_total,
            dashboard.economics.latest_snapshot?.currency ?? "USD"
          )}
        />
        <EconomicsCard
          label="MRR"
          value={formatMoney(
            dashboard.economics.monthly_recurring_revenue,
            dashboard.economics.latest_snapshot?.currency ?? "USD"
          )}
        />
        <EconomicsCard
          label="Gross profit"
          value={formatMoney(
            dashboard.economics.gross_profit,
            dashboard.economics.latest_snapshot?.currency ?? "USD"
          )}
        />
        <EconomicsCard
          label="Gross margin"
          value={`${dashboard.economics.gross_margin_percent}%`}
        />
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <section className="grid content-start gap-4">
          <ActionCard icon={<MessageSquare aria-hidden="true" size={20} />} title="Conversation">
            <form className="grid gap-4" onSubmit={openConversation}>
              <TextInput
                label="Subject"
                required
                value={conversationForm.subject}
                onChange={(value) =>
                  setConversationForm((current) => ({ ...current, subject: value }))
                }
              />
              <TextInput
                label="Participant"
                required
                value={conversationForm.participant_reference}
                onChange={(value) =>
                  setConversationForm((current) => ({
                    ...current,
                    participant_reference: value
                  }))
                }
              />
              <TextInput
                label="Resource reference"
                value={conversationForm.resource_reference}
                onChange={(value) =>
                  setConversationForm((current) => ({
                    ...current,
                    resource_reference: value
                  }))
                }
              />
              <TextArea
                label="Initial message"
                required
                value={conversationForm.initial_message}
                onChange={(value) =>
                  setConversationForm((current) => ({
                    ...current,
                    initial_message: value
                  }))
                }
              />
              <SubmitButton active={pendingAction === "conversation"} label="Open Conversation" />
            </form>
          </ActionCard>

          <ActionCard icon={<ShieldAlert aria-hidden="true" size={20} />} title="Moderation">
            <form className="grid gap-4" onSubmit={submitReport}>
              <TextInput
                label="Target type"
                required
                value={reportForm.target_type}
                onChange={(value) =>
                  setReportForm((current) => ({ ...current, target_type: value }))
                }
              />
              <TextInput
                label="Target reference"
                required
                value={reportForm.target_reference}
                onChange={(value) =>
                  setReportForm((current) => ({ ...current, target_reference: value }))
                }
              />
              <TextInput
                label="Reason"
                required
                value={reportForm.reason}
                onChange={(value) => setReportForm((current) => ({ ...current, reason: value }))}
              />
              <TextArea
                label="Details"
                value={reportForm.details}
                onChange={(value) => setReportForm((current) => ({ ...current, details: value }))}
              />
              <SubmitButton active={pendingAction === "report"} label="Submit Report" />
            </form>
          </ActionCard>

          <ActionCard icon={<ShieldCheck aria-hidden="true" size={20} />} title="Verification">
            <form className="grid gap-4" onSubmit={requestVerification}>
              <TextInput
                label="Subject type"
                required
                value={verificationForm.subject_type}
                onChange={(value) =>
                  setVerificationForm((current) => ({ ...current, subject_type: value }))
                }
              />
              <TextInput
                label="Subject reference"
                required
                value={verificationForm.subject_reference}
                onChange={(value) =>
                  setVerificationForm((current) => ({
                    ...current,
                    subject_reference: value
                  }))
                }
              />
              <TextInput
                label="Verification type"
                required
                value={verificationForm.verification_type}
                onChange={(value) =>
                  setVerificationForm((current) => ({
                    ...current,
                    verification_type: value
                  }))
                }
              />
              <SubmitButton
                active={pendingAction === "verification"}
                label="Request Verification"
              />
            </form>
          </ActionCard>

          <ActionCard icon={<Scale aria-hidden="true" size={20} />} title="Economics">
            <form className="grid gap-4" onSubmit={recordEconomicsSnapshot}>
              <TextInput
                label="Variable costs"
                required
                type="number"
                value={economicsForm.variable_costs}
                onChange={(value) =>
                  setEconomicsForm((current) => ({ ...current, variable_costs: value }))
                }
              />
              <TextInput
                label="Fixed costs"
                required
                type="number"
                value={economicsForm.fixed_costs}
                onChange={(value) =>
                  setEconomicsForm((current) => ({ ...current, fixed_costs: value }))
                }
              />
              <TextInput
                label="Next month costs"
                required
                type="number"
                value={economicsForm.expected_next_month_operating_costs}
                onChange={(value) =>
                  setEconomicsForm((current) => ({
                    ...current,
                    expected_next_month_operating_costs: value
                  }))
                }
              />
              <SubmitButton active={pendingAction === "economics"} label="Record Snapshot" />
            </form>
          </ActionCard>
        </section>

        <section className="grid content-start gap-4">
          <SummaryCard title="Recent conversations">
            {dashboard.recent_conversations.map((conversation) => (
              <RowItem
                key={conversation.id}
                title={conversation.subject}
                detail={`${conversation.status}, ${conversation.participant_references.length} participants`}
              />
            ))}
            {dashboard.recent_conversations.length === 0 ? (
              <EmptyText text="No conversations yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Trust queue">
            {dashboard.recent_moderation_reports.map((report) => (
              <RowItem
                key={report.id}
                title={`${report.reason} on ${report.target_type}`}
                detail={`${report.status}, ${report.priority}, ${report.target_reference}`}
              />
            ))}
            {dashboard.recent_disputes.map((dispute) => (
              <RowItem
                key={dispute.id}
                title={`${dispute.reason} dispute`}
                detail={`${dispute.status}, ${dispute.resource_type} ${dispute.resource_reference}`}
              />
            ))}
            {dashboard.recent_moderation_reports.length + dashboard.recent_disputes.length === 0 ? (
              <EmptyText text="No trust queue items yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Verification checks">
            {dashboard.recent_verifications.map((verification) => (
              <RowItem
                key={verification.id}
                title={`${verification.verification_type} for ${verification.subject_type}`}
                detail={`${verification.status}, ${verification.subject_reference}`}
              />
            ))}
            {dashboard.recent_verifications.length === 0 ? (
              <EmptyText text="No verification checks yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Economics snapshots">
            {dashboard.recent_economics_snapshots.map((snapshot) => (
              <RowItem
                key={snapshot.id}
                title={`${snapshot.operating_cost_coverage_ratio}x coverage`}
                detail={`${formatMoney(snapshot.gross_profit, snapshot.currency)} gross profit, ${
                  snapshot.operating_target_met ? "target met" : "target not met"
                }`}
              />
            ))}
            {dashboard.recent_economics_snapshots.length === 0 ? (
              <EmptyText text="No economics snapshots yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Notifications">
            {dashboard.recent_notifications.map((notification) => (
              <RowItem
                key={notification.id}
                title={notification.title}
                detail={`${notification.status}, ${notification.client_reference}`}
              />
            ))}
            {dashboard.recent_notifications.length === 0 ? (
              <EmptyText text="No notifications yet." />
            ) : null}
          </SummaryCard>
        </section>
      </div>

      {error ? <p className="mt-4 text-sm font-semibold text-berry">{error}</p> : null}
      {lastConversation ? (
        <ResultText
          text={`Conversation ${lastConversation.status} with ${lastConversation.participant_references.length} participants.`}
        />
      ) : null}
      {lastReport ? (
        <ResultText text={`Report ${lastReport.status} in ${lastReport.queue}.`} />
      ) : null}
      {lastVerification ? (
        <ResultText
          text={`Verification ${lastVerification.status} for ${lastVerification.subject_reference}.`}
        />
      ) : null}
      {lastSnapshot ? (
        <ResultText
          text={`Economics snapshot ${lastSnapshot.operating_cost_coverage_ratio}x coverage.`}
        />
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
      <p className="mt-3 text-2xl font-semibold text-ink">{value}</p>
    </article>
  );
}

function EconomicsCard({ label, value }: Readonly<{ label: string; value: string }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-4">
      <span className="text-sm font-semibold text-neutral-700">{label}</span>
      <p className="mt-2 text-xl font-semibold text-ink">{value}</p>
    </article>
  );
}

function RowItem({ title, detail }: Readonly<{ title: string; detail: string }>) {
  return (
    <div className="rounded-md border border-line p-4">
      <div className="flex items-start gap-2">
        <CheckCircle2 aria-hidden="true" className="mt-0.5 text-signal" size={16} />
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

function TextArea({
  label,
  value,
  onChange,
  required = false
}: Readonly<{
  label: string;
  value: string;
  onChange: (value: string) => void;
  required?: boolean;
}>) {
  return (
    <label className="grid gap-2 text-sm font-semibold text-ink">
      {label}
      <textarea
        className="min-h-24 rounded-md border border-line px-3 py-2 text-sm font-normal"
        required={required}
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
  const response = await fetch(`${BROWSER_OPERATIONS_API_BASE_URL}${path}`, {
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

function formatMoney(value: string, currency: string) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(Number(value));
}
