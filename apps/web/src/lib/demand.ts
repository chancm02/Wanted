import type { WantRead, WantSummary } from "@/lib/wants";

export type DemandCluster = {
  id: string;
  category_id: string;
  parent_want_id: string;
  cluster_key: string;
  title: string;
  status: string;
  visibility: string;
  compatibility_basis: Record<string, unknown>;
  aggregate_requirements: Record<string, unknown>;
  demand_count: number;
  buying_group_status: string;
  created_at: string;
  updated_at: string;
};

export type DemandJoin = {
  id: string;
  cluster_id: string;
  want_id: string;
  client_reference: string;
  intent_type: string;
  status: string;
  compatibility_score: string;
  personalized_requirements: Record<string, unknown>;
  note: string | null;
  created_at: string;
  updated_at: string;
};

export type BuyingGroup = {
  id: string;
  cluster_id: string;
  title: string;
  status: string;
  threshold_count: number;
  current_count: number;
  deadline: string | null;
  terms_summary: string | null;
  created_at: string;
  updated_at: string;
};

export type BuyingGroupMember = {
  id: string;
  buying_group_id: string;
  demand_join_id: string;
  client_reference: string;
  status: string;
  quantity: number;
  budget_max: string | null;
  requirement_overrides: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type DerivedWant = {
  id: string;
  source_want_id: string;
  derived_want_id: string;
  cluster_id: string;
  demand_join_id: string;
  client_reference: string;
  derivation_reason: string | null;
  requirement_delta: Record<string, unknown>;
  created_at: string;
  want: WantSummary | null;
};

export type DemandClusterSummary = {
  cluster: DemandCluster;
  root_want: WantSummary;
  join_count: number;
  derived_want_count: number;
  buying_group: BuyingGroup | null;
};

export type DemandForWant = {
  cluster: DemandCluster;
  root_want: WantRead;
  join_count: number;
  derived_want_count: number;
  buying_group: BuyingGroup | null;
  recent_joins: DemandJoin[];
  derived_wants: DerivedWant[];
};

export type DemandAction = {
  cluster: DemandCluster;
  join: DemandJoin;
  derived_want: WantRead | null;
  buying_group: BuyingGroup | null;
  buying_group_member: BuyingGroupMember | null;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_DEMAND_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getDemandClusters(): Promise<DemandClusterSummary[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/demand/clusters?limit=50`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return [];
    }
    return (await response.json()) as DemandClusterSummary[];
  } catch {
    return [];
  }
}

export async function getDemandForWant(identifier: string): Promise<DemandForWant | null> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/demand/wants/${encodeURIComponent(identifier)}`,
      { cache: "no-store" }
    );
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as DemandForWant;
  } catch {
    return null;
  }
}
