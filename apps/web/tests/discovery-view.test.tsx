import { render, screen } from "@testing-library/react";
import { DiscoveryView } from "@/components/discovery-view";
import type { Category } from "@/lib/foundation";
import type { DiscoveryWant } from "@/lib/wants";

const categories: Category[] = [
  {
    slug: "vehicles",
    name: "Vehicles",
    description: "Vehicle demand.",
    sort_order: 10,
    is_active: true
  }
];

const wants: DiscoveryWant[] = [
  {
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
    created_at: "2026-07-14T00:00:00Z",
    follower_count: 2,
    save_count: 1,
    latest_activity_at: "2026-07-14T00:00:00Z"
  }
];

describe("DiscoveryView", () => {
  it("renders discovery cards with public Want links", () => {
    render(<DiscoveryView categories={categories} wants={wants} />);

    expect(screen.getByRole("heading", { name: "Active public Wants" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Find Land Cruiser" })).toHaveAttribute(
      "href",
      "/wants/find-land-cruiser"
    );
    expect(screen.getByText("2 following")).toBeInTheDocument();
    expect(screen.getByText("1 saved")).toBeInTheDocument();
  });
});
