import { Bell, Compass, MessageSquare, PlusCircle, UserRound } from "lucide-react";
import { EmptyState } from "@/components/empty-state";

const panels = [
  {
    title: "Discover",
    icon: <Compass aria-hidden="true" size={22} />,
    description: "Demand discovery starts after Wants and Hunts are introduced."
  },
  {
    title: "Create Want",
    icon: <PlusCircle aria-hidden="true" size={22} />,
    description: "The universal Want creation flow is planned for Iteration 3."
  },
  {
    title: "Hunts",
    icon: <Bell aria-hidden="true" size={22} />,
    description: "Hunt participation and activity arrive with Finder workflows."
  },
  {
    title: "Messages",
    icon: <MessageSquare aria-hidden="true" size={22} />,
    description: "Conversations will be added after marketplace primitives exist."
  },
  {
    title: "Profile",
    icon: <UserRound aria-hidden="true" size={22} />,
    description: "Identity, role, and profile setup are Iteration 2 responsibilities."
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
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {panels.map((panel) => (
          <EmptyState
            key={panel.title}
            icon={panel.icon}
            title={panel.title}
            description={panel.description}
          />
        ))}
      </section>
    </div>
  );
}
