import {
  Bell,
  Boxes,
  BriefcaseBusiness,
  Compass,
  GitBranch,
  Megaphone,
  MessageSquare,
  Network,
  PlusCircle,
  Rocket,
  ShieldCheck,
  Trophy,
  UserRound
} from "lucide-react";
import Link from "next/link";
import { EmptyState } from "@/components/empty-state";

type Panel = {
  title: string;
  icon: React.ReactNode;
  description: string;
  href?:
    | "/app/foundation"
    | "/app/create-want"
    | "/app/discover"
    | "/app/hunts"
    | "/app/providers"
    | "/app/demand"
    | "/app/rewards"
    | "/app/monetization"
    | "/app/operations"
    | "/app/production"
    | "/app/expansion";
};

const panels: Panel[] = [
  {
    title: "Discover",
    icon: <Compass aria-hidden="true" size={22} />,
    description: "Browse published public Wants and open demand pages.",
    href: "/app/discover"
  },
  {
    title: "Create Want",
    icon: <PlusCircle aria-hidden="true" size={22} />,
    description: "Create a universal Want using category requirement schemas.",
    href: "/app/create-want"
  },
  {
    title: "Hunts",
    icon: <Bell aria-hidden="true" size={22} />,
    description: "Join active Hunts and submit evidence-backed Matches.",
    href: "/app/hunts"
  },
  {
    title: "Providers",
    icon: <BriefcaseBusiness aria-hidden="true" size={22} />,
    description: "Create Provider profiles, submit Offers, and request lead unlocks.",
    href: "/app/providers"
  },
  {
    title: "Demand",
    icon: <GitBranch aria-hidden="true" size={22} />,
    description: "Track I Want This Too joins, derived Wants, and buying groups.",
    href: "/app/demand"
  },
  {
    title: "Rewards",
    icon: <Trophy aria-hidden="true" size={22} />,
    description: "Create bounties, queue payouts, record outcomes, and rank Finders.",
    href: "/app/rewards"
  },
  {
    title: "Growth",
    icon: <Megaphone aria-hidden="true" size={22} />,
    description: "Manage featured Wants, promotions, Finder Pro, referrals, and sponsorships.",
    href: "/app/monetization"
  },
  {
    title: "Operations",
    icon: <ShieldCheck aria-hidden="true" size={22} />,
    description: "Operate messaging, notifications, moderation, verification, and economics.",
    href: "/app/operations"
  },
  {
    title: "Beta",
    icon: <Rocket aria-hidden="true" size={22} />,
    description: "Track production readiness, analytics, backup drills, and beta access.",
    href: "/app/production"
  },
  {
    title: "Expansion",
    icon: <Network aria-hidden="true" size={22} />,
    description: "Plan categories, data partnerships, enterprise demand, and AI economics.",
    href: "/app/expansion"
  },
  {
    title: "Messages",
    icon: <MessageSquare aria-hidden="true" size={22} />,
    description: "Conversations will be added after marketplace primitives exist."
  },
  {
    title: "Profile",
    icon: <UserRound aria-hidden="true" size={22} />,
    description: "Role-specific profile foundations are ready for auth integration."
  },
  {
    title: "Foundation",
    icon: <Boxes aria-hidden="true" size={22} />,
    description: "Roles, launch categories, and requirement schema records are available.",
    href: "/app/foundation"
  }
];

export default function AppShellPage() {
  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-6 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-normal text-signal">
            Authenticated app placeholder
          </p>
          <h1 className="mt-2 text-3xl font-semibold text-ink">Wanted workspace</h1>
        </div>
        <span className="rounded-md border border-line bg-white px-3 py-2 text-sm text-neutral-700">
          Auth deferred
        </span>
      </div>
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-6">
        {panels.map((panel) =>
          panel.href ? (
            <Link key={panel.title} href={panel.href}>
              <EmptyState icon={panel.icon} title={panel.title} description={panel.description} />
            </Link>
          ) : (
            <EmptyState
              key={panel.title}
              icon={panel.icon}
              title={panel.title}
              description={panel.description}
            />
          )
        )}
      </section>
    </div>
  );
}
