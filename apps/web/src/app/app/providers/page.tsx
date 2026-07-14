import { ProvidersView } from "@/components/providers-view";
import { getProviderOpportunities } from "@/lib/providers";

export const dynamic = "force-dynamic";

export default async function ProvidersPage() {
  const opportunities = await getProviderOpportunities();

  return <ProvidersView opportunities={opportunities} />;
}
