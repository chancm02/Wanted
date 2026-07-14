import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ExpansionView } from "@/components/expansion-view";
import type { AIProfitabilityEvaluation, ExpansionDashboard } from "@/lib/expansion";

const aiEvaluation: AIProfitabilityEvaluation = {
  id: "ai-evaluation-id",
  use_case: "Demand triage assistant",
  status: "evaluated",
  expected_monthly_revenue: "1800.00",
  expected_monthly_cost: "450.00",
  gross_margin_delta: "1350.00",
  payback_days: 45,
  guardrail_policy: {
    no_runtime_enabled: true,
    human_review_required: true
  },
  decision: "approved",
  reason: "Approved for controlled planning; runtime AI remains disabled.",
  idempotency_key: "ai-test-key",
  metadata: { runtime_enabled: false },
  evaluated_at: "2026-07-14T00:00:00Z"
};

const dashboard: ExpansionDashboard = {
  category_proposals: 1,
  active_data_partners: 1,
  data_import_batches: 1,
  enterprise_pipeline_mrr: "2499.00",
  demand_snapshots: 1,
  ai_evaluations: 1,
  ai_evaluations_approved: 1,
  profit_justified_ai_evaluations: 1,
  recent_category_proposals: [
    {
      id: "category-id",
      category_slug: "home-services",
      category_name: "Home Services",
      parent_category_slug: null,
      proposed_by_reference: "operator-client",
      status: "proposed",
      priority: "high",
      market_signal_score: "82.00",
      expected_monthly_revenue: "1200.00",
      expected_monthly_cost: "300.00",
      evidence: {},
      idempotency_key: "category-key",
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z"
    }
  ],
  recent_data_partners: [
    {
      id: "partner-id",
      partner_name: "Regional supplier network",
      partner_type: "supply",
      status: "active",
      contact_reference: "operator-client",
      allowed_use_cases: {},
      data_scope: {},
      privacy_review_status: "approved",
      commercial_terms_status: "term_sheet",
      idempotency_key: "partner-key",
      metadata: {},
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z"
    }
  ],
  recent_data_import_batches: [],
  recent_enterprise_accounts: [],
  recent_demand_snapshots: [
    {
      id: "snapshot-id",
      segment: "Chicago seekers",
      category_slug: "home-services",
      demand_count: 85,
      matched_supply_count: 31,
      liquidity_score: "36.47",
      unmet_demand_score: "63.53",
      estimated_monthly_revenue: "4200.00",
      recommendation: "Prioritize supplier coverage.",
      idempotency_key: "demand-key",
      metadata: {},
      captured_at: "2026-07-14T00:00:00Z"
    }
  ],
  recent_ai_evaluations: [aiEvaluation]
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("ExpansionView", () => {
  it("renders expansion metrics and records an AI evaluation", async () => {
    window.localStorage.setItem("wanted.client_reference", "operator-client");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => aiEvaluation })
      .mockResolvedValueOnce({ ok: true, json: async () => dashboard });
    vi.stubGlobal("fetch", fetchMock);

    render(<ExpansionView dashboard={dashboard} />);

    expect(screen.getByRole("heading", { name: "Expansion intelligence" })).toBeInTheDocument();
    expect(screen.getByText("$2499.00")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Use case"), {
      target: { value: "Demand triage assistant" }
    });
    fireEvent.change(screen.getByLabelText("AI revenue"), {
      target: { value: "1800" }
    });
    fireEvent.change(screen.getByLabelText("AI cost"), {
      target: { value: "450" }
    });
    fireEvent.submit(screen.getByRole("button", { name: /Evaluate AI/i }).closest("form")!);

    expect(await screen.findByText("AI evaluation approved.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/expansion/ai/evaluations",
      expect.objectContaining({ method: "POST" })
    );
    const request = fetchMock.mock.calls[0][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      guardrail_policy: { no_runtime_enabled: boolean };
      metadata: { runtime_enabled: boolean };
    };
    expect(body.guardrail_policy.no_runtime_enabled).toBe(true);
    expect(body.metadata.runtime_enabled).toBe(false);
  });
});
