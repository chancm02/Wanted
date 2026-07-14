import type { ReactNode } from "react";

type EmptyStateProps = {
  icon: ReactNode;
  title: string;
  description: string;
};

export function EmptyState({ icon, title, description }: EmptyStateProps) {
  return (
    <article className="h-full rounded-lg border border-line/90 bg-white/92 p-5 shadow-[0_1px_0_rgba(17,19,24,0.03)] transition duration-200 hover:-translate-y-0.5 hover:border-signal/45 hover:shadow-panel">
      <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-paper text-signal ring-1 ring-line/70">
        {icon}
      </div>
      <h2 className="mt-4 text-base font-semibold text-ink">{title}</h2>
      <p className="mt-2 text-sm leading-6 text-neutral-700">{description}</p>
    </article>
  );
}
