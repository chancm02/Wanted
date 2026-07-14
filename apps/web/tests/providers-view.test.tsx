import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ProvidersView } from "@/components/providers-view";
import type { OfferSubmission, ProviderOpportunity, ProviderProfile } from "@/lib/providers";

const opportunity: ProviderOpportunity = {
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
  ],
  match_count: 2,
  offer_count: 1,
  best_offer_fit_score: "92.50",
  lead_unlock_price: "49.00",
  currency: "USD",
  subscription_required: false
};

const provider: ProviderProfile = {
  id: "provider-id",
  account_id: null,
  client_reference: "provider-client",
  business_name: "Wanted Motors",
  slug: "wanted-motors",
  description: "Provider able to source vehicles and specialty equipment.",
  website_url: null,
  contact_email: null,
  phone_label: null,
  status: "active",
  verification_status: "unverified",
  categories_supported: ["vehicles"],
  service_areas: ["Chicago"],
  response_sla_hours: null,
  subscription_tier: "free",
  subscription_status: "none",
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z"
};

const offer: OfferSubmission = {
  id: "offer-id",
  provider_id: "provider-id",
  provider_slug: "wanted-motors",
  provider_name: "Wanted Motors",
  hunt_id: "hunt-id",
  want_id: "want-id",
  title: "Dealer Land Cruiser offer",
  description: "Dealer can source a clean truck with service records.",
  price: "24500.00",
  currency: "USD",
  terms: null,
  timeline: null,
  conditions: {},
  structured_attributes: { make: "Toyota" },
  evidence: {},
  location_label: "Chicago, IL",
  delivery_method: null,
  shipping_available: true,
  delivery_regions: [],
  guarantee_summary: null,
  expires_at: null,
  verification_status: "unverified",
  moderation_status: "pending",
  promotion_status: "organic",
  seeker_status: "pending",
  winner_status: "not_selected",
  fit_score: "100.00",
  evaluation_status: "evaluated",
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z",
  evaluations: []
};

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("ProvidersView", () => {
  it("creates a Provider profile and submits an Offer with structured attributes", async () => {
    window.localStorage.setItem("wanted.client_reference", "provider-client");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => provider })
      .mockResolvedValueOnce({ ok: true, json: async () => offer });
    vi.stubGlobal("fetch", fetchMock);

    render(<ProvidersView opportunities={[opportunity]} />);

    expect(screen.getByRole("heading", { name: "Provider workspace" })).toBeInTheDocument();
    expect(screen.getAllByText("Find Land Cruiser")).toHaveLength(2);

    fireEvent.change(screen.getByLabelText("Business name"), {
      target: { value: "Wanted Motors" }
    });
    fireEvent.change(screen.getAllByLabelText("Description")[0], {
      target: { value: "Provider able to source vehicles and specialty equipment." }
    });
    fireEvent.submit(screen.getByRole("button", { name: /Save Provider/i }).closest("form")!);

    expect(await screen.findByText("Wanted Motors")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Offer title"), {
      target: { value: "Dealer Land Cruiser offer" }
    });
    fireEvent.change(screen.getAllByLabelText("Description")[1], {
      target: { value: "Dealer can source a clean truck with service records." }
    });
    fireEvent.change(screen.getByLabelText("Price"), {
      target: { value: "24500" }
    });
    fireEvent.change(screen.getByLabelText("make"), {
      target: { value: "Toyota" }
    });
    fireEvent.submit(screen.getByRole("button", { name: /Submit Offer/i }).closest("form")!);

    expect(await screen.findByText("Offer submitted with 100.00% fit.")).toBeInTheDocument();
    const request = fetchMock.mock.calls[1][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      structured_attributes: Record<string, string>;
    };
    expect(body.structured_attributes).toEqual({ make: "Toyota" });
  });
});
