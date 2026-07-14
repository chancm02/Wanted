import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ProductionReadinessView } from "@/components/production-readiness-view";
import type { BetaInvite, ProductionReadinessDashboard } from "@/lib/production";

const betaInvite: BetaInvite = {
  id: "invite-id",
  email: "beta@example.com",
  participant_role: "seeker",
  invite_code: "BETA100",
  status: "active",
  invited_by_reference: "admin-client",
  max_uses: 1,
  use_count: 0,
  idempotency_key: "invite-key",
  metadata: {},
  expires_at: null,
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z"
};

const dashboard: ProductionReadinessDashboard = {
  readiness_score: "100.00",
  readiness_checks_total: 1,
  readiness_checks_passing: 1,
  beta_invites_active: 1,
  beta_access_allowed: 1,
  analytics_events: 1,
  open_observability_signals: 1,
  critical_observability_signals: 0,
  performance_budgets_passing: 1,
  backup_restore_drills_verified: 1,
  recent_analytics_events: [
    {
      id: "analytics-id",
      event_name: "beta_page_view",
      actor_reference: "seeker-client",
      actor_role: "seeker",
      resource_type: "page",
      resource_reference: "/app/production",
      source: "web",
      session_reference: "session-client",
      idempotency_key: "analytics-key",
      properties: {},
      occurred_at: "2026-07-14T00:00:00Z",
      created_at: "2026-07-14T00:00:00Z"
    }
  ],
  recent_beta_invites: [betaInvite],
  recent_beta_access_events: [],
  recent_backup_restore_drills: [],
  recent_observability_signals: [],
  recent_performance_budgets: [],
  recent_readiness_checks: [
    {
      id: "check-id",
      check_area: "security",
      check_name: "Secret scan clean",
      status: "passing",
      severity: "high",
      owner_reference: "admin-client",
      evidence: {},
      notes: null,
      idempotency_key: "check-key",
      metadata: {},
      completed_at: "2026-07-14T00:00:00Z",
      due_at: null,
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z"
    }
  ]
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("ProductionReadinessView", () => {
  it("renders readiness metrics and creates a beta invite", async () => {
    window.localStorage.setItem("wanted.client_reference", "admin-client");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => betaInvite })
      .mockResolvedValueOnce({ ok: true, json: async () => dashboard });
    vi.stubGlobal("fetch", fetchMock);

    render(<ProductionReadinessView dashboard={dashboard} />);

    expect(screen.getByRole("heading", { name: "Production readiness" })).toBeInTheDocument();
    expect(screen.getAllByText("100.00%")[0]).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Email"), {
      target: { value: "beta@example.com" }
    });
    fireEvent.change(screen.getByLabelText("Invite code"), {
      target: { value: "BETA100" }
    });
    fireEvent.submit(screen.getByRole("button", { name: /Create Invite/i }).closest("form")!);

    expect(await screen.findByText("Invite BETA100 active.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/production/beta/invites",
      expect.objectContaining({ method: "POST" })
    );
    const request = fetchMock.mock.calls[0][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      email: string;
      invited_by_reference: string;
    };
    expect(body.email).toBe("beta@example.com");
    expect(body.invited_by_reference).toBe("admin-client");
  });
});
