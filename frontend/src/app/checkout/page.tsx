"use client";
import { useState } from "react";
import Link from "next/link";
import { ShieldCheck, CheckCircle2 } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";

export default function CheckoutPage() {
  const [address, setAddress] = useState("Chennai, Tamil Nadu, India");
  const [method, setMethod] = useState("upi_sandbox");
  const [loading, setLoading] = useState(false);
  const [order, setOrder] = useState<any>(null);
  const [error, setError] = useState("");

  async function placeOrder(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await apiFetch("/api/orders", {
        method: "POST",
        body: JSON.stringify({ shipping_address: address, payment_method: method }),
      });
      setOrder(res);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-xl px-4 sm:px-6 py-10">
      <h1 className="text-3xl font-bold text-[#101C35] mb-2">Secure Checkout (Sandbox)</h1>
      <p className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-xl p-3 mb-6">
        Development Sandbox: No real card details are collected and no real payment is charged.
      </p>

      {order ? (
        <div className="rounded-2xl bg-white border border-slate-200 p-8 text-center space-y-3">
          <CheckCircle2 className="h-12 w-12 text-[#16A34A] mx-auto" />
          <h2 className="text-xl font-bold text-[#101C35]">Order Confirmed!</h2>
          <p className="text-sm text-slate-600">Order Number: <strong>{order.order_number}</strong></p>
          <p className="text-lg font-bold text-[#101C35]">{formatINR(order.total_amount)}</p>
          <p className="text-xs text-slate-500">{order.sandbox_notice}</p>
          <div className="pt-4">
            <Link href="/dashboard" className="rounded-xl bg-[#2563EB] text-white px-5 py-2.5 text-sm font-semibold">
              View Orders in Dashboard
            </Link>
          </div>
        </div>
      ) : (
        <form onSubmit={placeOrder} className="rounded-2xl bg-white border border-slate-200 p-6 space-y-4">
          <div>
            <label className="block text-sm font-semibold text-[#101C35]">Shipping Address</label>
            <textarea
              value={address}
              onChange={(e) => setAddress(e.target.value)}
              rows={3}
              className="mt-1 w-full rounded-xl border border-slate-300 p-3 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-[#101C35]">Payment Method (Sandbox)</label>
            <select
              value={method}
              onChange={(e) => setMethod(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="upi_sandbox">UPI (Sandbox)</option>
              <option value="card_sandbox">Card (Sandbox)</option>
              <option value="netbanking_sandbox">Net Banking (Sandbox)</option>
            </select>
          </div>
          {error && <p className="text-xs text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white py-3 text-sm font-semibold disabled:opacity-50"
          >
            <ShieldCheck className="h-4 w-4" />
            {loading ? "Processing Sandbox Order..." : "Confirm Sandbox Order"}
          </button>
        </form>
      )}
    </div>
  );
}
