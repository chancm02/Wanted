import type { ReactNode } from "react";

type EmptyStateProps = {
  icon: ReactNode;
  title: string;
  description: string;
};

export function EmptyState({ icon, title, description }: EmptyStateProps) {
  return (
    <article className="rounded-lg border border-line bg-white p-4">
      <div className="flex h-10 w-10 items-center justify-center rounded-md bg-paper text-signal">
        {icon}
      </div>
      <h2 className="mt-4 text-base font-semibold text-ink">{title}</h2>
      <p className="mt-2 text-sm leading-6 text-neutral-700">{description}</p>
    </article>
  );
}
