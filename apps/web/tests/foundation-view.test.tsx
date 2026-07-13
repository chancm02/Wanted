import { render, screen } from "@testing-library/react";
import { FoundationView } from "@/components/foundation-view";
import type { FoundationSnapshot } from "@/lib/foundation";

const snapshot: FoundationSnapshot = {
  available: true,
  status: {
    status: "ok",
    roles: 6,
    active_categories: 4,
    published_requirement_schemas: 4,
    requirement_definitions: 17
  },
  roles: [
    {
      role_key: "seeker",
      display_name: "Seeker",
      description: "Creates Wants.",
      is_active: true
    }
  ],
  categories: [
    {
      slug: "vehicles",
      name: "Vehicles",
      description: "Vehicle demand.",
      sort_order: 10,
      is_active: true
    }
  ]
};

describe("FoundationView", () => {
  it("renders Iteration 2 metrics and records", () => {
    render(<FoundationView snapshot={snapshot} />);

    expect(screen.getByRole("heading", { name: "Identity and schema base" })).toBeInTheDocument();
    expect(screen.getByText("Seeker")).toBeInTheDocument();
    expect(screen.getByText("Vehicles")).toBeInTheDocument();
    expect(screen.getByText("17")).toBeInTheDocument();
  });
});
