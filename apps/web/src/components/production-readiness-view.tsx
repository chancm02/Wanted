"use client";

import {
  Activity,
  BarChart3,
  CheckCircle2,
  Gauge,
  HardDriveDownload,
  Loader2,
  Radar,
  ShieldCheck,
  TicketCheck
} from "lucide-react";
import { FormEvent, useState } from "react";
import type {
  AnalyticsEvent,
  BackupRestoreDrill,
  BetaInvite,
  ObservabilitySignal,
  OperationalReadinessCheck,
  PerformanceBudget,
  ProductionReadinessDashboard
} from "@/lib/production";
import { BROWSER_PRODUCTION_API_BASE_URL } from "@/lib/production";

type ProductionReadinessViewProps = {
  dashboard: ProductionReadinessDashboard;
};

export function ProductionReadinessView({
  dashboard: initialDashboard
}: Readonly<ProductionReadinessViewProps>) {
  const [dashboard, setDashboard] = useState(initialDashboard);
  const [pendingAction, setPendingAction] = useState<
    "invite" | "analytics" | "signal" | "performance" | "backup" | "check" | null
  >(null);
  const [error, setError] = useState<string | null>(null);
  const [lastInvite, setLastInvite] = useState<BetaInvite | null>(null);
  const [lastAnalytics, setLastAnalytics] = useState<AnalyticsEvent | null>(null);
  const [lastSignal, setLastSignal] = useState<ObservabilitySignal | null>(null);
  const [lastPerformance, setLastPerformance] = useState<PerformanceBudget | null>(null);
  const [lastBackup, setLastBackup] = useState<BackupRestoreDrill | null>(null);
  const [lastCheck, setLastCheck] = useState<OperationalReadinessCheck | null>(null);
  const [inviteForm, setInviteForm] = useState({
    email: "",
    participant_role: "seeker",
    invite_code: ""
  });
  const [analyticsForm, setAnalyticsForm] = useState({
    event_name: "beta_page_view",
    resource_type: "page",
    resource_reference: "/app/production"
  });
  const [signalForm, setSignalForm] = useState({
    service: "web",
    signal_type: "uptime_check",
    severity: "info",
    summary: "Production readiness signal"
  });
  const [performanceForm, setPerformanceForm] = useState({
    surface: "production readiness",
    route: "/app/production",
    metric: "build_page_ms",
    budget_value: "2500",
    measured_value: "1200",
    unit: "ms"
  });
  const [backupForm, setBackupForm] = useState({
    environment: "staging",
    backup_reference: "manual-drill",
    rpo_minutes: "60",
    rto_minutes: "240"
  });
  const [checkForm, setCheckForm] = useState({
    check_area: "security",
    check_name: "Secret scan clean",
    status: "passing",
    severity: "high"
  });

  async function createInvite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("invite");
    await runAction(async () => {
      const invite = await postJson<BetaInvite>(
        "/api/v1/production/beta/invites",
        {
          email: inviteForm.email,
          participant_role: inviteForm.participant_role,
          invite_code: inviteForm.invite_code || null,
          invited_by_reference: getClientReference(),
          max_uses: 1,
          idempotency_key: `beta-invite-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Beta invite failed."
      );
      setLastInvite(invite);
      await refreshDashboard();
    });
  }

  async function recordAnalytics(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("analytics");
    await runAction(async () => {
      const analytics = await postJson<AnalyticsEvent>(
        "/api/v1/production/analytics/events",
        {
          event_name: analyticsForm.event_name,
          actor_reference: getClientReference(),
          actor_role: "operator",
          resource_type: analyticsForm.resource_type,
          resource_reference: analyticsForm.resource_reference,
          source: "web",
          session_reference: getClientReference(),
          idempotency_key: `analytics-${window.crypto.randomUUID()}`,
          properties: {}
        },
        "Analytics event failed."
      );
      setLastAnalytics(analytics);
      await refreshDashboard();
    });
  }

  async function recordSignal(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("signal");
    await runAction(async () => {
      const signal = await postJson<ObservabilitySignal>(
        "/api/v1/production/observability/signals",
        {
          service: signalForm.service,
          signal_type: signalForm.signal_type,
          severity: signalForm.severity,
          status: "open",
          summary: signalForm.summary,
          fingerprint: `${signalForm.service}-${signalForm.signal_type}`,
          idempotency_key: `signal-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Observability signal failed."
      );
      setLastSignal(signal);
      await refreshDashboard();
    });
  }

  async function recordPerformance(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("performance");
    await runAction(async () => {
      const budget = await postJson<PerformanceBudget>(
        "/api/v1/production/performance/budgets",
        {
          surface: performanceForm.surface,
          route: performanceForm.route,
          metric: performanceForm.metric,
          budget_value: performanceForm.budget_value,
          measured_value: performanceForm.measured_value,
          unit: performanceForm.unit,
          checked_by_reference: getClientReference(),
          idempotency_key: `performance-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Performance budget failed."
      );
      setLastPerformance(budget);
      await refreshDashboard();
    });
  }

  async function recordBackup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("backup");
    await runAction(async () => {
      const drill = await postJson<BackupRestoreDrill>(
        "/api/v1/production/backup-restore-drills",
        {
          environment: backupForm.environment,
          backup_reference: backupForm.backup_reference,
          status: "verified",
          restore_status: "verified",
          rpo_minutes: Number(backupForm.rpo_minutes),
          rto_minutes: Number(backupForm.rto_minutes),
          verified_by_reference: getClientReference(),
          idempotency_key: `backup-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Backup drill failed."
      );
      setLastBackup(drill);
      await refreshDashboard();
    });
  }

  async function recordCheck(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("check");
    await runAction(async () => {
      const check = await postJson<OperationalReadinessCheck>(
        "/api/v1/production/readiness-checks",
        {
          check_area: checkForm.check_area,
          check_name: checkForm.check_name,
          status: checkForm.status,
          severity: checkForm.severity,
          owner_reference: getClientReference(),
          evidence: {},
          idempotency_key: `readiness-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Readiness check failed."
      );
      setLastCheck(check);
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
    const response = await fetch(`${BROWSER_PRODUCTION_API_BASE_URL}/api/v1/production/readiness`);
    const payload = await readJsonOrThrow<ProductionReadinessDashboard>(
      response,
      "Production readiness refresh failed."
    );
    setDashboard(payload);
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Public beta</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Production readiness</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          {dashboard.readiness_score}% ready
        </span>
      </div>

      <section className="mb-6 grid gap-4 md:grid-cols-5">
        <MetricCard
          icon={<ShieldCheck aria-hidden="true" size={19} />}
          label="Readiness"
          value={`${dashboard.readiness_score}%`}
        />
        <MetricCard
          icon={<TicketCheck aria-hidden="true" size={19} />}
          label="Beta invites"
          value={String(dashboard.beta_invites_active)}
        />
        <MetricCard
          icon={<BarChart3 aria-hidden="true" size={19} />}
          label="Events"
          value={String(dashboard.analytics_events)}
        />
        <MetricCard
          icon={<Radar aria-hidden="true" size={19} />}
          label="Open signals"
          value={String(dashboard.open_observability_signals)}
        />
        <MetricCard
          icon={<Gauge aria-hidden="true" size={19} />}
          label="Perf pass"
          value={String(dashboard.performance_budgets_passing)}
        />
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <section className="grid content-start gap-4">
          <ActionCard icon={<TicketCheck aria-hidden="true" size={20} />} title="Beta invite">
            <form className="grid gap-4" onSubmit={createInvite}>
              <TextInput
                label="Email"
                required
                type="email"
                value={inviteForm.email}
                onChange={(value) => setInviteForm((current) => ({ ...current, email: value }))}
              />
              <TextInput
                label="Role"
                required
                value={inviteForm.participant_role}
                onChange={(value) =>
                  setInviteForm((current) => ({ ...current, participant_role: value }))
                }
              />
              <TextInput
                label="Invite code"
                value={inviteForm.invite_code}
                onChange={(value) =>
                  setInviteForm((current) => ({ ...current, invite_code: value }))
                }
              />
              <SubmitButton active={pendingAction === "invite"} label="Create Invite" />
            </form>
          </ActionCard>

          <ActionCard icon={<BarChart3 aria-hidden="true" size={20} />} title="Analytics">
            <form className="grid gap-4" onSubmit={recordAnalytics}>
              <TextInput
                label="Event"
                required
                value={analyticsForm.event_name}
                onChange={(value) =>
                  setAnalyticsForm((current) => ({ ...current, event_name: value }))
                }
              />
              <TextInput
                label="Resource"
                required
                value={analyticsForm.resource_reference}
                onChange={(value) =>
                  setAnalyticsForm((current) => ({ ...current, resource_reference: value }))
                }
              />
              <SubmitButton active={pendingAction === "analytics"} label="Record Event" />
            </form>
          </ActionCard>

          <ActionCard icon={<Radar aria-hidden="true" size={20} />} title="Observability">
            <form className="grid gap-4" onSubmit={recordSignal}>
              <TextInput
                label="Service"
                required
                value={signalForm.service}
                onChange={(value) => setSignalForm((current) => ({ ...current, service: value }))}
              />
              <TextInput
                label="Signal"
                required
                value={signalForm.signal_type}
                onChange={(value) =>
                  setSignalForm((current) => ({ ...current, signal_type: value }))
                }
              />
              <TextInput
                label="Summary"
                required
                value={signalForm.summary}
                onChange={(value) => setSignalForm((current) => ({ ...current, summary: value }))}
              />
              <SubmitButton active={pendingAction === "signal"} label="Record Signal" />
            </form>
          </ActionCard>

          <ActionCard icon={<Gauge aria-hidden="true" size={20} />} title="Performance">
            <form className="grid gap-4" onSubmit={recordPerformance}>
              <TextInput
                label="Route"
                required
                value={performanceForm.route}
                onChange={(value) =>
                  setPerformanceForm((current) => ({ ...current, route: value }))
                }
              />
              <TextInput
                label="Budget"
                required
                type="number"
                value={performanceForm.budget_value}
                onChange={(value) =>
                  setPerformanceForm((current) => ({ ...current, budget_value: value }))
                }
              />
              <TextInput
                label="Measured"
                required
                type="number"
                value={performanceForm.measured_value}
                onChange={(value) =>
                  setPerformanceForm((current) => ({ ...current, measured_value: value }))
                }
              />
              <SubmitButton active={pendingAction === "performance"} label="Record Budget" />
            </form>
          </ActionCard>

          <ActionCard
            icon={<HardDriveDownload aria-hidden="true" size={20} />}
            title="Backup drill"
          >
            <form className="grid gap-4" onSubmit={recordBackup}>
              <TextInput
                label="Environment"
                required
                value={backupForm.environment}
                onChange={(value) =>
                  setBackupForm((current) => ({ ...current, environment: value }))
                }
              />
              <TextInput
                label="Backup reference"
                required
                value={backupForm.backup_reference}
                onChange={(value) =>
                  setBackupForm((current) => ({ ...current, backup_reference: value }))
                }
              />
              <SubmitButton active={pendingAction === "backup"} label="Record Drill" />
            </form>
          </ActionCard>

          <ActionCard icon={<CheckCircle2 aria-hidden="true" size={20} />} title="Readiness check">
            <form className="grid gap-4" onSubmit={recordCheck}>
              <TextInput
                label="Area"
                required
                value={checkForm.check_area}
                onChange={(value) => setCheckForm((current) => ({ ...current, check_area: value }))}
              />
              <TextInput
                label="Check"
                required
                value={checkForm.check_name}
                onChange={(value) => setCheckForm((current) => ({ ...current, check_name: value }))}
              />
              <SubmitButton active={pendingAction === "check"} label="Record Check" />
            </form>
          </ActionCard>
        </section>

        <section className="grid content-start gap-4">
          <SummaryCard title="Readiness checks">
            {dashboard.recent_readiness_checks.map((check) => (
              <RowItem
                key={check.id}
                title={`${check.check_area}: ${check.check_name}`}
                detail={`${check.status}, ${check.severity}`}
              />
            ))}
            {dashboard.recent_readiness_checks.length === 0 ? (
              <EmptyText text="No readiness checks yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Beta access">
            {dashboard.recent_beta_invites.map((invite) => (
              <RowItem
                key={invite.id}
                title={invite.email}
                detail={`${invite.status}, ${invite.invite_code}, ${invite.use_count}/${invite.max_uses}`}
              />
            ))}
            {dashboard.recent_beta_access_events.map((accessEvent) => (
              <RowItem
                key={accessEvent.id}
                title={accessEvent.client_reference}
                detail={`${accessEvent.decision}, ${accessEvent.reason ?? accessEvent.event_type}`}
              />
            ))}
            {dashboard.recent_beta_invites.length + dashboard.recent_beta_access_events.length ===
            0 ? (
              <EmptyText text="No beta access records yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Observability">
            {dashboard.recent_observability_signals.map((signal) => (
              <RowItem
                key={signal.id}
                title={`${signal.service}: ${signal.summary}`}
                detail={`${signal.severity}, ${signal.status}`}
              />
            ))}
            {dashboard.recent_observability_signals.length === 0 ? (
              <EmptyText text="No observability signals yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Performance budgets">
            {dashboard.recent_performance_budgets.map((budget) => (
              <RowItem
                key={budget.id}
                title={`${budget.route} ${budget.metric}`}
                detail={`${budget.measured_value}/${budget.budget_value} ${budget.unit}, ${budget.status}`}
              />
            ))}
            {dashboard.recent_performance_budgets.length === 0 ? (
              <EmptyText text="No performance budgets yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Backup drills">
            {dashboard.recent_backup_restore_drills.map((drill) => (
              <RowItem
                key={drill.id}
                title={`${drill.environment}: ${drill.backup_reference}`}
                detail={`${drill.restore_status}, RPO ${drill.rpo_minutes}m, RTO ${drill.rto_minutes}m`}
              />
            ))}
            {dashboard.recent_backup_restore_drills.length === 0 ? (
              <EmptyText text="No backup drills yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Analytics events">
            {dashboard.recent_analytics_events.map((event) => (
              <RowItem
                key={event.id}
                title={event.event_name}
                detail={`${event.source}, ${event.resource_reference ?? "no resource"}`}
              />
            ))}
            {dashboard.recent_analytics_events.length === 0 ? (
              <EmptyText text="No analytics events yet." />
            ) : null}
          </SummaryCard>
        </section>
      </div>

      {error ? <p className="mt-4 text-sm font-semibold text-berry">{error}</p> : null}
      {lastInvite ? <ResultText text={`Invite ${lastInvite.invite_code} active.`} /> : null}
      {lastAnalytics ? <ResultText text={`Event ${lastAnalytics.event_name} recorded.`} /> : null}
      {lastSignal ? (
        <ResultText text={`Signal ${lastSignal.status} for ${lastSignal.service}.`} />
      ) : null}
      {lastPerformance ? (
        <ResultText text={`Performance budget ${lastPerformance.status}.`} />
      ) : null}
      {lastBackup ? <ResultText text={`Backup drill ${lastBackup.restore_status}.`} /> : null}
      {lastCheck ? <ResultText text={`Readiness check ${lastCheck.status}.`} /> : null}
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

function RowItem({ title, detail }: Readonly<{ title: string; detail: string }>) {
  return (
    <div className="rounded-md border border-line p-4">
      <div className="flex items-start gap-2">
        <Activity aria-hidden="true" className="mt-0.5 text-signal" size={16} />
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
  const response = await fetch(`${BROWSER_PRODUCTION_API_BASE_URL}${path}`, {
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
