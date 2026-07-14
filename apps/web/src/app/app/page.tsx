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
import { WantedLogo } from "@/components/wanted-logo";

type Panel = {
  title: string;
  icon: React.ReactNode;
  description: string;
  group: "market" | "growth" | "ops";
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
    group: "market",
    href: "/app/discover"
  },
  {
    title: "Create Want",
    icon: <PlusCircle aria-hidden="true" size={22} />,
    description: "Create a universal Want using category requirement schemas.",
    group: "market",
    href: "/app/create-want"
  },
  {
    title: "Hunts",
    icon: <Bell aria-hidden="true" size={22} />,
    description: "Join active Hunts and submit evidence-backed Matches.",
    group: "market",
    href: "/app/hunts"
  },
  {
    title: "Providers",
    icon: <BriefcaseBusiness aria-hidden="true" size={22} />,
    description: "Create Provider profiles, submit Offers, and request lead unlocks.",
    group: "market",
    href: "/app/providers"
  },
  {
    title: "Demand",
    icon: <GitBranch aria-hidden="true" size={22} />,
    description: "Track I Want This Too joins, derived Wants, and buying groups.",
    group: "market",
    href: "/app/demand"
  },
  {
    title: "Rewards",
    icon: <Trophy aria-hidden="true" size={22} />,
    description: "Create bounties, queue payouts, record outcomes, and rank Finders.",
    group: "growth",
    href: "/app/rewards"
  },
  {
    title: "Growth",
    icon: <Megaphone aria-hidden="true" size={22} />,
    description: "Manage featured Wants, promotions, Finder Pro, referrals, and sponsorships.",
    group: "growth",
    href: "/app/monetization"
  },
  {
    title: "Operations",
    icon: <ShieldCheck aria-hidden="true" size={22} />,
    description: "Operate messaging, notifications, moderation, verification, and economics.",
    group: "ops",
    href: "/app/operations"
  },
  {
    title: "Beta",
    icon: <Rocket aria-hidden="true" size={22} />,
    description: "Track production readiness, analytics, backup drills, and beta access.",
    group: "ops",
    href: "/app/production"
  },
  {
    title: "Expansion",
    icon: <Network aria-hidden="true" size={22} />,
    description: "Plan categories, data partnerships, enterprise demand, and AI economics.",
    group: "growth",
    href: "/app/expansion"
  },
  {
    title: "Messages",
    icon: <MessageSquare aria-hidden="true" size={22} />,
    description: "Conversations will be added after marketplace primitives exist.",
    group: "ops"
  },
  {
    title: "Profile",
    icon: <UserRound aria-hidden="true" size={22} />,
    description: "Role-specific profile foundations are ready for auth integration.",
    group: "ops"
  },
  {
    title: "Foundation",
    icon: <Boxes aria-hidden="true" size={22} />,
    description: "Roles, launch categories, and requirement schema records are available.",
    group: "ops",
    href: "/app/foundation"
  }
];

const groups = [
  {
    key: "market",
    label: "Marketplace loop",
    description: "Demand creation, discovery, human hunting, provider response, and clustering."
  },
  {
    key: "growth",
    label: "Revenue and expansion",
    description: "Bounties, paid growth surfaces, enterprise packaging, and demand intelligence."
  },
  {
    key: "ops",
    label: "Trust and readiness",
    description: "Operations, beta readiness, foundations, and future account surfaces."
  }
] as const;

export default function AppShellPage() {
  return (
    <div className="mx-auto max-w-7xl px-5 py-8 sm:px-8 lg:px-10">
      <div className="mb-8 grid gap-6 rounded-[1.5rem] border border-line/80 bg-white/72 p-6 shadow-panel lg:grid-cols-[1fr_auto] lg:items-end">
        <div>
          <WantedLogo href={null} size="md" showTagline />
          <p className="mt-6 text-sm font-semibold uppercase tracking-normal text-signal">
            Workspace
          </p>
          <h1 className="mt-2 text-4xl font-black leading-tight text-ink">
            Build the demand network from one place.
          </h1>
          <p className="mt-3 max-w-3xl text-sm leading-6 text-neutral-700">
            Iterations 1-12+ are grouped by the operating loop they support, so the product stays
            easier to scan as the platform grows.
          </p>
        </div>
        <span className="w-fit rounded-lg border border-line bg-paper px-3 py-2 text-sm font-semibold text-neutral-700">
          Auth deferred
        </span>
      </div>

      <section className="grid gap-8">
        {groups.map((group) => (
          <section key={group.key}>
            <div className="mb-3 flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <h2 className="text-lg font-bold text-ink">{group.label}</h2>
                <p className="mt-1 max-w-3xl text-sm leading-6 text-neutral-700">
                  {group.description}
                </p>
              </div>
            </div>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
              {panels
                .filter((panel) => panel.group === group.key)
                .map((panel) =>
                  panel.href ? (
                    <Link key={panel.title} href={panel.href}>
                      <EmptyState
                        icon={panel.icon}
                        title={panel.title}
                        description={panel.description}
                      />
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
            </div>
          </section>
        ))}
      </section>
    </div>
  );
}
