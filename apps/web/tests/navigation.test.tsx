import { render, screen } from "@testing-library/react";
import { SiteNav } from "@/components/site-nav";

describe("SiteNav", () => {
  it("renders primary navigation", () => {
    render(<SiteNav />);

    expect(screen.getByRole("navigation", { name: "Primary navigation" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Wanted" })).toHaveAttribute("href", "/");
    expect(screen.getByRole("link", { name: /Status/i })).toHaveAttribute("href", "/status");
  });
});
