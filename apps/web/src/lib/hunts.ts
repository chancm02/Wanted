import type { WantRead, WantSummary } from "@/lib/wants";

export type Hunt = {
  id: string;
  want_id: string;
  status: string;
  visibility: string;
  coverage_status: string;
  coverage_summary: Record<string, unknown>;
  finder_slots: number | null;
  deadline: string | null;
  created_at: string;
  updated_at: string;
};

export type HuntParticipant = {
  id: string;
  hunt_id: string;
  client_reference: string;
  participant_role: string;
  status: string;
  joined_at: string;
  last_activity_at: string;
};

export type MatchRequirementEvaluation = {
  id: string;
  field_key: string;
  result: string;
  explanation: string;
  desired_value: Record<string, unknown>;
  matched_value: Record<string, unknown>;
  created_at: string;
};

export type MatchSubmission = {
  id: string;
  hunt_id: string;
  want_id: string;
  client_reference: string;
  source_url: string | null;
  source_name: string | null;
  candidate_title: string;
  description: string;
  price: string | null;
  currency: string;
  location_label: string | null;
  structured_attributes: Record<string, unknown>;
  evidence: Record<string, unknown>;
  freshness_status: string;
  verification_status: string;
  moderation_status: string;
  duplicate_status: string;
  duplicate_of_match_id: string | null;
  seeker_status: string;
  winner_status: string;
  fit_score: string;
  evaluation_status: string;
  created_at: string;
  updated_at: string;
  evaluations: MatchRequirementEvaluation[];
};

export type HuntSummary = {
  hunt: Hunt;
  want: WantSummary;
  participant_count: number;
  match_count: number;
  best_fit_score: string | null;
};

export type HuntPage = {
  hunt: Hunt;
  want: WantRead;
  participant_count: number;
  match_count: number;
  best_fit_score: string | null;
  participant: HuntParticipant | null;
  matches: MatchSubmission[];
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const BROWSER_HUNTS_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getHunts(): Promise<HuntSummary[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/hunts?limit=50`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return [];
    }
    return (await response.json()) as HuntSummary[];
  } catch {
    return [];
  }
}

export async function getHuntPage(identifier: string): Promise<HuntPage | null> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/hunts/${encodeURIComponent(identifier)}`, {
      cache: "no-store"
    });
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as HuntPage;
  } catch {
    return null;
  }
}
