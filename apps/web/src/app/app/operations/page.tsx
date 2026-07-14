import { OperationsView } from "@/components/operations-view";
import { getOperationsDashboard } from "@/lib/operations";

export const dynamic = "force-dynamic";

export default async function OperationsPage() {
  const dashboard = await getOperationsDashboard();

  return <OperationsView dashboard={dashboard} />;
}
