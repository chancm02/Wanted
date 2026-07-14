import {
  Activity,
  Bell,
  BriefcaseBusiness,
  Compass,
  GitBranch,
  LayoutDashboard,
  Megaphone,
  Network,
  PlusCircle,
  Rocket,
  ShieldCheck,
  Trophy
} from "lucide-react";
import Link from "next/link";
import { WantedLogo } from "@/components/wanted-logo";

const navItems = [
  { href: "/app", label: "App", icon: LayoutDashboard },
  { href: "/app/create-want", label: "Create", icon: PlusCircle },
  { href: "/app/discover", label: "Discover", icon: Compass },
  { href: "/app/hunts", label: "Hunts", icon: Bell },
  { href: "/app/providers", label: "Providers", icon: BriefcaseBusiness },
  { href: "/app/demand", label: "Demand", icon: GitBranch },
  { href: "/app/rewards", label: "Rewards", icon: Trophy },
  { href: "/app/monetization", label: "Growth", icon: Megaphone },
  { href: "/app/operations", label: "Operations", icon: ShieldCheck },
  { href: "/app/production", label: "Beta", icon: Rocket },
  { href: "/app/expansion", label: "Expand", icon: Network },
  { href: "/status", label: "Status", icon: Activity }
];

export function SiteNav() {
  return (
    <header className="sticky top-0 z-40 border-b border-line/80 bg-white/88 shadow-[0_1px_0_rgba(17,19,24,0.02)] backdrop-blur-xl">
      <nav
        aria-label="Primary navigation"
        className="mx-auto flex min-h-[76px] max-w-7xl flex-col gap-3 px-5 py-3 sm:px-8 lg:px-10 xl:flex-row xl:items-center xl:justify-between"
      >
        <div className="flex items-center justify-between gap-4">
          <WantedLogo size="sm" showTagline />
          <Link
            href="/app"
            className="inline-flex min-h-10 items-center justify-center rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white transition hover:bg-neutral-800 xl:hidden"
          >
            App
          </Link>
        </div>
        <div className="nav-scrollbar flex max-w-full flex-nowrap gap-1 overflow-x-auto pb-1 xl:max-w-[calc(100%-12rem)] xl:pb-0">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <Link
                key={`${item.href}-${item.label}`}
                href={item.href}
                className="inline-flex min-h-10 shrink-0 items-center gap-1.5 rounded-lg px-2.5 py-2 text-[13px] font-semibold text-neutral-700 transition hover:bg-paper hover:text-ink"
              >
                <Icon aria-hidden="true" size={17} />
                {item.label}
              </Link>
            );
          })}
        </div>
      </nav>
    </header>
  );
}
