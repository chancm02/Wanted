import { CreateWantForm } from "@/components/create-want-form";
import { getFoundationSnapshot } from "@/lib/foundation";

export const dynamic = "force-dynamic";

export default async function CreateWantPage() {
  const snapshot = await getFoundationSnapshot();

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6">
        <p className="text-sm font-semibold uppercase tracking-normal text-signal">
          Universal Want Engine
        </p>
        <h1 className="mt-2 text-3xl font-semibold text-ink">Create Want</h1>
      </div>
      <CreateWantForm categories={snapshot.categories} />
    </div>
  );
}
