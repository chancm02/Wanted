import { DiscoveryView } from "@/components/discovery-view";
import { getFoundationSnapshot } from "@/lib/foundation";
import { getDiscoveryWants } from "@/lib/wants";

export const dynamic = "force-dynamic";

type DiscoverPageProps = {
  searchParams?: Promise<{
    category?: string;
    q?: string;
  }>;
};

export default async function DiscoverPage({ searchParams }: Readonly<DiscoverPageProps>) {
  const params = await searchParams;
  const [snapshot, wants] = await Promise.all([
    getFoundationSnapshot(),
    getDiscoveryWants({
      categorySlug: params?.category,
      q: params?.q,
      limit: 50
    })
  ]);

  return <DiscoveryView categories={snapshot.categories} wants={wants} />;
}
