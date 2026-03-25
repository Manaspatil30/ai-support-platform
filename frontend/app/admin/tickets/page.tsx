"use client";

import { useEffect, useState } from "react";

import { DashboardShell } from "@/components/dashboard-shell";
import { DataTable } from "@/components/data-table";
import { Badge } from "@/components/ui/badge";
import { Ticket } from "@/lib/types";
import { api } from "@/lib/api";

export default function TicketsPage() {
  const [tickets, setTickets] = useState<Ticket[]>([]);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) return;
    api.tickets(token).then((response) => setTickets(response.items)).catch(() => undefined);
  }, []);

  return (
    <DashboardShell
      title="Escalated Tickets"
      description="Support agents can triage low-confidence AI chats, assign ownership, and resolve customer issues manually."
    >
      <DataTable
        title="Tickets"
        headers={["Subject", "Status", "Description", "Created"]}
        rows={tickets.map((ticket) => [
          <div key={`${ticket.id}-subject`}>
            <p className="font-semibold text-stone-900">{ticket.subject}</p>
            <p className="text-xs text-stone-500">{ticket.id}</p>
          </div>,
          <Badge key={`${ticket.id}-status`} value={ticket.status} />,
          <p key={`${ticket.id}-description`} className="max-w-md text-sm text-stone-600">
            {ticket.description}
          </p>,
          new Date(ticket.created_at).toLocaleString(),
        ])}
      />
    </DashboardShell>
  );
}
