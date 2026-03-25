"use client";

import { useEffect, useState } from "react";

import { DashboardShell } from "@/components/dashboard-shell";
import { MetricCard } from "@/components/metric-card";
import { Card } from "@/components/ui/card";
import { AnalyticsOverview } from "@/lib/types";
import { api } from "@/lib/api";

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) return;
    api.analytics(token).then(setAnalytics).catch(() => undefined);
  }, []);

  return (
    <DashboardShell
      title="Analytics Overview"
      description="Monitor support volume, unresolved demand, feedback signals, and latency to keep the AI assistant trustworthy."
    >
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <MetricCard label="Questions" value={analytics?.question_volume ?? 0} />
        <MetricCard label="Unresolved" value={analytics?.unresolved_queries ?? 0} />
        <MetricCard label="Positive feedback" value={analytics?.positive_feedback ?? 0} />
        <MetricCard label="Negative feedback" value={analytics?.negative_feedback ?? 0} />
        <MetricCard
          label="Avg latency"
          value={`${Math.round(analytics?.average_latency_ms ?? 0)} ms`}
        />
      </div>
      <Card className="p-6">
        <h2 className="text-lg font-semibold text-stone-900">Operational notes</h2>
        <p className="mt-3 max-w-2xl text-sm text-stone-600">
          Extend this dashboard with time-series charts, segment filters by organization, and top failed intents once real event data starts flowing.
        </p>
      </Card>
    </DashboardShell>
  );
}
