"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { ShieldCheck } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<"customer" | "seller">("customer");
  const [businessName, setBusinessName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await apiFetch<{ access_token: string; user: { role: string } }>("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName,
          email,
          password,
          role,
          business_name: role === "seller" ? businessName : undefined,
        }),
      });
      localStorage.setItem("verifai_token", res.access_token);
      router.push(res.user.role === "seller" ? "/seller" : "/dashboard");
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-md px-4 py-14">
      <div className="rounded-2xl bg-white border border-slate-200 p-8">
        <div className="text-center">
          <div className="h-12 w-12 rounded-xl bg-[#101C35] text-[#38BDF8] flex items-center justify-center mx-auto">
            <ShieldCheck className="h-6 w-6" />
          </div>
          <h1 className="mt-4 text-2xl font-bold text-[#101C35]">Create VERIFAI Account</h1>
        </div>
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <input required placeholder="Full Name" value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm" />
          <input required type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm" />
          <input required type="password" placeholder="Password (min 6 chars)" value={password} onChange={(e) => setPassword(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm" />
          <select value={role} onChange={(e) => setRole(e.target.value as any)} className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm">
            <option value="customer">Customer Account</option>
            <option value="seller">Seller Account (requires approval)</option>
          </select>
          {role === "seller" && (
            <input required placeholder="Business Name" value={businessName} onChange={(e) => setBusinessName(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm" />
          )}
          {error && <p className="text-xs text-red-600">{error}</p>}
          <button type="submit" disabled={loading} className="w-full rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white py-2.5 text-sm font-semibold">
            {loading ? "Creating..." : "Create Account"}
          </button>
        </form>
        <p className="mt-4 text-center text-xs text-slate-600">
          Already have an account? <Link href="/login" className="text-[#2563EB] font-semibold underline">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
