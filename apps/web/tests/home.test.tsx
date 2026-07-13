import { render, screen } from "@testing-library/react";
import HomePage from "@/app/page";

describe("HomePage", () => {
  it("renders the product proposition", () => {
    render(<HomePage />);

    expect(screen.getByRole("heading", { name: "Wanted" })).toBeInTheDocument();
    expect(
      screen.getByText("Post what you want. People and businesses compete to make it happen.")
    ).toBeInTheDocument();
  });
});
