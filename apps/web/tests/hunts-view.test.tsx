import { render, screen } from "@testing-library/react";
import { HuntsView } from "@/components/hunts-view";
import type { HuntSummary } from "@/lib/hunts";

const hunts: HuntSummary[] = [
  {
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
      category_slug: "vehicles",
      status: "published",
      visibility: "public",
      slug: "find-land-cruiser",
      title: "Find Land Cruiser",
      budget_max: "25000.00",
      currency: "USD",
      location_label: "Chicago, IL",
      urgency: "normal",
      created_at: "2026-07-14T00:00:00Z"
    },
    participant_count: 2,
    match_count: 3,
    best_fit_score: "92.50"
  }
];

describe("HuntsView", () => {
  it("renders active Hunts with workspace links", () => {
    render(<HuntsView hunts={hunts} />);

    expect(screen.getByRole("heading", { name: "Finder workspace" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Find Land Cruiser" })).toHaveAttribute(
      "href",
      "/app/hunts/find-land-cruiser"
    );
    expect(screen.getByText("2 finders")).toBeInTheDocument();
    expect(screen.getByText("3 matches")).toBeInTheDocument();
  });
});
