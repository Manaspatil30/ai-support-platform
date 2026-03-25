import { AuthForm } from "@/components/auth-form";

export default function LoginPage() {
  return (
    <main className="min-h-screen bg-background bg-mesh-warm px-6 py-12">
      <AuthForm mode="login" />
    </main>
  );
}
