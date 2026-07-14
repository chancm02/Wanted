import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { CreateWantForm } from "@/components/create-want-form";
import type { Category } from "@/lib/foundation";
import type { RequirementSchema } from "@/lib/wants";

const categories: Category[] = [
  {
    slug: "vehicles",
    name: "Vehicles",
    description: "Vehicle demand.",
    sort_order: 10,
    is_active: true
  }
];

const schema: RequirementSchema = {
  category_slug: "vehicles",
  version: 1,
  display_name: "Vehicles Requirements v1",
  definitions: [
    {
      field_key: "make",
      display_label: "Make",
      data_type: "text",
      allowed_operators: ["equals"],
      allowed_values: [],
      units: null,
      is_required: true,
      sort_order: 10
    },
    {
      field_key: "max_price",
      display_label: "Maximum price",
      data_type: "money",
      allowed_operators: ["lte"],
      allowed_values: [],
      units: "USD",
      is_required: false,
      sort_order: 20
    }
  ]
};

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("CreateWantForm", () => {
  it("loads schema fields and submits a universal Want", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => schema })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          id: "want-id",
          slug: "find-land-cruiser",
          status: "draft",
          title: "Find Land Cruiser"
        })
      });
    vi.stubGlobal("fetch", fetchMock);

    render(<CreateWantForm categories={categories} />);

    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "Find Land Cruiser" }
    });
    fireEvent.change(screen.getByLabelText("Original request"), {
      target: { value: "Find me a clean late 90s Land Cruiser." }
    });
    fireEvent.change(screen.getByLabelText("Description"), {
      target: { value: "Looking for a clean late 90s Land Cruiser." }
    });
    fireEvent.change(await screen.findByLabelText("Make *"), {
      target: { value: "Toyota" }
    });
    fireEvent.change(screen.getByLabelText("Maximum budget"), {
      target: { value: "25000" }
    });

    fireEvent.submit(screen.getByRole("button", { name: /Create Want/i }).closest("form")!);

    await screen.findByText("Created find-land-cruiser");
    expect(fetchMock).toHaveBeenCalledTimes(2);
    await waitFor(() => expect(fetchMock.mock.calls[1][0]).toContain("/api/v1/wants"));

    const request = fetchMock.mock.calls[1][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      title: string;
      budget_max: string;
      requirements: Array<{
        field_key: string;
        operator: string;
        desired_value: string;
        importance: string;
      }>;
    };

    expect(body.title).toBe("Find Land Cruiser");
    expect(body.budget_max).toBe("25000");
    expect(body.requirements).toEqual([
      { field_key: "make", operator: "equals", desired_value: "Toyota", importance: "REQUIRED" }
    ]);
  });
});
