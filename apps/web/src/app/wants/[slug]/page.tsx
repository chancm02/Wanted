import { notFound } from "next/navigation";
import { WantPageView } from "@/components/want-page-view";
import { getWantPage } from "@/lib/wants";

export const dynamic = "force-dynamic";

type PublicWantPageProps = {
  params: Promise<{
    slug: string;
  }>;
};

export default async function PublicWantPage({ params }: Readonly<PublicWantPageProps>) {
  const { slug } = await params;
  const page = await getWantPage(slug, { publicOnly: true });

  if (!page) {
    notFound();
  }

  return <WantPageView page={page} />;
}
