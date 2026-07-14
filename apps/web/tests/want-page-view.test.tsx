import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { WantPageView } from "@/components/want-page-view";
import type { DemandForWant } from "@/lib/demand";
import type { WantPage } from "@/lib/wants";

const page: WantPage = {
  follower_count: 2,
  save_count: 1,
  is_public_page: true,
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
  activity: [
    {
      id: "activity-id",
      event_type: "want_published",
      summary: "Want published.",
      event_data: {},
      created_at: "2026-07-14T00:00:00Z"
    }
  ]
};

const demand: DemandForWant = {
  cluster: {
    id: "cluster-id",
    category_id: "category-id",
    parent_want_id: "want-id",
    cluster_key: "want-find-land-cruiser",
    title: "Find Land Cruiser",
    status: "active",
    visibility: "public",
    compatibility_basis: {},
    aggregate_requirements: {},
    demand_count: 2,
    buying_group_status: "none",
    created_at: "2026-07-14T00:00:00Z",
    updated_at: "2026-07-14T00:00:00Z"
  },
  root_want: page.want,
  join_count: 1,
  derived_want_count: 0,
  buying_group: null,
  recent_joins: [],
  derived_wants: []
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("WantPageView", () => {
  it("renders a Want page and follows public demand", async () => {
    window.localStorage.setItem("wanted.client_reference", "test-client");
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        want_id: "want-id",
        client_reference: "test-client",
        is_following: true,
        is_saved: false,
        follower_count: 3,
        save_count: 1
      })
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<WantPageView page={page} />);

    expect(screen.getByRole("heading", { name: "Find Land Cruiser" })).toBeInTheDocument();
    expect(screen.getByText("equals Toyota")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Follow/i }));

    expect(await screen.findByText("3 following")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/wants/find-land-cruiser/follow",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ client_reference: "test-client" })
      })
    );
  });

  it("posts I Want This Too demand intent", async () => {
    window.localStorage.setItem("wanted.client_reference", "test-client");
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        cluster: { ...demand.cluster, demand_count: 3 },
        join: {
          id: "join-id",
          cluster_id: "cluster-id",
          want_id: "want-id",
          client_reference: "test-client",
          intent_type: "join",
          status: "active",
          compatibility_score: "100.00",
          personalized_requirements: {},
          note: null,
          created_at: "2026-07-14T00:00:00Z",
          updated_at: "2026-07-14T00:00:00Z"
        },
        derived_want: null,
        buying_group: null,
        buying_group_member: null
      })
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<WantPageView demand={demand} page={page} />);

    fireEvent.submit(screen.getByRole("button", { name: "I Want This Too" }).closest("form")!);

    expect(await screen.findByText("3 want this too")).toBeInTheDocument();
    expect(await screen.findByText("join joined at 100.00% compatibility.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/demand/wants/find-land-cruiser/join",
      expect.objectContaining({
        method: "POST",
        body: expect.stringContaining('"intent_type":"join"')
      })
    );
  });
});
