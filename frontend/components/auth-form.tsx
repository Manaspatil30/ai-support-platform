"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";

type Mode = "login" | "register";

export function AuthForm({ mode }: { mode: Mode }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  async function handleSubmit(formData: FormData) {
    setError(null);
    const payload =
      mode === "register"
        ? {
            organization_name: formData.get("organization_name"),
            full_name: formData.get("full_name"),
            email: formData.get("email"),
            password: formData.get("password"),
            role: formData.get("role"),
          }
        : {
            email: formData.get("email"),
            password: formData.get("password"),
          };

    startTransition(async () => {
      try {
        const data =
          mode === "register" ? await api.register(payload) : await api.login(payload);
        localStorage.setItem("access_token", data.access_token);
        localStorage.setItem("current_user", JSON.stringify(data.user));
        router.push("/chat");
      } catch (submissionError) {
        setError("Authentication failed. Check your credentials and API configuration.");
      }
    });
  }

  return (
    <Card className="mx-auto w-full max-w-md p-8">
      <div className="mb-6">
        <p className="text-xs uppercase tracking-[0.3em] text-stone-500">
          {mode === "register" ? "Create Workspace" : "Sign In"}
        </p>
        <h2 className="mt-2 text-3xl font-semibold text-stone-900">
          {mode === "register" ? "Launch support ops" : "Welcome back"}
        </h2>
      </div>
      <form action={handleSubmit} className="space-y-4">
        {mode === "register" ? (
          <>
            <Input name="organization_name" placeholder="Organization name" required />
            <Input name="full_name" placeholder="Full name" required />
            <Input name="role" placeholder="Role (admin, support_agent, customer)" defaultValue="admin" required />
          </>
        ) : null}
        <Input name="email" type="email" placeholder="Email address" required />
        <Input name="password" type="password" placeholder="Password" required />
        {error ? <p className="text-sm text-danger">{error}</p> : null}
        <Button className="w-full" disabled={isPending} type="submit">
          {isPending ? "Working..." : mode === "register" ? "Create account" : "Log in"}
        </Button>
      </form>
    </Card>
  );
}
