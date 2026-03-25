"use client";

import { useState, useTransition } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import type { Citation } from "@/lib/types";
import { API_BASE } from "@/lib/api";

interface ChatState {
  question: string;
  answer: string;
  citations: Citation[];
  clarification?: string | null;
  ticketId?: string | null;
}

export function ChatPanel() {
  const [history, setHistory] = useState<ChatState[]>([]);
  const [value, setValue] = useState("");
  const [isPending, startTransition] = useTransition();

  function submitQuestion() {
    const token = localStorage.getItem("access_token");
    if (!token || !value.trim()) return;

    const question = value;
    setValue("");

    startTransition(async () => {
      const response = await fetch(`${API_BASE}/chat/query/stream`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
      });
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      let answer = "";
      let buffer = "";
      let citations: Citation[] = [];
      let clarification: string | null | undefined;
      let ticketId: string | null | undefined;

      setHistory((current) => [...current, { question, answer: "", citations: [] }]);

      if (!reader) return;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split("\n\n");
        buffer = events.pop() ?? "";

        for (const event of events) {
          if (event.startsWith("event: complete")) {
            const dataLine = event.split("\n").find((line) => line.startsWith("data: "));
            if (dataLine) {
              const payload = JSON.parse(
                dataLine.replace("data: ", "")
              ) as {
                citations: Citation[];
                clarification_question?: string | null;
                ticket_id?: string | null;
              };
              citations = payload.citations;
              clarification = payload.clarification_question;
              ticketId = payload.ticket_id;
            }
          } else {
            const dataLine = event.split("\n").find((line) => line.startsWith("data: "));
            if (dataLine) {
              answer += dataLine.replace("data: ", "");
              setHistory((current) => {
                const next = [...current];
                const latest = next[next.length - 1];
                next[next.length - 1] = { ...latest, answer };
                return next;
              });
            }
          }
        }
      }

      setHistory((current) => {
        const next = [...current];
        const latest = next[next.length - 1];
        next[next.length - 1] = { ...latest, answer, citations, clarification, ticketId };
        return next;
      });
    });
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1.4fr_0.8fr]">
      <Card className="p-6">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-stone-500">Live Chat</p>
            <h2 className="mt-1 text-2xl font-semibold text-stone-900">Grounded support assistant</h2>
          </div>
        </div>
        <div className="space-y-4">
          {history.length === 0 ? (
            <div className="rounded-3xl border border-dashed border-border bg-stone-50 p-8 text-sm text-stone-500">
              Ask about billing, onboarding, plan limits, troubleshooting steps, or product workflows.
            </div>
          ) : (
            history.map((item, index) => (
              <div key={index} className="space-y-3 rounded-3xl bg-stone-50 p-5">
                <div>
                  <p className="text-xs uppercase tracking-[0.2em] text-stone-400">Customer</p>
                  <p className="mt-2 text-stone-900">{item.question}</p>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-[0.2em] text-stone-400">Assistant</p>
                  <p className="mt-2 whitespace-pre-wrap text-stone-700">{item.answer}</p>
                </div>
                {item.clarification ? (
                  <p className="rounded-2xl bg-amber-100 px-4 py-3 text-sm text-amber-900">
                    Clarifying prompt: {item.clarification}
                  </p>
                ) : null}
                {item.ticketId ? (
                  <p className="rounded-2xl bg-red-100 px-4 py-3 text-sm text-red-800">
                    Escalated ticket: {item.ticketId}
                  </p>
                ) : null}
              </div>
            ))
          )}
        </div>
        <div className="mt-6 space-y-3">
          <Textarea
            placeholder="How do I reset SSO for a locked enterprise account?"
            value={value}
            onChange={(event) => setValue(event.target.value)}
          />
          <Button disabled={isPending} onClick={submitQuestion}>
            {isPending ? "Thinking..." : "Send question"}
          </Button>
        </div>
      </Card>
      <Card className="p-6">
        <p className="text-xs uppercase tracking-[0.3em] text-stone-500">Citations</p>
        <h2 className="mt-1 text-2xl font-semibold text-stone-900">Sources used</h2>
        <div className="mt-4 space-y-3">
          {history.at(-1)?.citations?.length ? (
            history.at(-1)?.citations.map((citation) => (
              <div key={citation.chunk_id} className="rounded-3xl border border-border p-4">
                <p className="text-sm font-semibold text-stone-900">{citation.title ?? "Knowledge chunk"}</p>
                <p className="mt-1 text-xs uppercase tracking-[0.2em] text-stone-400">
                  {citation.section ?? "Section"} • score {citation.score.toFixed(2)}
                </p>
                <p className="mt-3 text-sm text-stone-600">{citation.snippet}</p>
              </div>
            ))
          ) : (
            <p className="rounded-3xl bg-stone-50 p-5 text-sm text-stone-500">
              Citations for the latest answer will appear here.
            </p>
          )}
        </div>
      </Card>
    </div>
  );
}
