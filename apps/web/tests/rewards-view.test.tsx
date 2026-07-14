import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { RewardsView } from "@/components/rewards-view";
import type { Bounty, RewardsDashboard } from "@/lib/rewards";

const bounty: Bounty = {
  id: "bounty-id",
  want_id: "want-id",
  sponsor_account_id: null,
  client_reference: "seeker-client",
  idempotency_key: "bounty-key",
  status: "funding_pending",
  bounty_type: "best_match",
  amount: "150.00",
  currency: "USD",
  platform_fee_amount: "15.00",
  finder_reward_amount: "135.00",
  terms_summary: "Award for a verified match.",
  acceptance_criteria: {},
  funding_status: "intent_created",
  ledger_transaction_id: "transaction-id",
  expires_at: null,
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z"
};

const dashboard: RewardsDashboard = {
  recent_bounties: [
    {
      bounty,
      want: {
        id: "want-id",
        category_slug: "vehicles",
        status: "published",
        visibility: "public",
        slug: "find-tacoma",
        title: "Find Tacoma",
        budget_max: "32000.00",
        currency: "USD",
        location_label: "Chicago, IL",
        urgency: "normal",
        created_at: "2026-07-14T00:00:00Z"
      }
    }
  ],
  recent_outcomes: [],
  finder_leaderboard: [
    {
      subject_role: "finder",
      subject_reference: "finder-client",
      category_id: "category-id",
      reputation_score: "18.00",
      event_count: 2,
      positive_events: 2,
      negative_events: 0,
      last_event_at: "2026-07-14T00:00:00Z",
      rank: 1
    }
  ],
  ledger: {
    account_count: 3,
    entry_count: 4,
    escrow_balance: "0.00",
    payable_balance: "135.00",
    revenue_balance: "15.00",
    currency: "USD"
  }
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("RewardsView", () => {
  it("renders rewards state and creates a bounty intent", async () => {
    window.localStorage.setItem("wanted.client_reference", "seeker-client");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => bounty })
      .mockResolvedValueOnce({ ok: true, json: async () => dashboard });
    vi.stubGlobal("fetch", fetchMock);

    render(<RewardsView dashboard={dashboard} />);

    expect(screen.getByRole("heading", { name: "Bounties and outcomes" })).toBeInTheDocument();
    expect(screen.getByText("finder-client")).toBeInTheDocument();

    fireEvent.change(screen.getAllByLabelText("Want slug")[0], {
      target: { value: "find-tacoma" }
    });
    fireEvent.change(screen.getByLabelText("Amount"), {
      target: { value: "150.00" }
    });
    fireEvent.submit(screen.getByRole("button", { name: /Create Bounty/i }).closest("form")!);

    expect(await screen.findByText("Bounty created for $150.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/rewards/wants/find-tacoma/bounties",
      expect.objectContaining({ method: "POST" })
    );
    const request = fetchMock.mock.calls[0][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as { client_reference: string; amount: string };
    expect(body.client_reference).toBe("seeker-client");
    expect(body.amount).toBe("150.00");
  });
});
