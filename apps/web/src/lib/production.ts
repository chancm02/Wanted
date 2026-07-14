export type AnalyticsEvent = {
  id: string;
  event_name: string;
  actor_reference: string | null;
  actor_role: string | null;
  resource_type: string | null;
  resource_reference: string | null;
  source: string;
  session_reference: string | null;
  idempotency_key: string;
  properties: Record<string, unknown>;
  occurred_at: string;
  created_at: string;
};

export type BetaInvite = {
  id: string;
  email: string;
  participant_role: string;
  invite_code: string;
  status: string;
  invited_by_reference: string;
  max_uses: number;
  use_count: number;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
};

export type BetaAccessEvent = {
  id: string;
  invite_id: string | null;
  client_reference: string;
  email: string | null;
  event_type: string;
  decision: string;
  reason: string | null;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  occurred_at: string;
};

export type BackupRestoreDrill = {
  id: string;
  environment: string;
  backup_reference: string;
  status: string;
  restore_status: string;
  rpo_minutes: number;
  rto_minutes: number;
  verified_by_reference: string;
  notes: string | null;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
};

export type ObservabilitySignal = {
  id: string;
  service: string;
  signal_type: string;
  severity: string;
  status: string;
  summary: string;
  details: string | null;
  fingerprint: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  occurred_at: string;
  resolved_at: string | null;
};

export type PerformanceBudget = {
  id: string;
  surface: string;
  route: string;
  metric: string;
  budget_value: string;
  measured_value: string;
  unit: string;
  status: string;
  checked_by_reference: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  checked_at: string;
};

export type OperationalReadinessCheck = {
  id: string;
  check_area: string;
  check_name: string;
  status: string;
  severity: string;
  owner_reference: string;
  evidence: Record<string, unknown>;
  notes: string | null;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  completed_at: string | null;
  due_at: string | null;
  created_at: string;
  updated_at: string;
};

export type ProductionReadinessDashboard = {
  readiness_score: string;
  readiness_checks_total: number;
  readiness_checks_passing: number;
  beta_invites_active: number;
  beta_access_allowed: number;
  analytics_events: number;
  open_observability_signals: number;
  critical_observability_signals: number;
  performance_budgets_passing: number;
  backup_restore_drills_verified: number;
  recent_analytics_events: AnalyticsEvent[];
  recent_beta_invites: BetaInvite[];
  recent_beta_access_events: BetaAccessEvent[];
  recent_backup_restore_drills: BackupRestoreDrill[];
  recent_observability_signals: ObservabilitySignal[];
  recent_performance_budgets: PerformanceBudget[];
  recent_readiness_checks: OperationalReadinessCheck[];
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_PRODUCTION_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getProductionReadinessDashboard(): Promise<ProductionReadinessDashboard> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/production/readiness`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return makeEmptyProductionReadinessDashboard();
    }
    return (await response.json()) as ProductionReadinessDashboard;
  } catch {
    return makeEmptyProductionReadinessDashboard();
  }
}

export function makeEmptyProductionReadinessDashboard(): ProductionReadinessDashboard {
  return {
    readiness_score: "0.00",
    readiness_checks_total: 0,
    readiness_checks_passing: 0,
    beta_invites_active: 0,
    beta_access_allowed: 0,
    analytics_events: 0,
    open_observability_signals: 0,
    critical_observability_signals: 0,
    performance_budgets_passing: 0,
    backup_restore_drills_verified: 0,
    recent_analytics_events: [],
    recent_beta_invites: [],
    recent_beta_access_events: [],
    recent_backup_restore_drills: [],
    recent_observability_signals: [],
    recent_performance_budgets: [],
    recent_readiness_checks: []
  };
}
