import type { WantSummary } from "@/lib/wants";

export type Bounty = {
  id: string;
  want_id: string;
  sponsor_account_id: string | null;
  client_reference: string;
  idempotency_key: string;
  status: string;
  bounty_type: string;
  amount: string;
  currency: string;
  platform_fee_amount: string;
  finder_reward_amount: string;
  terms_summary: string | null;
  acceptance_criteria: Record<string, unknown>;
  funding_status: string;
  ledger_transaction_id: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
};

export type BountySummary = {
  bounty: Bounty;
  want: WantSummary;
};

export type BountyAward = {
  id: string;
  bounty_id: string;
  match_id: string | null;
  finder_client_reference: string;
  idempotency_key: string;
  status: string;
  award_amount: string;
  currency: string;
  decision_reason: string | null;
  ledger_transaction_id: string | null;
  awarded_at: string | null;
  created_at: string;
  updated_at: string;
};

export type PayoutIntent = {
  id: string;
  bounty_award_id: string | null;
  recipient_role: string;
  recipient_reference: string;
  amount: string;
  currency: string;
  status: string;
  payout_provider: string;
  external_reference: string | null;
  idempotency_key: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
};

export type BountyAwardResult = {
  bounty: Bounty;
  award: BountyAward;
  payout_intent: PayoutIntent;
};

export type OutcomeAttribution = {
  id: string;
  outcome_id: string;
  participant_role: string;
  participant_reference: string;
  attribution_type: string;
  weight: string;
  created_at: string;
};

export type OutcomeRecord = {
  id: string;
  want_id: string;
  winning_match_id: string | null;
  winning_offer_id: string | null;
  idempotency_key: string;
  status: string;
  final_price: string | null;
  currency: string;
  selected_result_type: string;
  selected_result_id: string | null;
  satisfaction_score: number | null;
  review_summary: string | null;
  fulfillment_notes: string | null;
  recorded_by_client_reference: string;
  recorded_at: string;
  created_at: string;
  updated_at: string;
  attributions: OutcomeAttribution[];
};

export type OutcomeSummary = {
  outcome: OutcomeRecord;
  want: WantSummary;
};

export type LeaderboardEntry = {
  subject_role: string;
  subject_reference: string;
  category_id: string | null;
  reputation_score: string;
  event_count: number;
  positive_events: number;
  negative_events: number;
  last_event_at: string | null;
  rank: number;
};

export type LedgerOverview = {
  account_count: number;
  entry_count: number;
  escrow_balance: string;
  payable_balance: string;
  revenue_balance: string;
  currency: string;
};

export type RewardsDashboard = {
  recent_bounties: BountySummary[];
  recent_outcomes: OutcomeSummary[];
  finder_leaderboard: LeaderboardEntry[];
  ledger: LedgerOverview;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_REWARDS_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getRewardsDashboard(): Promise<RewardsDashboard> {
  const fallback = makeEmptyDashboard();
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/rewards/dashboard`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return fallback;
    }
    return (await response.json()) as RewardsDashboard;
  } catch {
    return fallback;
  }
}

export function makeEmptyDashboard(): RewardsDashboard {
  return {
    recent_bounties: [],
    recent_outcomes: [],
    finder_leaderboard: [],
    ledger: {
      account_count: 0,
      entry_count: 0,
      escrow_balance: "0.00",
      payable_balance: "0.00",
      revenue_balance: "0.00",
      currency: "USD"
    }
  };
}
