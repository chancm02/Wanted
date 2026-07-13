import { render, screen } from "@testing-library/react";
import { axe } from "jest-axe";
import { StatusView } from "@/components/status-view";
import type { SystemStatus } from "@/lib/system-status";

const status: SystemStatus = {
  api: {
    status: "ready",
    message: "API readiness endpoint responded."
  },
  checks: [
    { name: "database", status: "ok", detail: "PostgreSQL responded." },
    { name: "redis", status: "ok", detail: "Redis responded." }
  ]
};

describe("StatusView", () => {
  it("renders system checks", () => {
    render(<StatusView status={status} />);

    expect(screen.getByRole("heading", { name: "Service readiness" })).toBeInTheDocument();
    expect(screen.getByText("PostgreSQL responded.")).toBeInTheDocument();
    expect(screen.getByText("Redis responded.")).toBeInTheDocument();
  });

  it("has no obvious accessibility violations", async () => {
    const { container } = render(<StatusView status={status} />);
    const result = await axe(container);

    expect(result.violations).toHaveLength(0);
  });
});
