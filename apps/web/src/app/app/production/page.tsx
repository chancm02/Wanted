import { ProductionReadinessView } from "@/components/production-readiness-view";
import { getProductionReadinessDashboard } from "@/lib/production";

export const dynamic = "force-dynamic";

export default async function ProductionPage() {
  const dashboard = await getProductionReadinessDashboard();

  return <ProductionReadinessView dashboard={dashboard} />;
}
