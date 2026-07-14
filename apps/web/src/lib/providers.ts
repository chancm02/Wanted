import type { Hunt } from "@/lib/hunts";
import type { WantRequirement, WantSummary } from "@/lib/wants";

export type ProviderProfile = {
  id: string;
  account_id: string | null;
  client_reference: string;
  business_name: string;
  slug: string;
  description: string;
  website_url: string | null;
  contact_email: string | null;
  phone_label: string | null;
  status: string;
  verification_status: string;
  categories_supported: string[];
  service_areas: string[];
  response_sla_hours: number | null;
  subscription_tier: string;
  subscription_status: string;
  created_at: string;
  updated_at: string;
};

export type ProviderSubscription = {
  id: string;
  provider_id: string;
  tier: string;
  status: string;
  monthly_price: string;
  currency: string;
  billing_interval: string;
  checkout_status: string;
  external_reference: string | null;
  entitlements: Record<string, unknown>;
  current_period_start: string | null;
  current_period_end: string | null;
  created_at: string;
  updated_at: string;
};

export type OfferRequirementEvaluation = {
  id: string;
  field_key: string;
  result: string;
  explanation: string;
  desired_value: Record<string, unknown>;
  matched_value: Record<string, unknown>;
  created_at: string;
};

export type OfferSubmission = {
  id: string;
  provider_id: string;
  provider_slug: string;
  provider_name: string;
  hunt_id: string;
  want_id: string;
  title: string;
  description: string;
  price: string | null;
  currency: string;
  terms: string | null;
  timeline: string | null;
  conditions: Record<string, unknown>;
  structured_attributes: Record<string, unknown>;
  evidence: Record<string, unknown>;
  location_label: string | null;
  delivery_method: string | null;
  shipping_available: boolean;
  delivery_regions: string[];
  guarantee_summary: string | null;
  expires_at: string | null;
  verification_status: string;
  moderation_status: string;
  promotion_status: string;
  seeker_status: string;
  winner_status: string;
  fit_score: string;
  evaluation_status: string;
  created_at: string;
  updated_at: string;
  evaluations: OfferRequirementEvaluation[];
};

export type ProviderOpportunity = {
  hunt: Hunt;
  want: WantSummary;
  requirements: WantRequirement[];
  match_count: number;
  offer_count: number;
  best_offer_fit_score: string | null;
  lead_unlock_price: string;
  currency: string;
  subscription_required: boolean;
};

export type LeadUnlock = {
  id: string;
  provider_id: string;
  want_id: string;
  offer_id: string | null;
  client_reference: string;
  idempotency_key: string;
  status: string;
  access_level: string;
  price: string;
  currency: string;
  payment_status: string;
  unlock_reason: string | null;
  lead_snapshot: Record<string, unknown>;
  created_at: string;
  updated_at: string;
  fulfilled_at: string | null;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_PROVIDERS_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getProviderOpportunities(): Promise<ProviderOpportunity[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/providers/opportunities?limit=50`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return [];
    }
    return (await response.json()) as ProviderOpportunity[];
  } catch {
    return [];
  }
}
