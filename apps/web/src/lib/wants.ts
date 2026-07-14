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

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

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
