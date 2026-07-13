import { CheckCircle2, CircleAlert, CircleDashed } from "lucide-react";
import type { SystemStatus } from "@/lib/system-status";

const statusStyles = {
  ok: "border-signal bg-white text-signal",
  ready: "border-signal bg-white text-signal",
  degraded: "border-amber bg-white text-amber",
  unavailable: "border-berry bg-white text-berry",
  unknown: "border-line bg-white text-neutral-700"
};

function statusIcon(status: string) {
  if (status === "ok" || status === "ready") {
    return <CheckCircle2 aria-hidden="true" size={20} />;
  }

  if (status === "unavailable" || status === "degraded") {
    return <CircleAlert aria-hidden="true" size={20} />;
  }

  return <CircleDashed aria-hidden="true" size={20} />;
}

export function StatusView({ status }: Readonly<{ status: SystemStatus }>) {
  const style = statusStyles[status.api.status] ?? statusStyles.unknown;

  return (
    <section>
      <div className="mb-6">
        <p className="text-sm font-semibold uppercase tracking-normal text-signal">
          Development system status
        </p>
        <h1 className="mt-2 text-3xl font-semibold text-ink">Service readiness</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-neutral-700">
          This page checks the web app and API readiness surface used by Compose smoke tests.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <article className="rounded-lg border border-signal bg-white p-5">
          <div className="flex items-center gap-3 text-signal">
            <CheckCircle2 aria-hidden="true" size={20} />
            <h2 className="text-base font-semibold">Web</h2>
          </div>
          <p className="mt-3 text-sm text-neutral-700">Next.js route rendering is available.</p>
        </article>

        <article className={`rounded-lg border p-5 ${style}`}>
          <div className="flex items-center gap-3">
            {statusIcon(status.api.status)}
            <h2 className="text-base font-semibold">API</h2>
          </div>
          <p className="mt-3 text-sm text-neutral-700">{status.api.message}</p>
        </article>
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-3">
        {status.checks.map((check) => (
          <article key={check.name} className="rounded-lg border border-line bg-white p-5">
            <div className="flex items-center justify-between gap-3">
              <h2 className="text-base font-semibold text-ink">{check.name}</h2>
              <span className="rounded-md bg-paper px-2 py-1 text-xs font-semibold text-neutral-700">
                {check.status}
              </span>
            </div>
            <p className="mt-3 text-sm leading-6 text-neutral-700">{check.detail}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
