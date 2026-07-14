"use client";

import {
  BadgeDollarSign,
  Handshake,
  Loader2,
  Megaphone,
  Rocket,
  ShieldCheck,
  Sparkles,
  Star,
  Zap
} from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import type {
  FeaturedWantPlacement,
  FinderProSubscription,
  MonetizationDashboard,
  PricingPackage,
  PriorityHuntPlacement,
  PromotedOfferPlacement,
  ReferralAttribution,
  ReferralCode,
  SponsoredHuntPlacement
} from "@/lib/monetization";
import { BROWSER_MONETIZATION_API_BASE_URL } from "@/lib/monetization";

type MonetizationViewProps = {
  dashboard: MonetizationDashboard;
  pricing: PricingPackage[];
};

export function MonetizationView({
  dashboard: initialDashboard,
  pricing
}: Readonly<MonetizationViewProps>) {
  const [dashboard, setDashboard] = useState(initialDashboard);
  const [pendingAction, setPendingAction] = useState<
    | "featured"
    | "priority"
    | "promoted"
    | "finderPro"
    | "referralCode"
    | "referral"
    | "sponsor"
    | null
  >(null);
  const [error, setError] = useState<string | null>(null);
  const [lastFeatured, setLastFeatured] = useState<FeaturedWantPlacement | null>(null);
  const [lastPriority, setLastPriority] = useState<PriorityHuntPlacement | null>(null);
  const [lastPromoted, setLastPromoted] = useState<PromotedOfferPlacement | null>(null);
  const [lastFinderPro, setLastFinderPro] = useState<FinderProSubscription | null>(null);
  const [lastReferralCode, setLastReferralCode] = useState<ReferralCode | null>(null);
  const [lastReferral, setLastReferral] = useState<ReferralAttribution | null>(null);
  const [lastSponsor, setLastSponsor] = useState<SponsoredHuntPlacement | null>(null);
  const [featuredForm, setFeaturedForm] = useState({
    want_identifier: initialDashboard.recent_featured_wants[0]?.want.slug ?? "",
    package: "launch_featured"
  });
  const [priorityForm, setPriorityForm] = useState({
    want_identifier: initialDashboard.recent_featured_wants[0]?.want.slug ?? "",
    package: "priority_3_day"
  });
  const [promotedForm, setPromotedForm] = useState({
    provider_identifier: "",
    offer_id: "",
    package: "offer_category_boost"
  });
  const [finderTier, setFinderTier] = useState("finder_pro");
  const [referralForm, setReferralForm] = useState({
    owner_client_reference: "",
    owner_role: "finder",
    code: "",
    reward_amount: "10.00"
  });
  const [attributionForm, setAttributionForm] = useState({
    code: "",
    referred_client_reference: "",
    referred_role: "seeker"
  });
  const [sponsorForm, setSponsorForm] = useState({
    want_identifier: initialDashboard.recent_featured_wants[0]?.want.slug ?? "",
    sponsor_reference: "",
    sponsor_name: "",
    package: "sponsored_7_day"
  });

  const integrityPolicy = useMemo(
    () => pricing[0]?.integrity_policy ?? makeIntegrityFallback(),
    [pricing]
  );

  async function createFeaturedWant(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("featured");
    await runAction(async () => {
      const placement = await postJson<FeaturedWantPlacement>(
        `/api/v1/monetization/wants/${encodeURIComponent(featuredForm.want_identifier.trim())}/featured`,
        {
          client_reference: getClientReference(),
          package: featuredForm.package,
          idempotency_key: `featured-${window.crypto.randomUUID()}`
        },
        "Featured Want intent failed."
      );
      setLastFeatured(placement);
      await refreshDashboard();
    });
  }

  async function createPriorityHunt(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("priority");
    await runAction(async () => {
      const placement = await postJson<PriorityHuntPlacement>(
        `/api/v1/monetization/wants/${encodeURIComponent(priorityForm.want_identifier.trim())}/priority-hunt`,
        {
          client_reference: getClientReference(),
          package: priorityForm.package,
          idempotency_key: `priority-${window.crypto.randomUUID()}`
        },
        "Priority Hunt intent failed."
      );
      setLastPriority(placement);
      await refreshDashboard();
    });
  }

  async function createPromotedOffer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("promoted");
    await runAction(async () => {
      const placement = await postJson<PromotedOfferPlacement>(
        `/api/v1/monetization/providers/${encodeURIComponent(
          promotedForm.provider_identifier.trim()
        )}/offers/${promotedForm.offer_id.trim()}/promotion`,
        {
          client_reference: getClientReference(),
          package: promotedForm.package,
          idempotency_key: `promoted-${window.crypto.randomUUID()}`
        },
        "Promoted Offer intent failed."
      );
      setLastPromoted(placement);
      await refreshDashboard();
    });
  }

  async function createFinderPro(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("finderPro");
    await runAction(async () => {
      const subscription = await postJson<FinderProSubscription>(
        "/api/v1/monetization/finders/pro",
        {
          client_reference: getClientReference(),
          tier: finderTier,
          idempotency_key: `finder-pro-${window.crypto.randomUUID()}`
        },
        "Finder Pro intent failed."
      );
      setLastFinderPro(subscription);
      await refreshDashboard();
    });
  }

  async function createReferralCode(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("referralCode");
    await runAction(async () => {
      const referralCode = await postJson<ReferralCode>(
        "/api/v1/monetization/referrals/codes",
        {
          owner_client_reference: referralForm.owner_client_reference || getClientReference(),
          owner_role: referralForm.owner_role,
          code: referralForm.code || null,
          reward_amount: referralForm.reward_amount,
          currency: "USD",
          idempotency_key: `referral-code-${window.crypto.randomUUID()}`
        },
        "Referral code failed."
      );
      setLastReferralCode(referralCode);
      setAttributionForm((current) => ({ ...current, code: referralCode.code }));
      await refreshDashboard();
    });
  }

  async function attributeReferral(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("referral");
    await runAction(async () => {
      const attribution = await postJson<ReferralAttribution>(
        "/api/v1/monetization/referrals/attributions",
        {
          code: attributionForm.code,
          referred_client_reference: attributionForm.referred_client_reference,
          referred_role: attributionForm.referred_role,
          idempotency_key: `referral-attribution-${window.crypto.randomUUID()}`,
          metadata: {}
        },
        "Referral attribution failed."
      );
      setLastReferral(attribution);
      await refreshDashboard();
    });
  }

  async function createSponsoredHunt(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPendingAction("sponsor");
    await runAction(async () => {
      const placement = await postJson<SponsoredHuntPlacement>(
        `/api/v1/monetization/wants/${encodeURIComponent(
          sponsorForm.want_identifier.trim()
        )}/sponsored-hunt`,
        {
          sponsor_reference: sponsorForm.sponsor_reference || getClientReference(),
          sponsor_name: sponsorForm.sponsor_name,
          package: sponsorForm.package,
          idempotency_key: `sponsor-${window.crypto.randomUUID()}`
        },
        "Sponsored Hunt intent failed."
      );
      setLastSponsor(placement);
      await refreshDashboard();
    });
  }

  async function runAction(action: () => Promise<void>) {
    setError(null);
    try {
      await action();
    } catch (actionError) {
      setError(actionError instanceof Error ? actionError.message : "Action failed.");
    } finally {
      setPendingAction(null);
    }
  }

  async function refreshDashboard() {
    const response = await fetch(
      `${BROWSER_MONETIZATION_API_BASE_URL}/api/v1/monetization/dashboard`
    );
    const payload = await readJsonOrThrow<MonetizationDashboard>(
      response,
      "Monetization refresh failed."
    );
    setDashboard(payload);
  }

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">
            Monetization
          </p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Growth products</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          {formatMoney(dashboard.revenue_intent_total, dashboard.currency)} intent
        </span>
      </div>

      <section className="mb-6 grid gap-4 md:grid-cols-4">
        <MetricCard
          icon={<BadgeDollarSign aria-hidden="true" size={19} />}
          label="Revenue intent"
          value={formatMoney(dashboard.revenue_intent_total, dashboard.currency)}
        />
        <MetricCard
          icon={<Star aria-hidden="true" size={19} />}
          label="Featured"
          value={String(dashboard.active_featured_wants)}
        />
        <MetricCard
          icon={<Zap aria-hidden="true" size={19} />}
          label="Promotions"
          value={String(dashboard.active_priority_hunts + dashboard.active_promoted_offers)}
        />
        <MetricCard
          icon={<Handshake aria-hidden="true" size={19} />}
          label="Referrals"
          value={String(dashboard.referral_attributions)}
        />
      </section>

      <section className="mb-6 rounded-lg border border-line bg-white p-5">
        <div className="flex items-center gap-2 text-signal">
          <ShieldCheck aria-hidden="true" size={20} />
          <h2 className="text-lg font-semibold text-ink">Integrity policy</h2>
        </div>
        <div className="mt-4 grid gap-3 text-sm text-neutral-700 md:grid-cols-3">
          <PolicyFlag
            active={Boolean(integrityPolicy.paid_surface_is_disclosed)}
            label="Disclosed"
          />
          <PolicyFlag
            active={Boolean(integrityPolicy.does_not_modify_fit_score)}
            label="Fit score preserved"
          />
          <PolicyFlag
            active={Boolean(integrityPolicy.does_not_modify_reputation_score)}
            label="Reputation preserved"
          />
        </div>
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <section className="grid gap-4 content-start">
          <ActionCard icon={<Star aria-hidden="true" size={20} />} title="Featured Want">
            <form className="grid gap-4" onSubmit={createFeaturedWant}>
              <TextInput
                label="Want slug"
                required
                value={featuredForm.want_identifier}
                onChange={(value) =>
                  setFeaturedForm((current) => ({ ...current, want_identifier: value }))
                }
              />
              <PackageSelect
                label="Package"
                pricing={pricing}
                productType="featured_want"
                value={featuredForm.package}
                onChange={(value) => setFeaturedForm((current) => ({ ...current, package: value }))}
              />
              <SubmitButton active={pendingAction === "featured"} label="Create Featured Intent" />
            </form>
          </ActionCard>

          <ActionCard icon={<Rocket aria-hidden="true" size={20} />} title="Priority Hunt">
            <form className="grid gap-4" onSubmit={createPriorityHunt}>
              <TextInput
                label="Want slug"
                required
                value={priorityForm.want_identifier}
                onChange={(value) =>
                  setPriorityForm((current) => ({ ...current, want_identifier: value }))
                }
              />
              <PackageSelect
                label="Package"
                pricing={pricing}
                productType="priority_hunt"
                value={priorityForm.package}
                onChange={(value) => setPriorityForm((current) => ({ ...current, package: value }))}
              />
              <SubmitButton active={pendingAction === "priority"} label="Create Priority Intent" />
            </form>
          </ActionCard>

          <ActionCard icon={<Megaphone aria-hidden="true" size={20} />} title="Promoted Offer">
            <form className="grid gap-4" onSubmit={createPromotedOffer}>
              <TextInput
                label="Provider slug"
                required
                value={promotedForm.provider_identifier}
                onChange={(value) =>
                  setPromotedForm((current) => ({ ...current, provider_identifier: value }))
                }
              />
              <TextInput
                label="Offer id"
                required
                value={promotedForm.offer_id}
                onChange={(value) =>
                  setPromotedForm((current) => ({ ...current, offer_id: value }))
                }
              />
              <PackageSelect
                label="Package"
                pricing={pricing}
                productType="promoted_offer"
                value={promotedForm.package}
                onChange={(value) => setPromotedForm((current) => ({ ...current, package: value }))}
              />
              <SubmitButton active={pendingAction === "promoted"} label="Create Promotion Intent" />
            </form>
          </ActionCard>

          <ActionCard icon={<Sparkles aria-hidden="true" size={20} />} title="Finder Pro">
            <form className="grid gap-4" onSubmit={createFinderPro}>
              <label className="grid gap-2 text-sm font-semibold text-ink">
                Tier
                <select
                  className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
                  value={finderTier}
                  onChange={(event) => setFinderTier(event.target.value)}
                >
                  <option value="finder_pro">Finder Pro</option>
                  <option value="finder_team">Finder Team</option>
                </select>
              </label>
              <SubmitButton
                active={pendingAction === "finderPro"}
                label="Create Finder Pro Intent"
              />
            </form>
          </ActionCard>

          <ActionCard icon={<Handshake aria-hidden="true" size={20} />} title="Referrals">
            <form className="grid gap-4" onSubmit={createReferralCode}>
              <TextInput
                label="Owner reference"
                value={referralForm.owner_client_reference}
                onChange={(value) =>
                  setReferralForm((current) => ({ ...current, owner_client_reference: value }))
                }
              />
              <TextInput
                label="Referral code"
                value={referralForm.code}
                onChange={(value) => setReferralForm((current) => ({ ...current, code: value }))}
              />
              <TextInput
                label="Reward amount"
                type="number"
                value={referralForm.reward_amount}
                onChange={(value) =>
                  setReferralForm((current) => ({ ...current, reward_amount: value }))
                }
              />
              <SubmitButton
                active={pendingAction === "referralCode"}
                label="Create Referral Code"
              />
            </form>
            <form
              className="mt-5 grid gap-4 border-t border-line pt-5"
              onSubmit={attributeReferral}
            >
              <TextInput
                label="Code"
                required
                value={attributionForm.code}
                onChange={(value) => setAttributionForm((current) => ({ ...current, code: value }))}
              />
              <TextInput
                label="Referred reference"
                required
                value={attributionForm.referred_client_reference}
                onChange={(value) =>
                  setAttributionForm((current) => ({
                    ...current,
                    referred_client_reference: value
                  }))
                }
              />
              <SubmitButton active={pendingAction === "referral"} label="Attribute Referral" />
            </form>
          </ActionCard>

          <ActionCard
            icon={<BadgeDollarSign aria-hidden="true" size={20} />}
            title="Sponsored Hunt"
          >
            <form className="grid gap-4" onSubmit={createSponsoredHunt}>
              <TextInput
                label="Want slug"
                required
                value={sponsorForm.want_identifier}
                onChange={(value) =>
                  setSponsorForm((current) => ({ ...current, want_identifier: value }))
                }
              />
              <TextInput
                label="Sponsor name"
                required
                value={sponsorForm.sponsor_name}
                onChange={(value) =>
                  setSponsorForm((current) => ({ ...current, sponsor_name: value }))
                }
              />
              <TextInput
                label="Sponsor reference"
                value={sponsorForm.sponsor_reference}
                onChange={(value) =>
                  setSponsorForm((current) => ({ ...current, sponsor_reference: value }))
                }
              />
              <PackageSelect
                label="Package"
                pricing={pricing}
                productType="sponsored_hunt"
                value={sponsorForm.package}
                onChange={(value) => setSponsorForm((current) => ({ ...current, package: value }))}
              />
              <SubmitButton active={pendingAction === "sponsor"} label="Create Sponsored Intent" />
            </form>
          </ActionCard>
        </section>

        <section className="grid gap-4 content-start">
          <SummaryCard title="Recent featured Wants">
            {dashboard.recent_featured_wants.map((summary) => (
              <div key={summary.placement.id} className="rounded-md border border-line p-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-normal text-neutral-600">
                      {summary.placement.disclosure_label}
                    </p>
                    <h3 className="mt-1 text-base font-semibold text-ink">{summary.want.title}</h3>
                  </div>
                  <span className="text-sm font-semibold text-ink">
                    {formatMoney(summary.placement.price, summary.placement.currency)}
                  </span>
                </div>
              </div>
            ))}
            {dashboard.recent_featured_wants.length === 0 ? (
              <EmptyText text="No featured intents yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Priority and sponsored Hunts">
            {[...dashboard.recent_priority_hunts, ...dashboard.recent_sponsored_hunts].map(
              (placement) => (
                <div key={placement.id} className="rounded-md border border-line p-4">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <span className="text-sm font-semibold text-ink">
                      {placement.package.replaceAll("_", " ")}
                    </span>
                    <span className="text-sm text-neutral-700">
                      {formatMoney(placement.price, placement.currency)}
                    </span>
                  </div>
                  <p className="mt-2 text-sm text-neutral-700">
                    {placement.disclosure_label}, {placement.checkout_status.replaceAll("_", " ")}
                  </p>
                </div>
              )
            )}
            {dashboard.recent_priority_hunts.length + dashboard.recent_sponsored_hunts.length ===
            0 ? (
              <EmptyText text="No priority or sponsored hunt intents yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Promoted Offers">
            {dashboard.recent_promoted_offers.map((placement) => (
              <div key={placement.id} className="rounded-md border border-line p-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <span className="break-all text-sm font-semibold text-ink">
                    {placement.offer_id}
                  </span>
                  <span className="text-sm text-neutral-700">
                    {formatMoney(placement.price, placement.currency)}
                  </span>
                </div>
                <p className="mt-2 text-sm text-neutral-700">
                  {placement.disclosure_label}, fit score preserved
                </p>
              </div>
            ))}
            {dashboard.recent_promoted_offers.length === 0 ? (
              <EmptyText text="No promoted offer intents yet." />
            ) : null}
          </SummaryCard>

          <SummaryCard title="Referral codes">
            {dashboard.recent_referral_codes.map((referralCode) => (
              <div key={referralCode.id} className="rounded-md border border-line p-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <span className="text-sm font-semibold text-ink">{referralCode.code}</span>
                  <span className="text-sm text-neutral-700">{referralCode.usage_count} uses</span>
                </div>
                <p className="mt-2 text-sm text-neutral-700">
                  {formatMoney(referralCode.reward_amount, referralCode.currency)}{" "}
                  {referralCode.reward_type.replaceAll("_", " ")}
                </p>
              </div>
            ))}
            {dashboard.recent_referral_codes.length === 0 ? (
              <EmptyText text="No referral codes yet." />
            ) : null}
          </SummaryCard>
        </section>
      </div>

      {error ? <p className="mt-4 text-sm font-semibold text-berry">{error}</p> : null}
      {lastFeatured ? (
        <ResultText text={`Featured Want intent ${lastFeatured.checkout_status}.`} />
      ) : null}
      {lastPriority ? (
        <ResultText text={`Priority Hunt intent ${lastPriority.checkout_status}.`} />
      ) : null}
      {lastPromoted ? (
        <ResultText text={`Promoted Offer intent ${lastPromoted.checkout_status}.`} />
      ) : null}
      {lastFinderPro ? (
        <ResultText
          text={`Finder Pro ${lastFinderPro.tier.replaceAll("_", " ")} intent created.`}
        />
      ) : null}
      {lastReferralCode ? (
        <ResultText text={`Referral code ${lastReferralCode.code} created.`} />
      ) : null}
      {lastReferral ? <ResultText text={`Referral attribution ${lastReferral.status}.`} /> : null}
      {lastSponsor ? (
        <ResultText text={`Sponsored Hunt intent ${lastSponsor.checkout_status}.`} />
      ) : null}
    </div>
  );
}

function ActionCard({
  icon,
  title,
  children
}: Readonly<{ icon: React.ReactNode; title: string; children: React.ReactNode }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-5">
      <div className="mb-4 flex items-center gap-2 text-signal">
        {icon}
        <h2 className="text-lg font-semibold text-ink">{title}</h2>
      </div>
      {children}
    </article>
  );
}

function SummaryCard({ title, children }: Readonly<{ title: string; children: React.ReactNode }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-5">
      <h2 className="text-lg font-semibold text-ink">{title}</h2>
      <div className="mt-4 grid gap-3">{children}</div>
    </article>
  );
}

function MetricCard({
  icon,
  label,
  value
}: Readonly<{ icon: React.ReactNode; label: string; value: string }>) {
  return (
    <article className="rounded-lg border border-line bg-white p-4">
      <div className="flex items-center gap-2 text-signal">
        {icon}
        <span className="text-sm font-semibold text-neutral-700">{label}</span>
      </div>
      <p className="mt-3 text-2xl font-semibold text-ink">{value}</p>
    </article>
  );
}

function TextInput({
  label,
  value,
  onChange,
  required = false,
  type = "text"
}: Readonly<{
  label: string;
  value: string;
  onChange: (value: string) => void;
  required?: boolean;
  type?: string;
}>) {
  return (
    <label className="grid gap-2 text-sm font-semibold text-ink">
      {label}
      <input
        className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
        required={required}
        step={type === "number" ? "0.01" : undefined}
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    </label>
  );
}

function PackageSelect({
  label,
  pricing,
  productType,
  value,
  onChange
}: Readonly<{
  label: string;
  pricing: PricingPackage[];
  productType: string;
  value: string;
  onChange: (value: string) => void;
}>) {
  const options = pricing.filter((item) => item.product_type === productType);
  return (
    <label className="grid gap-2 text-sm font-semibold text-ink">
      {label}
      <select
        className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      >
        {options.map((item) => (
          <option key={item.package} value={item.package}>
            {item.label} {formatMoney(item.price, item.currency)}
          </option>
        ))}
      </select>
    </label>
  );
}

function SubmitButton({ active, label }: Readonly<{ active: boolean; label: string }>) {
  return (
    <button
      className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
      disabled={active}
      type="submit"
    >
      {active ? <Loader2 aria-hidden="true" className="animate-spin" size={18} /> : null}
      {label}
    </button>
  );
}

function PolicyFlag({ active, label }: Readonly<{ active: boolean; label: string }>) {
  return (
    <span className="inline-flex min-h-10 items-center gap-2 rounded-md bg-paper px-3 py-2 font-semibold text-ink">
      <ShieldCheck
        aria-hidden="true"
        className={active ? "text-signal" : "text-neutral-400"}
        size={16}
      />
      {label}
    </span>
  );
}

function EmptyText({ text }: Readonly<{ text: string }>) {
  return <p className="text-sm leading-6 text-neutral-700">{text}</p>;
}

function ResultText({ text }: Readonly<{ text: string }>) {
  return <p className="mt-2 text-sm font-semibold text-neutral-700">{text}</p>;
}

async function postJson<T>(
  path: string,
  body: Record<string, unknown>,
  fallback: string
): Promise<T> {
  const response = await fetch(`${BROWSER_MONETIZATION_API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body)
  });
  return readJsonOrThrow<T>(response, fallback);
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

function formatMoney(value: string, currency: string) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0
  }).format(Number(value));
}

function makeIntegrityFallback() {
  return {
    paid_surface_is_disclosed: true,
    does_not_modify_fit_score: true,
    does_not_modify_reputation_score: true
  };
}
