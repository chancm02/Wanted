import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MonetizationView } from "@/components/monetization-view";
import type {
  FeaturedWantPlacement,
  MonetizationDashboard,
  PricingPackage
} from "@/lib/monetization";

const featuredPlacement: FeaturedWantPlacement = {
  id: "featured-id",
  want_id: "want-id",
  client_reference: "seeker-client",
  package: "launch_featured",
  status: "payment_pending",
  price: "29.00",
  currency: "USD",
  checkout_status: "intent_created",
  idempotency_key: "featured-key",
  disclosure_label: "Featured",
  integrity_policy: {
    paid_surface_is_disclosed: true,
    does_not_modify_fit_score: true,
    does_not_modify_reputation_score: true
  },
  metadata: {},
  starts_at: null,
  ends_at: null,
  created_at: "2026-07-14T00:00:00Z",
  updated_at: "2026-07-14T00:00:00Z"
};

const dashboard: MonetizationDashboard = {
  revenue_intent_total: "29.00",
  currency: "USD",
  active_featured_wants: 1,
  active_priority_hunts: 0,
  active_promoted_offers: 0,
  active_sponsored_hunts: 0,
  finder_pro_subscriptions: 0,
  active_referral_codes: 0,
  referral_attributions: 0,
  recent_featured_wants: [
    {
      placement: featuredPlacement,
      want: {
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
      }
    }
  ],
  recent_priority_hunts: [],
  recent_promoted_offers: [],
  recent_sponsored_hunts: [],
  recent_referral_codes: []
};

const pricing: PricingPackage[] = [
  {
    product_type: "featured_want",
    package: "launch_featured",
    label: "Launch Featured Want",
    price: "29.00",
    currency: "USD",
    duration_days: 7,
    disclosure_label: "Featured",
    integrity_policy: {
      paid_surface_is_disclosed: true,
      does_not_modify_fit_score: true,
      does_not_modify_reputation_score: true
    }
  },
  {
    product_type: "priority_hunt",
    package: "priority_3_day",
    label: "Priority Hunt 3 Day",
    price: "39.00",
    currency: "USD",
    duration_days: 3,
    disclosure_label: "Priority",
    integrity_policy: {}
  },
  {
    product_type: "promoted_offer",
    package: "offer_category_boost",
    label: "Offer Category Boost",
    price: "49.00",
    currency: "USD",
    duration_days: 7,
    disclosure_label: "Promoted",
    integrity_policy: {}
  },
  {
    product_type: "sponsored_hunt",
    package: "sponsored_7_day",
    label: "Sponsored Hunt 7 Day",
    price: "199.00",
    currency: "USD",
    duration_days: 7,
    disclosure_label: "Sponsored Hunt",
    integrity_policy: {}
  }
];

afterEach(() => {
  window.localStorage.clear();
  vi.unstubAllGlobals();
});

describe("MonetizationView", () => {
  it("renders integrity policy and creates a Featured Want intent", async () => {
    window.localStorage.setItem("wanted.client_reference", "seeker-client");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => featuredPlacement })
      .mockResolvedValueOnce({ ok: true, json: async () => dashboard });
    vi.stubGlobal("fetch", fetchMock);

    render(<MonetizationView dashboard={dashboard} pricing={pricing} />);

    expect(screen.getByRole("heading", { name: "Growth products" })).toBeInTheDocument();
    expect(screen.getByText("Fit score preserved")).toBeInTheDocument();

    fireEvent.change(screen.getAllByLabelText("Want slug")[0], {
      target: { value: "find-tacoma" }
    });
    fireEvent.submit(
      screen.getByRole("button", { name: /Create Featured Intent/i }).closest("form")!
    );

    expect(await screen.findByText("Featured Want intent intent_created.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/monetization/wants/find-tacoma/featured",
      expect.objectContaining({ method: "POST" })
    );
    const request = fetchMock.mock.calls[0][1] as RequestInit;
    const body = JSON.parse(String(request.body)) as {
      client_reference: string;
      package: string;
    };
    expect(body.client_reference).toBe("seeker-client");
    expect(body.package).toBe("launch_featured");
  });
});
