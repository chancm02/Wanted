import { notFound } from "next/navigation";
import { HuntPageView } from "@/components/hunt-page-view";
import { getHuntPage } from "@/lib/hunts";

export const dynamic = "force-dynamic";

type HuntPageProps = {
  params: Promise<{
    slug: string;
  }>;
};

export default async function HuntPage({ params }: Readonly<HuntPageProps>) {
  const { slug } = await params;
  const page = await getHuntPage(slug);

  if (!page) {
    notFound();
  }

  return <HuntPageView page={page} />;
}
