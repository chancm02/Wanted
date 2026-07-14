"use client";

import {
  ArrowRight,
  BadgeDollarSign,
  BriefcaseBusiness,
  Gauge,
  Loader2,
  LockKeyhole,
  Send
} from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import type {
  LeadUnlock,
  OfferSubmission,
  ProviderOpportunity,
  ProviderProfile,
  ProviderSubscription
} from "@/lib/providers";
import { BROWSER_PROVIDERS_API_BASE_URL } from "@/lib/providers";

type ProvidersViewProps = {
  opportunities: ProviderOpportunity[];
};

type ProviderFormState = {
  business_name: string;
  description: string;
  website_url: string;
  contact_email: string;
  categories_supported: string;
  service_areas: string;
};

type OfferFormState = {
  title: string;
  description: string;
  price: string;
  currency: string;
  timeline: string;
  terms: string;
  location_label: string;
  delivery_method: string;
  guarantee_summary: string;
};

export function ProvidersView({
  opportunities: initialOpportunities
}: Readonly<ProvidersViewProps>) {
  const [opportunities, setOpportunities] = useState(initialOpportunities);
  const [provider, setProvider] = useState<ProviderProfile | null>(null);
  const [subscription, setSubscription] = useState<ProviderSubscription | null>(null);
  const [lastOffer, setLastOffer] = useState<OfferSubmission | null>(null);
  const [lastUnlock, setLastUnlock] = useState<LeadUnlock | null>(null);
  const [selectedWantSlug, setSelectedWantSlug] = useState<string | null>(
    initialOpportunities[0]?.want.slug ?? null
  );
  const [pendingAction, setPendingAction] = useState<
    "provider" | "subscription" | "offer" | "unlock" | null
  >(null);
  const [error, setError] = useState<string | null>(null);
  const [providerForm, setProviderForm] = useState<ProviderFormState>({
    business_name: "",
    description: "",
    website_url: "",
    contact_email: "",
    categories_supported: "",
    service_areas: ""
  });
  const [tier, setTier] = useState("founding_provider");
  const [offerForm, setOfferForm] = useState<OfferFormState>({
    title: "",
    description: "",
    price: "",
    currency: initialOpportunities[0]?.want.currency ?? "USD",
    timeline: "",
    terms: "",
    location_label: initialOpportunities[0]?.want.location_label ?? "",
    delivery_method: "",
    guarantee_summary: ""
  });
  const [attributeValues, setAttributeValues] = useState<Record<string, string>>({});

  const selectedOpportunity = useMemo(
    () => opportunities.find((opportunity) => opportunity.want.slug === selectedWantSlug) ?? null,
    [opportunities, selectedWantSlug]
  );

  async function createProvider(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("provider");
    setError(null);
    try {
      const response = await fetch(`${BROWSER_PROVIDERS_API_BASE_URL}/api/v1/providers`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          client_reference: getClientReference(),
          business_name: providerForm.business_name,
          description: providerForm.description,
          website_url: providerForm.website_url || null,
          contact_email: providerForm.contact_email || null,
          categories_supported: splitList(providerForm.categories_supported),
          service_areas: splitList(providerForm.service_areas)
        })
      });
      const payload = await readJsonOrThrow<ProviderProfile>(response, "Provider profile failed.");
      setProvider(payload);
    } catch (providerError) {
      setError(providerError instanceof Error ? providerError.message : "Provider profile failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function subscribeProvider(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!provider) {
      setError("Create a Provider profile first.");
      return;
    }
    setPendingAction("subscription");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_PROVIDERS_API_BASE_URL}/api/v1/providers/${provider.slug}/subscriptions`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ tier, accept_terms: true })
        }
      );
      const payload = await readJsonOrThrow<ProviderSubscription>(
        response,
        "Subscription intent failed."
      );
      setSubscription(payload);
      setProvider((current) =>
        current
          ? { ...current, subscription_tier: payload.tier, subscription_status: payload.status }
          : current
      );
    } catch (subscriptionError) {
      setError(
        subscriptionError instanceof Error
          ? subscriptionError.message
          : "Subscription intent failed."
      );
    } finally {
      setPendingAction(null);
    }
  }

  async function submitOffer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!provider || !selectedOpportunity) {
      setError("Create a Provider profile and choose an opportunity.");
      return;
    }
    setPendingAction("offer");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_PROVIDERS_API_BASE_URL}/api/v1/providers/${provider.slug}/offers/${selectedOpportunity.want.slug}`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            ...offerForm,
            price: offerForm.price || null,
            terms: offerForm.terms || null,
            timeline: offerForm.timeline || null,
            location_label: offerForm.location_label || null,
            delivery_method: offerForm.delivery_method || null,
            guarantee_summary: offerForm.guarantee_summary || null,
            structured_attributes: cleanAttributes(attributeValues),
            evidence: {}
          })
        }
      );
      const payload = await readJsonOrThrow<OfferSubmission>(response, "Offer failed.");
      setLastOffer(payload);
      setOpportunities((current) =>
        current.map((opportunity) =>
          opportunity.want.slug === selectedOpportunity.want.slug
            ? {
                ...opportunity,
                offer_count: opportunity.offer_count + 1,
                best_offer_fit_score: payload.fit_score
              }
            : opportunity
        )
      );
      setOfferForm((current) => ({
        ...current,
        title: "",
        description: "",
        price: "",
        timeline: "",
        terms: "",
        guarantee_summary: ""
      }));
      setAttributeValues({});
    } catch (offerError) {
      setError(offerError instanceof Error ? offerError.message : "Offer failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function unlockLead(opportunity: ProviderOpportunity) {
    if (!provider) {
      setError("Create a Provider profile first.");
      return;
    }
    setPendingAction("unlock");
    setError(null);
    try {
      const response = await fetch(
        `${BROWSER_PROVIDERS_API_BASE_URL}/api/v1/providers/${provider.slug}/lead-unlocks`,
        {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            client_reference: getClientReference(),
            want_identifier: opportunity.want.slug,
            offer_id: lastOffer?.want_id === opportunity.want.id ? lastOffer.id : null,
            idempotency_key: `${provider.slug}-${opportunity.want.slug}-${window.crypto.randomUUID()}`,
            unlock_reason: "Provider requested qualified lead access."
          })
        }
      );
      const payload = await readJsonOrThrow<LeadUnlock>(response, "Lead unlock failed.");
      setLastUnlock(payload);
    } catch (unlockError) {
      setError(unlockError instanceof Error ? unlockError.message : "Lead unlock failed.");
    } finally {
      setPendingAction(null);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">Providers</p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Provider workspace</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          {provider ? provider.business_name : "Profile needed"}
        </span>
      </div>

      <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <section className="grid gap-4">
          <article className="rounded-lg border border-line bg-white p-5">
            <div className="flex items-center gap-2 text-signal">
              <BriefcaseBusiness aria-hidden="true" size={20} />
              <h2 className="text-lg font-semibold text-ink">Provider profile</h2>
            </div>
            <form className="mt-4 grid gap-4" onSubmit={createProvider}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Business name
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  required
                  value={providerForm.business_name}
                  onChange={(event) =>
                    setProviderForm((current) => ({
                      ...current,
                      business_name: event.target.value
                    }))
                  }
                />
              </label>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Description
                <textarea
                  className="min-h-24 rounded-md border border-line p-3 text-sm font-normal"
                  required
                  value={providerForm.description}
                  onChange={(event) =>
                    setProviderForm((current) => ({
                      ...current,
                      description: event.target.value
                    }))
                  }
                />
              </label>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Website
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    type="url"
                    value={providerForm.website_url}
                    onChange={(event) =>
                      setProviderForm((current) => ({
                        ...current,
                        website_url: event.target.value
                      }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Contact email
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    type="email"
                    value={providerForm.contact_email}
                    onChange={(event) =>
                      setProviderForm((current) => ({
                        ...current,
                        contact_email: event.target.value
                      }))
                    }
                  />
                </label>
              </div>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Categories
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={providerForm.categories_supported}
                    onChange={(event) =>
                      setProviderForm((current) => ({
                        ...current,
                        categories_supported: event.target.value
                      }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Service areas
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={providerForm.service_areas}
                    onChange={(event) =>
                      setProviderForm((current) => ({
                        ...current,
                        service_areas: event.target.value
                      }))
                    }
                  />
                </label>
              </div>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null}
                type="submit"
              >
                {pendingAction === "provider" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <ArrowRight aria-hidden="true" size={18} />
                )}
                Save Provider
              </button>
            </form>
          </article>

          <article className="rounded-lg border border-line bg-white p-5">
            <div className="flex items-center gap-2 text-signal">
              <BadgeDollarSign aria-hidden="true" size={20} />
              <h2 className="text-lg font-semibold text-ink">Subscription intent</h2>
            </div>
            <form className="mt-4 grid gap-4" onSubmit={subscribeProvider}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Tier
                <select
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  value={tier}
                  onChange={(event) => setTier(event.target.value)}
                >
                  <option value="free">Free</option>
                  <option value="founding_provider">Founding Provider</option>
                  <option value="starter">Starter</option>
                  <option value="growth">Growth</option>
                  <option value="enterprise">Enterprise</option>
                </select>
              </label>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null || !provider}
                type="submit"
              >
                {pendingAction === "subscription" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <BadgeDollarSign aria-hidden="true" size={18} />
                )}
                Create Intent
              </button>
              {subscription ? (
                <p className="text-sm font-semibold text-neutral-700">
                  {subscription.tier.replaceAll("_", " ")}:{" "}
                  {formatMoney(subscription.monthly_price, subscription.currency)} monthly,{" "}
                  {subscription.checkout_status.replaceAll("_", " ")}
                </p>
              ) : null}
            </form>
          </article>
        </section>

        <section className="grid gap-4">
          <article className="rounded-lg border border-line bg-white p-5">
            <h2 className="text-lg font-semibold text-ink">Provider opportunities</h2>
            <div className="mt-4 grid gap-3">
              {opportunities.map((opportunity) => (
                <article key={opportunity.hunt.id} className="rounded-md border border-line p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <div className="flex flex-wrap gap-2 text-xs font-semibold uppercase tracking-normal text-neutral-600">
                        <span>{opportunity.want.category_slug.replaceAll("-", " ")}</span>
                        <span>{opportunity.match_count} matches</span>
                        <span>{opportunity.offer_count} offers</span>
                      </div>
                      <h3 className="mt-2 text-base font-semibold text-ink">
                        {opportunity.want.title}
                      </h3>
                    </div>
                    <button
                      className="inline-flex min-h-10 items-center gap-2 rounded-md border border-line px-3 py-2 text-sm font-semibold text-ink hover:border-signal hover:text-signal"
                      type="button"
                      onClick={() => {
                        setSelectedWantSlug(opportunity.want.slug);
                        setOfferForm((current) => ({
                          ...current,
                          currency: opportunity.want.currency,
                          location_label: opportunity.want.location_label ?? ""
                        }));
                      }}
                    >
                      <Send aria-hidden="true" size={16} />
                      Offer
                    </button>
                  </div>
                  <div className="mt-3 flex flex-wrap gap-3 text-sm text-neutral-700">
                    <span>
                      {formatBudget(opportunity.want.budget_max, opportunity.want.currency)}
                    </span>
                    <span>{opportunity.want.location_label ?? "Location open"}</span>
                    <span>
                      Lead {formatMoney(opportunity.lead_unlock_price, opportunity.currency)}
                    </span>
                    <span>
                      {opportunity.best_offer_fit_score
                        ? `${opportunity.best_offer_fit_score}% top offer`
                        : "No offer score"}
                    </span>
                  </div>
                  <button
                    className="mt-3 inline-flex min-h-10 items-center gap-2 rounded-md bg-paper px-3 py-2 text-sm font-semibold text-ink hover:bg-neutral-100 disabled:opacity-60"
                    disabled={pendingAction !== null || !provider}
                    type="button"
                    onClick={() => unlockLead(opportunity)}
                  >
                    {pendingAction === "unlock" ? (
                      <Loader2 aria-hidden="true" className="animate-spin" size={16} />
                    ) : (
                      <LockKeyhole aria-hidden="true" size={16} />
                    )}
                    Lead Unlock
                  </button>
                </article>
              ))}
              {opportunities.length === 0 ? (
                <p className="text-sm leading-6 text-neutral-700">
                  Published public Wants will appear here for Providers.
                </p>
              ) : null}
            </div>
          </article>

          <article className="rounded-lg border border-line bg-white p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-lg font-semibold text-ink">Submit Offer</h2>
              <span className="inline-flex items-center gap-2 text-sm font-semibold text-neutral-700">
                <Gauge aria-hidden="true" className="text-signal" size={16} />
                {selectedOpportunity?.want.title ?? "No opportunity selected"}
              </span>
            </div>
            <form className="mt-4 grid gap-4" onSubmit={submitOffer}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Offer title
                <input
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  required
                  value={offerForm.title}
                  onChange={(event) =>
                    setOfferForm((current) => ({ ...current, title: event.target.value }))
                  }
                />
              </label>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Description
                <textarea
                  className="min-h-28 rounded-md border border-line p-3 text-sm font-normal"
                  required
                  value={offerForm.description}
                  onChange={(event) =>
                    setOfferForm((current) => ({ ...current, description: event.target.value }))
                  }
                />
              </label>
              <div className="grid gap-4 md:grid-cols-3">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Price
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    min="0"
                    step="0.01"
                    type="number"
                    value={offerForm.price}
                    onChange={(event) =>
                      setOfferForm((current) => ({ ...current, price: event.target.value }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Currency
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    maxLength={3}
                    value={offerForm.currency}
                    onChange={(event) =>
                      setOfferForm((current) => ({ ...current, currency: event.target.value }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Timeline
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={offerForm.timeline}
                    onChange={(event) =>
                      setOfferForm((current) => ({ ...current, timeline: event.target.value }))
                    }
                  />
                </label>
              </div>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Location
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={offerForm.location_label}
                    onChange={(event) =>
                      setOfferForm((current) => ({
                        ...current,
                        location_label: event.target.value
                      }))
                    }
                  />
                </label>
                <label className="grid gap-2 text-sm font-semibold text-ink">
                  Delivery method
                  <input
                    className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                    value={offerForm.delivery_method}
                    onChange={(event) =>
                      setOfferForm((current) => ({
                        ...current,
                        delivery_method: event.target.value
                      }))
                    }
                  />
                </label>
              </div>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Terms
                <textarea
                  className="min-h-20 rounded-md border border-line p-3 text-sm font-normal"
                  value={offerForm.terms}
                  onChange={(event) =>
                    setOfferForm((current) => ({ ...current, terms: event.target.value }))
                  }
                />
              </label>
              <div className="grid gap-4 md:grid-cols-2">
                {selectedOpportunity?.requirements.map((requirement) => (
                  <label key={requirement.id} className="grid gap-2 text-sm font-semibold text-ink">
                    {requirement.field_key.replaceAll("_", " ")}
                    <input
                      className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                      value={attributeValues[requirement.field_key] ?? ""}
                      onChange={(event) =>
                        setAttributeValues((current) => ({
                          ...current,
                          [requirement.field_key]: event.target.value
                        }))
                      }
                    />
                  </label>
                ))}
              </div>
              <button
                className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
                disabled={pendingAction !== null || !provider || !selectedOpportunity}
                type="submit"
              >
                {pendingAction === "offer" ? (
                  <Loader2 aria-hidden="true" className="animate-spin" size={18} />
                ) : (
                  <Send aria-hidden="true" size={18} />
                )}
                Submit Offer
              </button>
            </form>
          </article>
        </section>
      </div>

      {error ? <p className="mt-4 text-sm font-semibold text-berry">{error}</p> : null}
      {lastOffer ? (
        <p className="mt-4 text-sm font-semibold text-neutral-700">
          Offer submitted with {lastOffer.fit_score}% fit.
        </p>
      ) : null}
      {lastUnlock ? (
        <p className="mt-2 text-sm font-semibold text-neutral-700">
          Lead unlock {lastUnlock.payment_status.replaceAll("_", " ")} for{" "}
          {formatMoney(lastUnlock.price, lastUnlock.currency)}.
        </p>
      ) : null}
    </div>
  );
}

async function readJsonOrThrow<T>(response: Response, fallback: string): Promise<T> {
  const payload = (await response.json()) as T & { error?: { message?: string } };
  if (!response.ok) {
    throw new Error(payload.error?.message ?? fallback);
  }
  return payload;
}

function getClientReference() {
  const key = "wanted.client_reference";
  const existing = window.localStorage.getItem(key);
  if (existing) {
    return existing;
  }
  const nextValue = `local-${window.crypto.randomUUID()}`;
  window.localStorage.setItem(key, nextValue);
  return nextValue;
}

function splitList(value: string) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function cleanAttributes(attributes: Record<string, string>) {
  return Object.fromEntries(
    Object.entries(attributes).filter(([, value]) => value !== undefined && value !== "")
  );
}

function formatBudget(value: string | null, currency: string) {
  if (!value) {
    return "Budget open";
  }
  return formatMoney(value, currency);
}

function formatMoney(value: string, currency: string) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(Number(value));
}
