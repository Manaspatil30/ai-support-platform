"use client";

import { useEffect, useState } from "react";

import { DashboardShell } from "@/components/dashboard-shell";
import { DataTable } from "@/components/data-table";
import { Badge } from "@/components/ui/badge";
import { DocumentRecord } from "@/lib/types";
import { api } from "@/lib/api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) return;
    api.documents(token).then((response) => setDocuments(response.items)).catch(() => undefined);
  }, []);

  return (
    <DashboardShell
      title="Knowledge Base"
      description="Track uploaded files, ingestion state, and indexing health across your support knowledge base."
    >
      <DataTable
        title="Documents"
        headers={["Title", "Filename", "Status", "Updated"]}
        rows={documents.map((document) => [
          <div key={`${document.id}-title`}>
            <p className="font-semibold text-stone-900">{document.title}</p>
            <p className="text-xs text-stone-500">{document.id}</p>
          </div>,
          document.filename,
          <Badge key={`${document.id}-status`} value={document.status} />,
          new Date(document.updated_at).toLocaleString(),
        ])}
      />
    </DashboardShell>
  );
}
