export type RequirementDefinition = {
  field_key: string;
  display_label: string;
  data_type: string;
  allowed_operators: string[];
  allowed_values: unknown[];
  units: string | null;
  is_required: boolean;
  sort_order: number;
};

export type RequirementSchema = {
  category_slug: string;
  version: number;
  display_name: string;
  definitions: RequirementDefinition[];
};

export type WantCreateResult = {
  id: string;
  slug: string;
  status: string;
  title: string;
};

export type WantSummary = {
  id: string;
  category_slug: string;
  status: string;
  visibility: string;
  slug: string;
  title: string;
  budget_max: string | null;
  currency: string;
  location_label: string | null;
  urgency: string;
  created_at: string;
};

export type WantRequirement = {
  id: string;
  field_key: string;
  operator: string;
  desired_value: { value: unknown };
  importance: string;
  weight: string | null;
  flexibility: string | null;
  verification_status: string;
  evidence: Record<string, unknown>;
};

export type WantRead = WantSummary & {
  creator_account_id: string | null;
  category_id: string;
  requirement_schema_id: string;
  want_type: string;
  description: string;
  original_request: string;
  success_criteria: string | null;
  budget_min: string | null;
  purchase_readiness: string;
  seeker_verification_status: string;
  search_radius_miles: number | null;
  remote_allowed: boolean;
  shipping_allowed: boolean;
  deadline: string | null;
  updated_at: string;
  published_at: string | null;
  requirements: WantRequirement[];
};

export type WantActivityEvent = {
  id: string;
  event_type: string;
  summary: string;
  event_data: Record<string, unknown>;
  created_at: string;
};

export type DiscoveryWant = WantSummary & {
  follower_count: number;
  save_count: number;
  latest_activity_at: string | null;
};

export type WantPage = {
  want: WantRead;
  follower_count: number;
  save_count: number;
  activity: WantActivityEvent[];
  is_public_page: boolean;
};

export type WantInteraction = {
  want_id: string;
  client_reference: string;
  is_following: boolean;
  is_saved: boolean;
  follower_count: number;
  save_count: number;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getRecentWants(): Promise<WantSummary[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/wants`, { cache: "no-store" });
    if (!response.ok) {
      return [];
    }
    return (await response.json()) as WantSummary[];
  } catch {
    return [];
  }
}

export async function getDiscoveryWants({
  categorySlug,
  q,
  limit = 25
}: {
  categorySlug?: string;
  q?: string;
  limit?: number;
} = {}): Promise<DiscoveryWant[]> {
  try {
    const params = new URLSearchParams({ limit: String(limit) });
    if (categorySlug) {
      params.set("category_slug", categorySlug);
    }
    if (q) {
      params.set("q", q);
    }
    const response = await fetch(`${API_BASE_URL}/api/v1/wants/discovery?${params}`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return [];
    }
    return (await response.json()) as DiscoveryWant[];
  } catch {
    return [];
  }
}

export async function getWantPage(
  identifier: string,
  {
    publicOnly = false
  }: {
    publicOnly?: boolean;
  } = {}
): Promise<WantPage | null> {
  try {
    const params = new URLSearchParams();
    if (publicOnly) {
      params.set("public_only", "true");
    }
    const query = params.toString();
    const response = await fetch(
      `${API_BASE_URL}/api/v1/wants/${encodeURIComponent(identifier)}/page${query ? `?${query}` : ""}`,
      { cache: "no-store" }
    );
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as WantPage;
  } catch {
    return null;
  }
}
