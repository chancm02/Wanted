import { notFound } from "next/navigation";
import { WantPageView } from "@/components/want-page-view";
import { getWantPage } from "@/lib/wants";

export const dynamic = "force-dynamic";

type WorkspaceWantPageProps = {
  params: Promise<{
    slug: string;
  }>;
};

export default async function WorkspaceWantPage({ params }: Readonly<WorkspaceWantPageProps>) {
  const { slug } = await params;
  const page = await getWantPage(slug);

  if (!page) {
    notFound();
  }

  return <WantPageView page={page} />;
}
