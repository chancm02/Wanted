import { DemandView } from "@/components/demand-view";
import { getDemandClusters } from "@/lib/demand";

export const dynamic = "force-dynamic";

export default async function DemandPage() {
  const clusters = await getDemandClusters();

  return <DemandView clusters={clusters} />;
}
