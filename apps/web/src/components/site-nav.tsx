import {
  Activity,
  Bell,
  Boxes,
  BriefcaseBusiness,
  Compass,
  GitBranch,
  Home,
  LayoutDashboard,
  Megaphone,
  Network,
  PlusCircle,
  Rocket,
  ShieldCheck,
  Trophy
} from "lucide-react";
import Link from "next/link";

const navItems = [
  { href: "/", label: "Home", icon: Home },
  { href: "/app", label: "App", icon: LayoutDashboard },
  { href: "/app/create-want", label: "Create", icon: PlusCircle },
  { href: "/app/hunts", label: "Hunts", icon: Bell },
  { href: "/app/providers", label: "Providers", icon: BriefcaseBusiness },
  { href: "/app/demand", label: "Demand", icon: GitBranch },
  { href: "/app/rewards", label: "Rewards", icon: Trophy },
  { href: "/app/monetization", label: "Growth", icon: Megaphone },
  { href: "/app/operations", label: "Operations", icon: ShieldCheck },
  { href: "/app/production", label: "Beta", icon: Rocket },
  { href: "/app/expansion", label: "Expansion", icon: Network },
  { href: "/app/foundation", label: "Foundation", icon: Boxes },
  { href: "/status", label: "Status", icon: Activity },
  { href: "/app/discover", label: "Discover", icon: Compass }
];

export function SiteNav() {
  return (
    <header className="border-b border-line bg-paper/95 backdrop-blur">
      <nav
        aria-label="Primary navigation"
        className="mx-auto flex min-h-[72px] max-w-7xl flex-wrap items-center justify-between gap-3 px-5 py-3 sm:px-8 lg:px-10"
      >
        <Link href="/" className="text-lg font-semibold text-ink">
          Wanted
        </Link>
        <div className="flex flex-wrap items-center gap-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <Link
                key={`${item.href}-${item.label}`}
                href={item.href}
                className="inline-flex min-h-10 items-center gap-2 rounded-md px-3 py-2 text-sm font-medium text-neutral-700 transition hover:bg-white hover:text-ink"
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
