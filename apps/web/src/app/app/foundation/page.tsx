import { FoundationView } from "@/components/foundation-view";
import { getFoundationSnapshot } from "@/lib/foundation";

export const dynamic = "force-dynamic";

export default async function FoundationPage() {
  const snapshot = await getFoundationSnapshot();

  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <FoundationView snapshot={snapshot} />
    </div>
  );
}
