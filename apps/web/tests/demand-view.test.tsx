import { render, screen } from "@testing-library/react";
import { DemandView } from "@/components/demand-view";
import type { DemandClusterSummary } from "@/lib/demand";

const clusters: DemandClusterSummary[] = [
  {
    cluster: {
      id: "cluster-id",
      category_id: "category-id",
      parent_want_id: "want-id",
      cluster_key: "want-find-tacoma",
      title: "Find Tacoma",
      status: "active",
      visibility: "public",
      compatibility_basis: {},
      aggregate_requirements: {},
      demand_count: 5,
      buying_group_status: "forming",
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z"
    },
    root_want: {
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
    },
    join_count: 3,
    derived_want_count: 1,
    buying_group: {
      id: "buying-group-id",
      cluster_id: "cluster-id",
      title: "Buying group: Find Tacoma",
      status: "forming",
      threshold_count: 5,
      current_count: 2,
      deadline: null,
      terms_summary: "Initial buying group interest.",
      created_at: "2026-07-14T00:00:00Z",
      updated_at: "2026-07-14T00:00:00Z"
    }
  }
];

describe("DemandView", () => {
  it("renders demand clusters with aggregate counts", () => {
    render(<DemandView clusters={clusters} />);

    expect(screen.getByRole("heading", { name: "Demand clusters" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Find Tacoma" })).toHaveAttribute(
      "href",
      "/wants/find-tacoma"
    );
    expect(screen.getByText("5 demand")).toBeInTheDocument();
    expect(screen.getByText("1 derived")).toBeInTheDocument();
    expect(screen.getByText("2 group")).toBeInTheDocument();
  });
});
