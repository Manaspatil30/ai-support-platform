import Link from "next/link";

import { Button } from "@/components/ui/button";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-background bg-mesh-warm px-6 py-12">
      <div className="mx-auto max-w-6xl rounded-[2.5rem] border border-border bg-panel p-8 shadow-panel lg:p-12">
        <p className="text-xs uppercase tracking-[0.35em] text-stone-500">Production Starter</p>
        <h1 className="mt-4 max-w-3xl text-5xl font-semibold leading-tight text-stone-900">
          AI-powered customer support with grounded answers, human escalation, and admin operations.
        </h1>
        <p className="mt-6 max-w-2xl text-lg text-stone-600">
          This monorepo ships a FastAPI backend, async ingestion workers, hybrid retrieval hooks, and a responsive Next.js operator dashboard.
        </p>
        <div className="mt-10 flex flex-wrap gap-4">
          <Button asChild>
            <Link href="/chat">Open chat workspace</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href="/login">Sign in</Link>
          </Button>
        </div>
      </div>
    </main>
  );
}
