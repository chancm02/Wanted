export type ConversationMessage = {
  id: string;
  conversation_id: string;
  sender_reference: string;
  sender_role: string;
  message_type: string;
  body: string;
  visibility: string;
  moderation_status: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type Conversation = {
  id: string;
  subject: string;
  resource_type: string;
  resource_reference: string | null;
  created_by_reference: string;
  created_by_role: string;
  status: string;
  participant_references: string[];
  trust_state: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  last_message_at: string | null;
  created_at: string;
  updated_at: string;
  recent_messages: ConversationMessage[];
};

export type Notification = {
  id: string;
  client_reference: string;
  participant_role: string;
  channel: string;
  event_type: string;
  title: string;
  body: string;
  resource_type: string | null;
  resource_reference: string | null;
  status: string;
  idempotency_key: string;
  payload: Record<string, unknown>;
  created_at: string;
  updated_at: string;
  read_at: string | null;
};

export type ModerationReport = {
  id: string;
  reporter_reference: string;
  reporter_role: string;
  target_type: string;
  target_reference: string;
  reason: string;
  details: string | null;
  status: string;
  priority: string;
  queue: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type ModerationAction = {
  id: string;
  report_id: string | null;
  moderator_reference: string;
  action_type: string;
  target_type: string;
  target_reference: string;
  decision: string;
  notes: string | null;
  visibility: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
};

export type TrustDispute = {
  id: string;
  claimant_reference: string;
  claimant_role: string;
  counterparty_reference: string | null;
  counterparty_role: string | null;
  resource_type: string;
  resource_reference: string;
  reason: string;
  details: string | null;
  status: string;
  priority: string;
  resolution: string | null;
  outcome: string | null;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  opened_at: string;
  resolved_at: string | null;
  updated_at: string;
};

export type VerificationCheck = {
  id: string;
  subject_type: string;
  subject_reference: string;
  verification_type: string;
  requested_by_reference: string;
  status: string;
  reviewer_reference: string | null;
  evidence: Record<string, unknown>;
  risk_flags: Record<string, unknown>;
  notes: string | null;
  idempotency_key: string;
  created_at: string;
  updated_at: string;
  reviewed_at: string | null;
  expires_at: string | null;
};

export type AdminAction = {
  id: string;
  actor_reference: string;
  action_type: string;
  target_type: string;
  target_reference: string;
  reason: string;
  status: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
};

export type EconomicsSnapshot = {
  id: string;
  period_start: string;
  period_end: string;
  currency: string;
  revenue_intent: string;
  monthly_recurring_revenue: string;
  variable_costs: string;
  fixed_costs: string;
  gross_profit: string;
  gross_margin_percent: string;
  contribution_margin_percent: string;
  expected_next_month_operating_costs: string;
  operating_cost_coverage_ratio: string;
  operating_target_met: boolean;
  active_wants: number;
  fulfilled_wants: number;
  active_seekers: number;
  active_finders: number;
  active_providers: number;
  notes: string | null;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
};

export type EconomicsSummary = {
  revenue_intent_total: string;
  monthly_recurring_revenue: string;
  bounty_fee_intent_total: string;
  variable_costs: string;
  fixed_costs: string;
  gross_profit: string;
  gross_margin_percent: string;
  expected_next_month_operating_costs: string;
  operating_cost_coverage_ratio: string;
  operating_target_met: boolean;
  operating_target_ratio: string;
  latest_snapshot: EconomicsSnapshot | null;
};

export type OperationsDashboard = {
  open_conversations: number;
  unread_notifications: number;
  open_moderation_reports: number;
  open_disputes: number;
  pending_verifications: number;
  admin_actions: number;
  recent_conversations: Conversation[];
  recent_notifications: Notification[];
  recent_moderation_reports: ModerationReport[];
  recent_moderation_actions: ModerationAction[];
  recent_disputes: TrustDispute[];
  recent_verifications: VerificationCheck[];
  recent_admin_actions: AdminAction[];
  recent_economics_snapshots: EconomicsSnapshot[];
  economics: EconomicsSummary;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_OPERATIONS_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getOperationsDashboard(): Promise<OperationsDashboard> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/operations/dashboard`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return makeEmptyOperationsDashboard();
    }
    return (await response.json()) as OperationsDashboard;
  } catch {
    return makeEmptyOperationsDashboard();
  }
}

export function makeEmptyOperationsDashboard(): OperationsDashboard {
  return {
    open_conversations: 0,
    unread_notifications: 0,
    open_moderation_reports: 0,
    open_disputes: 0,
    pending_verifications: 0,
    admin_actions: 0,
    recent_conversations: [],
    recent_notifications: [],
    recent_moderation_reports: [],
    recent_moderation_actions: [],
    recent_disputes: [],
    recent_verifications: [],
    recent_admin_actions: [],
    recent_economics_snapshots: [],
    economics: {
      revenue_intent_total: "0.00",
      monthly_recurring_revenue: "0.00",
      bounty_fee_intent_total: "0.00",
      variable_costs: "0.00",
      fixed_costs: "0.00",
      gross_profit: "0.00",
      gross_margin_percent: "0.00",
      expected_next_month_operating_costs: "0.00",
      operating_cost_coverage_ratio: "0.00",
      operating_target_met: false,
      operating_target_ratio: "1.25",
      latest_snapshot: null
    }
  };
}
