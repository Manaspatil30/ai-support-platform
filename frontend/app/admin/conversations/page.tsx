"use client";

import { useEffect, useState } from "react";

import { DashboardShell } from "@/components/dashboard-shell";
import { DataTable } from "@/components/data-table";
import { Conversation } from "@/lib/types";
import { api } from "@/lib/api";

export default function ConversationsPage() {
  const [conversations, setConversations] = useState<Conversation[]>([]);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) return;
    api.conversations(token).then((response) => setConversations(response.items)).catch(() => undefined);
  }, []);

  return (
    <DashboardShell
      title="Conversations"
      description="Review AI interactions, inspect cited answers, and spot unresolved issues before they become churn risks."
    >
      <DataTable
        title="Recent conversations"
        headers={["Title", "Messages", "Last Updated"]}
        rows={conversations.map((conversation) => [
          <div key={`${conversation.id}-title`}>
            <p className="font-semibold text-stone-900">{conversation.title}</p>
            <p className="text-xs text-stone-500">{conversation.customer_id}</p>
          </div>,
          String(conversation.messages.length),
          new Date(conversation.updated_at).toLocaleString(),
        ])}
      />
    </DashboardShell>
  );
}
