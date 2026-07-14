import { ExpansionView } from "@/components/expansion-view";
import { getExpansionDashboard } from "@/lib/expansion";

export const dynamic = "force-dynamic";

export default async function ExpansionPage() {
  const dashboard = await getExpansionDashboard();

  return <ExpansionView dashboard={dashboard} />;
}
