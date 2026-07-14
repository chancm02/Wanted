export type CategoryExpansionProposal = {
  id: string;
  category_slug: string;
  category_name: string;
  parent_category_slug: string | null;
  proposed_by_reference: string;
  status: string;
  priority: string;
  market_signal_score: string;
  expected_monthly_revenue: string;
  expected_monthly_cost: string;
  evidence: Record<string, unknown>;
  idempotency_key: string;
  created_at: string;
  updated_at: string;
};

export type DataPartner = {
  id: string;
  partner_name: string;
  partner_type: string;
  status: string;
  contact_reference: string;
  allowed_use_cases: Record<string, unknown>;
  data_scope: Record<string, unknown>;
  privacy_review_status: string;
  commercial_terms_status: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type DataImportBatch = {
  id: string;
  partner_id: string;
  source_reference: string;
  status: string;
  record_count: number;
  accepted_count: number;
  rejected_count: number;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  received_at: string;
};

export type EnterpriseAccount = {
  id: string;
  organization_name: string;
  contact_reference: string;
  tier: string;
  status: string;
  seats: number;
  monthly_price: string;
  currency: string;
  entitlements: Record<string, unknown>;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type DemandIntelligenceSnapshot = {
  id: string;
  segment: string;
  category_slug: string;
  demand_count: number;
  matched_supply_count: number;
  liquidity_score: string;
  unmet_demand_score: string;
  estimated_monthly_revenue: string;
  recommendation: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  captured_at: string;
};

export type AIProfitabilityEvaluation = {
  id: string;
  use_case: string;
  status: string;
  expected_monthly_revenue: string;
  expected_monthly_cost: string;
  gross_margin_delta: string;
  payback_days: number;
  guardrail_policy: Record<string, unknown>;
  decision: string;
  reason: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  evaluated_at: string;
};

export type ExpansionDashboard = {
  category_proposals: number;
  active_data_partners: number;
  data_import_batches: number;
  enterprise_pipeline_mrr: string;
  demand_snapshots: number;
  ai_evaluations: number;
  ai_evaluations_approved: number;
  profit_justified_ai_evaluations: number;
  recent_category_proposals: CategoryExpansionProposal[];
  recent_data_partners: DataPartner[];
  recent_data_import_batches: DataImportBatch[];
  recent_enterprise_accounts: EnterpriseAccount[];
  recent_demand_snapshots: DemandIntelligenceSnapshot[];
  recent_ai_evaluations: AIProfitabilityEvaluation[];
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_EXPANSION_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getExpansionDashboard(): Promise<ExpansionDashboard> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/expansion/dashboard`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return makeEmptyExpansionDashboard();
    }
    return (await response.json()) as ExpansionDashboard;
  } catch {
    return makeEmptyExpansionDashboard();
  }
}

export function makeEmptyExpansionDashboard(): ExpansionDashboard {
  return {
    category_proposals: 0,
    active_data_partners: 0,
    data_import_batches: 0,
    enterprise_pipeline_mrr: "0.00",
    demand_snapshots: 0,
    ai_evaluations: 0,
    ai_evaluations_approved: 0,
    profit_justified_ai_evaluations: 0,
    recent_category_proposals: [],
    recent_data_partners: [],
    recent_data_import_batches: [],
    recent_enterprise_accounts: [],
    recent_demand_snapshots: [],
    recent_ai_evaluations: []
  };
}
