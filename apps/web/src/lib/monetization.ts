import type { WantSummary } from "@/lib/wants";

export type PricingPackage = {
  product_type: string;
  package: string;
  label: string;
  price: string;
  currency: string;
  duration_days: number;
  disclosure_label: string;
  integrity_policy: Record<string, unknown>;
};

export type FeaturedWantPlacement = {
  id: string;
  want_id: string;
  client_reference: string;
  package: string;
  status: string;
  price: string;
  currency: string;
  checkout_status: string;
  idempotency_key: string;
  disclosure_label: string;
  integrity_policy: Record<string, unknown>;
  metadata: Record<string, unknown>;
  starts_at: string | null;
  ends_at: string | null;
  created_at: string;
  updated_at: string;
};

export type PriorityHuntPlacement = {
  id: string;
  hunt_id: string;
  want_id: string;
  client_reference: string;
  package: string;
  priority_level: string;
  status: string;
  price: string;
  currency: string;
  checkout_status: string;
  idempotency_key: string;
  disclosure_label: string;
  integrity_policy: Record<string, unknown>;
  metadata: Record<string, unknown>;
  starts_at: string | null;
  ends_at: string | null;
  created_at: string;
  updated_at: string;
};

export type PromotedOfferPlacement = {
  id: string;
  offer_id: string;
  provider_id: string;
  want_id: string;
  client_reference: string;
  package: string;
  status: string;
  price: string;
  currency: string;
  checkout_status: string;
  idempotency_key: string;
  disclosure_label: string;
  integrity_policy: Record<string, unknown>;
  metadata: Record<string, unknown>;
  starts_at: string | null;
  ends_at: string | null;
  created_at: string;
  updated_at: string;
};

export type FinderProSubscription = {
  id: string;
  client_reference: string;
  tier: string;
  status: string;
  monthly_price: string;
  currency: string;
  billing_interval: string;
  checkout_status: string;
  entitlements: Record<string, unknown>;
  idempotency_key: string;
  current_period_start: string | null;
  current_period_end: string | null;
  created_at: string;
  updated_at: string;
};

export type ReferralCode = {
  id: string;
  owner_client_reference: string;
  owner_role: string;
  code: string;
  status: string;
  reward_type: string;
  reward_amount: string;
  currency: string;
  usage_count: number;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type ReferralAttribution = {
  id: string;
  referral_code_id: string;
  referred_client_reference: string;
  referred_role: string;
  status: string;
  reward_status: string;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type SponsoredHuntPlacement = {
  id: string;
  hunt_id: string;
  want_id: string;
  sponsor_reference: string;
  sponsor_name: string;
  package: string;
  status: string;
  price: string;
  currency: string;
  checkout_status: string;
  idempotency_key: string;
  disclosure_label: string;
  integrity_policy: Record<string, unknown>;
  metadata: Record<string, unknown>;
  starts_at: string | null;
  ends_at: string | null;
  created_at: string;
  updated_at: string;
};

export type FeaturedWantSummary = {
  placement: FeaturedWantPlacement;
  want: WantSummary;
};

export type MonetizationDashboard = {
  revenue_intent_total: string;
  currency: string;
  active_featured_wants: number;
  active_priority_hunts: number;
  active_promoted_offers: number;
  active_sponsored_hunts: number;
  finder_pro_subscriptions: number;
  active_referral_codes: number;
  referral_attributions: number;
  recent_featured_wants: FeaturedWantSummary[];
  recent_priority_hunts: PriorityHuntPlacement[];
  recent_promoted_offers: PromotedOfferPlacement[];
  recent_sponsored_hunts: SponsoredHuntPlacement[];
  recent_referral_codes: ReferralCode[];
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_MONETIZATION_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getMonetizationDashboard(): Promise<MonetizationDashboard> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/monetization/dashboard`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return makeEmptyMonetizationDashboard();
    }
    return (await response.json()) as MonetizationDashboard;
  } catch {
    return makeEmptyMonetizationDashboard();
  }
}

export async function getPricingPackages(): Promise<PricingPackage[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/monetization/pricing`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return [];
    }
    return (await response.json()) as PricingPackage[];
  } catch {
    return [];
  }
}

export function makeEmptyMonetizationDashboard(): MonetizationDashboard {
  return {
    revenue_intent_total: "0.00",
    currency: "USD",
    active_featured_wants: 0,
    active_priority_hunts: 0,
    active_promoted_offers: 0,
    active_sponsored_hunts: 0,
    finder_pro_subscriptions: 0,
    active_referral_codes: 0,
    referral_attributions: 0,
    recent_featured_wants: [],
    recent_priority_hunts: [],
    recent_promoted_offers: [],
    recent_sponsored_hunts: [],
    recent_referral_codes: []
  };
}
