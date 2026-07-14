import { MonetizationView } from "@/components/monetization-view";
import { getMonetizationDashboard, getPricingPackages } from "@/lib/monetization";

export const dynamic = "force-dynamic";

export default async function MonetizationPage() {
  const [dashboard, pricing] = await Promise.all([
    getMonetizationDashboard(),
    getPricingPackages()
  ]);

  return <MonetizationView dashboard={dashboard} pricing={pricing} />;
}
