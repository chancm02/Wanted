export default function LoadingPage() {
  return (
    <div className="mx-auto max-w-6xl px-5 py-10 sm:px-8 lg:px-10">
      <div className="h-8 w-48 animate-pulse rounded-md bg-line" />
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        <div className="h-32 animate-pulse rounded-lg bg-white" />
        <div className="h-32 animate-pulse rounded-lg bg-white" />
        <div className="h-32 animate-pulse rounded-lg bg-white" />
      </div>
    </div>
  );
}
