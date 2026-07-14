import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { HuntPageView } from "@/components/hunt-page-view";
import type { HuntPage, MatchSubmission } from "@/lib/hunts";

const match: MatchSubmission = {
  id: "match-id",
  hunt_id: "hunt-id",
  want_id: "want-id",
  client_reference: "test-client",
  source_url: null,
  source_name: null,
  candidate_title: "1997 Toyota Land Cruiser",
  description: "Clean truck with service records.",
  price: "24000.00",
  currency: "USD",
  location_label: "Chicago, IL",
  structured_attributes: { make: "Toyota" },
  evidence: {},
  freshness_status: "unknown",
  verification_status: "unverified",
  moderation_status: "pending",
  duplicate_status: "unique",
  duplicate_of_match_id: null,
  seeker_status: "pending",
  winner_status: "not_selected",
  fit_score: "100.00",
  evaluation_status: "evaluated",
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z",
  evaluations: [
    {
      id: "evaluation-id",
      field_key: "make",
      result: "matched",
      explanation: "Candidate satisfied the equals requirement.",
      desired_value: { value: "Toyota" },
      matched_value: { value: "Toyota" },
      created_at: "2026-07-14T00:00:00Z"
    }
  ]
};

const page: HuntPage = {
  hunt: {
    id: "hunt-id",
    want_id: "want-id",
    status: "active",
    visibility: "public",
    coverage_status: "open",
    coverage_summary: {},
    finder_slots: null,
    deadline: null,
    created_at: "2026-07-14T00:00:00Z",
    updated_at: "2026-07-14T00:00:00Z"
  },
  want: {
    id: "want-id",
    creator_account_id: null,
    category_id: "category-id",
    category_slug: "vehicles",
    requirement_schema_id: "schema-id",
    want_type: "sourcing_request",
    status: "published",
    visibility: "public",
    slug: "find-land-cruiser",
    title: "Find Land Cruiser",
    description: "Looking for a clean late 90s Land Cruiser.",
    original_request: "Find me a clean late 90s Land Cruiser.",
    success_criteria: null,
    budget_min: null,
    budget_max: "25000.00",
    currency: "USD",
    purchase_readiness: "researching",
    seeker_verification_status: "unverified",
    location_label: "Chicago, IL",
    search_radius_miles: null,
    remote_allowed: false,
    shipping_allowed: true,
    deadline: null,
    urgency: "normal",
    created_at: "2026-07-14T00:00:00Z",
    updated_at: "2026-07-14T00:00:00Z",
    published_at: "2026-07-14T00:00:00Z",
    requirements: [
      {
        id: "requirement-id",
        field_key: "make",
        operator: "equals",
        desired_value: { value: "Toyota" },
        importance: "REQUIRED",
        weight: null,
        flexibility: null,
        verification_status: "unverified",
        evidence: {}
      }
    ]
  },
  participant_count: 0,
  match_count: 0,
  best_fit_score: null,
  participant: null,
  matches: []
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("HuntPageView", () => {
  it("submits a Match with structured attributes", async () => {
    window.localStorage.setItem("wanted.client_reference", "test-client");
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => match
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<HuntPageView page={page} />);

    fireEvent.change(screen.getByLabelText("Candidate title"), {
      target: { value: "1997 Toyota Land Cruiser" }
    });
    fireEvent.change(screen.getByLabelText("Description"), {
      target: { value: "Clean truck with service records." }
    });
    fireEvent.change(screen.getByLabelText("Price"), {
      target: { value: "24000" }
    });
    fireEvent.change(screen.getByLabelText("make"), {
      target: { value: "Toyota" }
    });

    fireEvent.submit(screen.getByRole("button", { name: /Submit Match/i }).closest("form")!);

    expect(await screen.findByText("100.00% fit")).toBeInTheDocument();
    const request = fetchMock.mock.calls[0][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      client_reference: string;
      structured_attributes: Record<string, string>;
    };
    expect(body.client_reference).toBe("test-client");
    expect(body.structured_attributes).toEqual({ make: "Toyota" });
  });
});
