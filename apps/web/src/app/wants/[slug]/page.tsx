import { notFound } from "next/navigation";
import { WantPageView } from "@/components/want-page-view";
import { getDemandForWant } from "@/lib/demand";
import { getWantPage } from "@/lib/wants";

export const dynamic = "force-dynamic";

type PublicWantPageProps = {
  params: Promise<{
    slug: string;
  }>;
};

export default async function PublicWantPage({ params }: Readonly<PublicWantPageProps>) {
  const { slug } = await params;
  const [page, demand] = await Promise.all([
    getWantPage(slug, { publicOnly: true }),
    getDemandForWant(slug)
  ]);

  if (!page) {
    notFound();
  }

  return <WantPageView demand={demand} page={page} />;
}
