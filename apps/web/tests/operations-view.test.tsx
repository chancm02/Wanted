import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { OperationsView } from "@/components/operations-view";
import type { Conversation, OperationsDashboard } from "@/lib/operations";

const conversation: Conversation = {
  id: "conversation-id",
  subject: "Question about a Want",
  resource_type: "want",
  resource_reference: "find-tacoma",
  created_by_reference: "seeker-client",
  created_by_role: "seeker",
  status: "open",
  participant_references: ["seeker-client", "provider-client"],
  trust_state: "normal",
  idempotency_key: "conversation-key",
  metadata: {},
  last_message_at: "2026-07-14T00:00:00Z",
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z",
  recent_messages: []
};

const dashboard: OperationsDashboard = {
  open_conversations: 1,
  unread_notifications: 0,
  open_moderation_reports: 1,
  open_disputes: 0,
  pending_verifications: 1,
  admin_actions: 0,
  recent_conversations: [conversation],
  recent_notifications: [],
  recent_moderation_reports: [
    {
      id: "report-id",
      reporter_reference: "seeker-client",
      reporter_role: "seeker",
      target_type: "message",
      target_reference: "message-id",
      reason: "spam",
      details: null,
      status: "new",
      priority: "normal",
      queue: "marketplace",
      idempotency_key: "report-key",
      metadata: {},
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z"
    }
  ],
  recent_moderation_actions: [],
  recent_disputes: [],
  recent_verifications: [
    {
      id: "verification-id",
      subject_type: "provider",
      subject_reference: "provider-client",
      verification_type: "business_identity",
      requested_by_reference: "provider-client",
      status: "pending",
      reviewer_reference: null,
      evidence: {},
      risk_flags: {},
      notes: null,
      idempotency_key: "verification-key",
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z",
      reviewed_at: null,
      expires_at: null
    }
  ],
  recent_admin_actions: [],
  recent_economics_snapshots: [],
  economics: {
    revenue_intent_total: "150.00",
    monthly_recurring_revenue: "25.00",
    bounty_fee_intent_total: "15.00",
    variable_costs: "25.00",
    fixed_costs: "100.00",
    gross_profit: "125.00",
    gross_margin_percent: "83.33",
    expected_next_month_operating_costs: "100.00",
    operating_cost_coverage_ratio: "1.25",
    operating_target_met: true,
    operating_target_ratio: "1.25",
    latest_snapshot: null
  }
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("OperationsView", () => {
  it("renders the trust dashboard and opens a conversation", async () => {
    window.localStorage.setItem("wanted.client_reference", "seeker-client");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => conversation })
      .mockResolvedValueOnce({ ok: true, json: async () => dashboard });
    vi.stubGlobal("fetch", fetchMock);

    render(<OperationsView dashboard={dashboard} />);

    expect(screen.getByRole("heading", { name: "Trust command center" })).toBeInTheDocument();
    expect(screen.getByText("1.25x")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Participant"), {
      target: { value: "provider-client" }
    });
    fireEvent.submit(screen.getByRole("button", { name: /Open Conversation/i }).closest("form")!);

    expect(await screen.findByText("Conversation open with 2 participants.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/operations/conversations",
      expect.objectContaining({ method: "POST" })
    );
    const request = fetchMock.mock.calls[0][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      created_by_reference: string;
      participant_references: string[];
    };
    expect(body.created_by_reference).toBe("seeker-client");
    expect(body.participant_references).toEqual(["provider-client"]);
  });
});
