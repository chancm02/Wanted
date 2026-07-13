"use client";

import { AlertTriangle } from "lucide-react";

export default function ErrorPage({
  error,
  reset
}: Readonly<{ error: Error & { digest?: string }; reset: () => void }>) {
  return (
    <div className="mx-auto flex min-h-[calc(100vh-72px)] max-w-3xl items-center px-5 py-10">
      <div className="rounded-lg border border-line bg-white p-6 shadow-panel">
        <AlertTriangle aria-hidden="true" className="text-amber" size={28} />
        <h1 className="mt-4 text-2xl font-semibold text-ink">Something needs attention</h1>
        <p className="mt-2 text-sm text-neutral-700">
          The page could not finish rendering. Request support can use this digest:
          <span className="ml-1 font-mono">{error.digest ?? "unavailable"}</span>
        </p>
        <button
          className="mt-5 rounded-md bg-ink px-4 py-2 text-sm font-semibold text-white"
          type="button"
          onClick={reset}
        >
          Try again
        </button>
      </div>
    </div>
  );
}
