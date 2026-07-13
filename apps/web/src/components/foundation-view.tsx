import { Boxes, CheckCircle2, ShieldCheck, UserRound } from "lucide-react";
import type { FoundationSnapshot } from "@/lib/foundation";

export function FoundationView({ snapshot }: Readonly<{ snapshot: FoundationSnapshot }>) {
  const metrics = [
    { label: "Roles", value: snapshot.status.roles },
    { label: "Categories", value: snapshot.status.active_categories },
    { label: "Schemas", value: snapshot.status.published_requirement_schemas },
    { label: "Fields", value: snapshot.status.requirement_definitions }
  ];

  return (
    <section>
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">
            Iteration 2 foundation
          </p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Identity and schema base</h1>
        </div>
        <span className="inline-flex w-fit items-center gap-2 rounded-md border border-line bg-white px-3 py-2 text-sm font-semibold text-neutral-700">
          <CheckCircle2 aria-hidden="true" className="text-signal" size={17} />
          {snapshot.available ? "API connected" : "API unavailable"}
        </span>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        {metrics.map((metric) => (
          <article key={metric.label} className="rounded-lg border border-line bg-white p-5">
            <p className="text-sm text-neutral-600">{metric.label}</p>
            <p className="mt-2 text-3xl font-semibold text-ink">{metric.value}</p>
          </article>
        ))}
      </div>

      <div className="mt-6 grid gap-5 lg:grid-cols-[0.9fr_1.1fr]">
        <article className="rounded-lg border border-line bg-white p-5">
          <div className="flex items-center gap-3">
            <UserRound aria-hidden="true" className="text-signal" size={22} />
            <h2 className="text-lg font-semibold text-ink">Participant roles</h2>
          </div>
          <div className="mt-4 grid gap-3">
            {snapshot.roles.map((role) => (
              <div key={role.role_key} className="rounded-md border border-line p-3">
                <div className="flex items-center justify-between gap-3">
                  <h3 className="text-sm font-semibold text-ink">{role.display_name}</h3>
                  <span className="rounded-md bg-paper px-2 py-1 text-xs font-semibold text-neutral-700">
                    {role.is_active ? "active" : "reserved"}
                  </span>
                </div>
                <p className="mt-2 text-sm leading-6 text-neutral-700">{role.description}</p>
              </div>
            ))}
          </div>
        </article>

        <article className="rounded-lg border border-line bg-white p-5">
          <div className="flex items-center gap-3">
            <Boxes aria-hidden="true" className="text-signal" size={22} />
            <h2 className="text-lg font-semibold text-ink">Launch categories</h2>
          </div>
          <div className="mt-4 grid gap-3">
            {snapshot.categories.map((category) => (
              <div key={category.slug} className="rounded-md border border-line p-3">
                <h3 className="text-sm font-semibold text-ink">{category.name}</h3>
                <p className="mt-2 text-sm leading-6 text-neutral-700">{category.description}</p>
              </div>
            ))}
          </div>
        </article>
      </div>

      <div className="mt-5 flex items-center gap-3 rounded-lg border border-line bg-white p-4 text-sm text-neutral-700">
        <ShieldCheck aria-hidden="true" className="shrink-0 text-signal" size={20} />
        <span>
          Profiles are role-specific, and category fields come from versioned requirement schemas.
        </span>
      </div>
    </section>
  );
}
