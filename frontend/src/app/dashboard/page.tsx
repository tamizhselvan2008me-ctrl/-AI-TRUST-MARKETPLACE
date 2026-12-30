"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Package, Bell, ShieldCheck } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";
import { TrustBadge } from "@/components/TrustBadge";

export default function DashboardPage() {
  const [orders, setOrders] = useState<any[]>([]);
  const [history, setHistory] = useState<any[]>([]);
  const [notes, setNotes] = useState<any[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      apiFetch<{ items: any[] }>("/api/orders").then((r) => setOrders(r.items)).catch((e) => setError(e.message)),
      apiFetch<{ items: any[] }>("/api/verify/history?limit=10").then((r) => setHistory(r.items)).catch(() => {}),
      apiFetch<{ items: any[] }>("/api/notifications").then((r) => setNotes(r.items)).catch(() => {}),
    ]);
  }, []);

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-10 space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-[#101C35]">Customer Dashboard</h1>
        <p className="text-sm text-slate-600">Track orders, review verification history, and read notifications.</p>
      </div>

      {error && (
        <div className="rounded-xl bg-amber-50 border border-amber-200 p-4 text-sm text-amber-900">
          Please <Link href="/login" className="underline font-semibold">sign in</Link> to view your personal orders and notifications.
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl bg-white border border-slate-200 p-5">
          <h2 className="font-bold text-[#101C35] flex items-center gap-2 mb-4">
            <Package className="h-4 w-4 text-[#2563EB]" /> My Orders
          </h2>
          {orders.length === 0 ? (
            <p className="text-sm text-slate-500">No orders yet.</p>
          ) : (
            <ul className="space-y-3">
              {orders.map((o) => (
                <li key={o.id} className="rounded-xl bg-[#F5F7FB] p-3 text-sm border border-slate-200 flex justify-between">
                  <div>
                    <p className="font-bold text-[#101C35]">{o.order_number}</p>
                    <p className="text-xs text-slate-500">{o.status}</p>
                  </div>
                  <span className="font-bold text-[#101C35]">{formatINR(o.total_amount)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-2xl bg-white border border-slate-200 p-5">
          <h2 className="font-bold text-[#101C35] flex items-center gap-2 mb-4">
            <Bell className="h-4 w-4 text-[#2563EB]" /> Notifications
          </h2>
          {notes.length === 0 ? (
            <p className="text-sm text-slate-500">No notifications.</p>
          ) : (
            <ul className="space-y-2">
              {notes.map((n) => (
                <li key={n.id} className="rounded-xl bg-[#F5F7FB] p-3 text-xs border border-slate-200">
                  <p className="font-bold text-[#101C35]">{n.title}</p>
                  <p className="text-slate-600 mt-0.5">{n.message}</p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="rounded-2xl bg-white border border-slate-200 p-5">
        <h2 className="font-bold text-[#101C35] flex items-center gap-2 mb-4">
          <ShieldCheck className="h-4 w-4 text-[#2563EB]" /> Recent Verification History
        </h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {history.map((h) => (
            <div key={h.verification_id} className="rounded-xl bg-[#F5F7FB] border border-slate-200 p-3 text-xs space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="font-mono font-semibold text-[#101C35]">{h.verification_id}</span>
                <TrustBadge status={h.status} />
              </div>
              <p className="text-slate-600 truncate">{h.input_summary}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
