"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldCheck } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("customer@verifai.demo");
  const [password, setPassword] = useState("Customer@123");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await apiFetch<{ access_token: string; user: { role: string } }>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      localStorage.setItem("verifai_token", res.access_token);
      if (res.user.role === "seller") router.push("/seller");
      else if (res.user.role === "admin") router.push("/admin");
      else router.push("/marketplace");
    } catch (err: any) {
      setError(err.message || "Sign in failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="rounded-2xl bg-white border border-slate-200 p-8">
        <div className="flex flex-col items-center text-center">
          <div className="h-12 w-12 rounded-xl bg-[#101C35] text-[#38BDF8] flex items-center justify-center">
            <ShieldCheck className="h-6 w-6" />
          </div>
          <h1 className="mt-4 text-2xl font-bold text-[#101C35]">Sign in to VERIFAI</h1>
          <p className="mt-1 text-sm text-slate-600">Access your customer, seller, or admin account.</p>
        </div>

        <form onSubmit={handleLogin} className="mt-6 space-y-4">
          <div>
            <label className="block text-sm font-semibold text-[#101C35]">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-[#101C35]">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
            />
          </div>
          {error && <p className="text-xs text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white py-2.5 text-sm font-semibold disabled:opacity-50"
          >
            {loading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-6 rounded-xl bg-[#F5F7FB] border border-slate-200 p-3 text-xs text-slate-600 space-y-1">
          <p className="font-semibold text-[#101C35]">Demo Accounts (Development Only):</p>
          <p>Customer: <code>customer@verifai.demo</code> / <code>Customer@123</code></p>
          <p>Seller: <code>seller@verifai.demo</code> / <code>Seller@123</code></p>
          <p>Admin: <code>admin@verifai.demo</code> / <code>Admin@123</code></p>
        </div>
      </div>
    </div>
  );
}
