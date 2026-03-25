import { ReactNode } from "react";

import { Sidebar } from "@/components/sidebar";

export function DashboardShell({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: ReactNode;
}) {
  return (
    <div className="min-h-screen bg-background bg-mesh-warm p-4 lg:p-6">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 lg:flex-row">
        <Sidebar />
        <main className="flex-1 space-y-6">
          <header className="rounded-[2rem] border border-border bg-panel p-6 shadow-panel">
            <p className="text-xs uppercase tracking-[0.3em] text-stone-500">Workspace</p>
            <h1 className="mt-2 text-3xl font-semibold text-stone-900">{title}</h1>
            <p className="mt-2 max-w-3xl text-sm text-stone-600">{description}</p>
          </header>
          {children}
        </main>
      </div>
    </div>
  );
}
