import { StatusView } from "@/components/status-view";
import { getSystemStatus } from "@/lib/system-status";

export const dynamic = "force-dynamic";

export default async function StatusPage() {
  const status = await getSystemStatus();

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8 lg:px-10">
      <StatusView status={status} />
    </div>
  );
}
