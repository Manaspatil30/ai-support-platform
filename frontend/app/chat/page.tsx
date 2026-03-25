import { ChatPanel } from "@/components/chat-panel";
import { DashboardShell } from "@/components/dashboard-shell";

export default function ChatPage() {
  return (
    <DashboardShell
      title="Support Chat"
      description="Customers can ask product questions, get retrieval-grounded answers, and trigger escalation when confidence drops."
    >
      <ChatPanel />
    </DashboardShell>
  );
}
