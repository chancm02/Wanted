"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import { CheckCircle2, Loader2, Send } from "lucide-react";
import type { Category } from "@/lib/foundation";
import type { RequirementDefinition, RequirementSchema, WantCreateResult } from "@/lib/wants";

type CreateWantFormProps = {
  categories: Category[];
};

type FormState = {
  category_slug: string;
  title: string;
  original_request: string;
  description: string;
  success_criteria: string;
  status: "draft" | "published";
  visibility: "public" | "private" | "invite_only";
  want_type: "sourcing_request" | "buying_group_interest" | "research_request";
  budget_max: string;
  currency: string;
  purchase_readiness: "researching" | "ready" | "funded" | "just_browsing";
  location_label: string;
  search_radius_miles: string;
  remote_allowed: boolean;
  shipping_allowed: boolean;
  urgency: "low" | "normal" | "high" | "urgent";
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export function CreateWantForm({ categories }: Readonly<CreateWantFormProps>) {
  const [form, setForm] = useState<FormState>({
    category_slug: categories[0]?.slug ?? "",
    title: "",
    original_request: "",
    description: "",
    success_criteria: "",
    status: "draft",
    visibility: "public",
    want_type: "sourcing_request",
    budget_max: "",
    currency: "USD",
    purchase_readiness: "researching",
    location_label: "",
    search_radius_miles: "",
    remote_allowed: false,
    shipping_allowed: true,
    urgency: "normal"
  });
  const [schema, setSchema] = useState<RequirementSchema | null>(null);
  const [requirementValues, setRequirementValues] = useState<Record<string, string>>({});
  const [schemaError, setSchemaError] = useState<{
    categorySlug: string;
    message: string;
  } | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<WantCreateResult | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);

  useEffect(() => {
    if (!form.category_slug) {
      return;
    }

    let cancelled = false;

    fetch(`${API_BASE_URL}/api/v1/categories/${form.category_slug}/requirement-schema`)
      .then(async (response) => {
        if (!response.ok) {
          throw new Error("Requirement schema unavailable.");
        }
        return (await response.json()) as RequirementSchema;
      })
      .then((payload) => {
        if (!cancelled) {
          setSchema(payload);
          setSchemaError(null);
          setRequirementValues({});
        }
      })
      .catch((schemaError: unknown) => {
        if (!cancelled) {
          setSchema(null);
          setSchemaError({
            categorySlug: form.category_slug,
            message: schemaError instanceof Error ? schemaError.message : "Schema load failed."
          });
        }
      });

    return () => {
      cancelled = true;
    };
  }, [form.category_slug]);

  const activeSchema = schema?.category_slug === form.category_slug ? schema : null;
  const activeSchemaError =
    schemaError?.categorySlug === form.category_slug ? schemaError.message : null;
  const isLoadingSchema = Boolean(form.category_slug && !activeSchema && !activeSchemaError);

  const sortedDefinitions = useMemo(
    () =>
      [...(activeSchema?.definitions ?? [])].sort(
        (left, right) => left.sort_order - right.sort_order
      ),
    [activeSchema]
  );

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setResult(null);
    setSubmitError(null);

    const requirements = sortedDefinitions
      .map((definition) => ({
        field_key: definition.field_key,
        operator: definition.allowed_operators[0] ?? "equals",
        desired_value: requirementValues[definition.field_key],
        importance: definition.is_required ? "REQUIRED" : "PREFERRED"
      }))
      .filter(
        (requirement) => requirement.desired_value !== undefined && requirement.desired_value !== ""
      );

    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/wants`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          ...form,
          budget_max: form.budget_max || null,
          search_radius_miles: form.search_radius_miles || null,
          location_label: form.location_label || null,
          success_criteria: form.success_criteria || null,
          requirements
        })
      });

      if (!response.ok) {
        const payload = (await response.json()) as { error?: { message?: string } };
        throw new Error(payload.error?.message ?? "Want could not be created.");
      }

      setResult((await response.json()) as WantCreateResult);
    } catch (submitError) {
      setSubmitError(
        submitError instanceof Error ? submitError.message : "Want could not be created."
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  if (categories.length === 0) {
    return (
      <section className="rounded-lg border border-line bg-white p-5">
        <h2 className="text-lg font-semibold text-ink">Create Want</h2>
        <p className="mt-2 text-sm text-neutral-700">Categories are unavailable.</p>
      </section>
    );
  }

  return (
    <form className="grid gap-5 lg:grid-cols-[0.8fr_1.2fr]" onSubmit={handleSubmit}>
      <section className="rounded-lg border border-line bg-white p-5">
        <h2 className="text-lg font-semibold text-ink">Want basics</h2>
        <div className="mt-4 grid gap-4">
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Category
            <select
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              value={form.category_slug}
              onChange={(event) =>
                setForm((current) => ({ ...current, category_slug: event.target.value }))
              }
            >
              {categories.map((category) => (
                <option key={category.slug} value={category.slug}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>

          <label className="grid gap-2 text-sm font-semibold text-ink">
            Title
            <input
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              minLength={6}
              required
              value={form.title}
              onChange={(event) =>
                setForm((current) => ({ ...current, title: event.target.value }))
              }
            />
          </label>

          <label className="grid gap-2 text-sm font-semibold text-ink">
            Original request
            <textarea
              className="min-h-28 rounded-md border border-line p-3 text-sm font-normal"
              minLength={10}
              required
              value={form.original_request}
              onChange={(event) =>
                setForm((current) => ({ ...current, original_request: event.target.value }))
              }
            />
          </label>

          <label className="grid gap-2 text-sm font-semibold text-ink">
            Description
            <textarea
              className="min-h-32 rounded-md border border-line p-3 text-sm font-normal"
              minLength={10}
              required
              value={form.description}
              onChange={(event) =>
                setForm((current) => ({ ...current, description: event.target.value }))
              }
            />
          </label>

          <label className="grid gap-2 text-sm font-semibold text-ink">
            Success criteria
            <textarea
              className="min-h-24 rounded-md border border-line p-3 text-sm font-normal"
              value={form.success_criteria}
              onChange={(event) =>
                setForm((current) => ({ ...current, success_criteria: event.target.value }))
              }
            />
          </label>
        </div>
      </section>

      <section className="rounded-lg border border-line bg-white p-5">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <h2 className="text-lg font-semibold text-ink">Structured requirements</h2>
          {isLoadingSchema ? (
            <span className="inline-flex items-center gap-2 text-sm text-neutral-700">
              <Loader2 aria-hidden="true" className="animate-spin" size={16} />
              Loading
            </span>
          ) : null}
        </div>

        <div className="mt-4 grid gap-4 md:grid-cols-2">
          {sortedDefinitions.map((definition) => (
            <RequirementField
              key={definition.field_key}
              definition={definition}
              value={requirementValues[definition.field_key] ?? ""}
              onChange={(value) =>
                setRequirementValues((current) => ({ ...current, [definition.field_key]: value }))
              }
            />
          ))}
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-3">
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Maximum budget
            <input
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              min="0"
              step="0.01"
              type="number"
              value={form.budget_max}
              onChange={(event) =>
                setForm((current) => ({ ...current, budget_max: event.target.value }))
              }
            />
          </label>
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Location
            <input
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              value={form.location_label}
              onChange={(event) =>
                setForm((current) => ({ ...current, location_label: event.target.value }))
              }
            />
          </label>
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Urgency
            <select
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              value={form.urgency}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  urgency: event.target.value as FormState["urgency"]
                }))
              }
            >
              <option value="low">Low</option>
              <option value="normal">Normal</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </label>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-3">
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Status
            <select
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              value={form.status}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  status: event.target.value as FormState["status"]
                }))
              }
            >
              <option value="draft">Draft</option>
              <option value="published">Published</option>
            </select>
          </label>
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Visibility
            <select
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              value={form.visibility}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  visibility: event.target.value as FormState["visibility"]
                }))
              }
            >
              <option value="public">Public</option>
              <option value="private">Private</option>
              <option value="invite_only">Invite only</option>
            </select>
          </label>
          <label className="grid gap-2 text-sm font-semibold text-ink">
            Readiness
            <select
              className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
              value={form.purchase_readiness}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  purchase_readiness: event.target.value as FormState["purchase_readiness"]
                }))
              }
            >
              <option value="researching">Researching</option>
              <option value="ready">Ready</option>
              <option value="funded">Funded</option>
              <option value="just_browsing">Just browsing</option>
            </select>
          </label>
        </div>

        <div className="mt-5 flex flex-wrap items-center gap-4">
          <label className="inline-flex items-center gap-2 text-sm font-semibold text-ink">
            <input
              checked={form.remote_allowed}
              type="checkbox"
              onChange={(event) =>
                setForm((current) => ({ ...current, remote_allowed: event.target.checked }))
              }
            />
            Remote allowed
          </label>
          <label className="inline-flex items-center gap-2 text-sm font-semibold text-ink">
            <input
              checked={form.shipping_allowed}
              type="checkbox"
              onChange={(event) =>
                setForm((current) => ({ ...current, shipping_allowed: event.target.checked }))
              }
            />
            Shipping allowed
          </label>
        </div>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center">
          <button
            className="inline-flex min-h-11 items-center justify-center gap-2 rounded-md bg-ink px-5 py-3 text-sm font-semibold text-white disabled:opacity-60"
            disabled={isSubmitting || !activeSchema}
            type="submit"
          >
            {isSubmitting ? (
              <Loader2 aria-hidden="true" className="animate-spin" size={18} />
            ) : (
              <Send aria-hidden="true" size={18} />
            )}
            Create Want
          </button>
          {(activeSchemaError ?? submitError) ? (
            <p className="text-sm font-semibold text-berry">{activeSchemaError ?? submitError}</p>
          ) : null}
          {result ? (
            <p className="inline-flex items-center gap-2 text-sm font-semibold text-signal">
              <CheckCircle2 aria-hidden="true" size={18} />
              Created {result.slug}
            </p>
          ) : null}
        </div>
      </section>
    </form>
  );
}

function RequirementField({
  definition,
  value,
  onChange
}: Readonly<{
  definition: RequirementDefinition;
  value: string;
  onChange: (value: string) => void;
}>) {
  const label = `${definition.display_label}${definition.is_required ? " *" : ""}`;

  if (definition.data_type === "enum") {
    return (
      <label className="grid gap-2 text-sm font-semibold text-ink">
        {label}
        <select
          className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
          value={value}
          onChange={(event) => onChange(event.target.value)}
        >
          <option value="">Any</option>
          {definition.allowed_values.map((allowedValue) => (
            <option key={String(allowedValue)} value={String(allowedValue)}>
              {String(allowedValue)}
            </option>
          ))}
        </select>
      </label>
    );
  }

  if (definition.data_type === "boolean") {
    return (
      <label className="grid gap-2 text-sm font-semibold text-ink">
        {label}
        <select
          className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
          value={value}
          onChange={(event) => onChange(event.target.value)}
        >
          <option value="">Any</option>
          <option value="true">Yes</option>
          <option value="false">No</option>
        </select>
      </label>
    );
  }

  const inputType = ["integer", "number", "money"].includes(definition.data_type)
    ? "number"
    : "text";

  return (
    <label className="grid gap-2 text-sm font-semibold text-ink">
      {label}
      <input
        className="min-h-11 rounded-md border border-line px-3 text-sm font-normal"
        step={definition.data_type === "integer" ? "1" : "0.01"}
        type={inputType}
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    </label>
  );
}
