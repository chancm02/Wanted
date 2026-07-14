import { RewardsView } from "@/components/rewards-view";
import { getRewardsDashboard } from "@/lib/rewards";

export const dynamic = "force-dynamic";

export default async function RewardsPage() {
  const dashboard = await getRewardsDashboard();

  return <RewardsView dashboard={dashboard} />;
}
