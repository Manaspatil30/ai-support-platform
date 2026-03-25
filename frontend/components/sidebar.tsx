import Link from "next/link";
import { BarChart3, FileText, LifeBuoy, MessageSquareMore, Ticket } from "lucide-react";

const links = [
  { href: "/chat", label: "Chat", icon: MessageSquareMore },
  { href: "/admin/documents", label: "Documents", icon: FileText },
  { href: "/admin/conversations", label: "Conversations", icon: LifeBuoy },
  { href: "/admin/tickets", label: "Tickets", icon: Ticket },
  { href: "/admin/analytics", label: "Analytics", icon: BarChart3 },
];

export function Sidebar() {
  return (
    <aside className="w-full rounded-[2rem] border border-border bg-panel p-4 shadow-panel lg:w-72">
      <div className="mb-6 rounded-[1.75rem] bg-mesh-warm p-5">
        <p className="text-xs uppercase tracking-[0.3em] text-stone-500">AI Support</p>
        <h1 className="mt-2 text-2xl font-semibold text-stone-900">Operator Desk</h1>
        <p className="mt-2 text-sm text-stone-600">Customer support with grounded AI answers and escalation handling.</p>
      </div>
      <nav className="space-y-2">
        {links.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className="flex items-center gap-3 rounded-2xl px-4 py-3 text-sm text-stone-700 transition hover:bg-stone-100"
          >
            <Icon className="h-4 w-4" />
            {label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
