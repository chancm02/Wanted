import { HuntsView } from "@/components/hunts-view";
import { getHunts } from "@/lib/hunts";

export const dynamic = "force-dynamic";

export default async function HuntsPage() {
  const hunts = await getHunts();

  return <HuntsView hunts={hunts} />;
}
