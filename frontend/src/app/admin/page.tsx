"use client";
import { useEffect, useState } from "react";
import { LayoutDashboard, CheckCircle, XCircle } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function AdminPage() {
  const [dashboard, setDashboard] = useState<any>(null);
  const [sellers, setSellers] = useState<any[]>([]);

  async function load() {
    const [d, s] = await Promise.all([
      apiFetch("/api/admin/dashboard"),
      apiFetch<{ items: any[] }>("/api/admin/sellers"),
    ]);
    setDashboard(d);
    setSellers(s.items);
  }

  useEffect(() => {
    load().catch(console.error);
  }, []);

  async function updateSeller(id: number, status: string) {
    await apiFetch(`/api/admin/sellers/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ approval_status: status }),
    });
    load();
  }

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-10 space-y-8">
      <div className="flex items-center gap-3">
        <div className="h-11 w-11 rounded-xl bg-[#101C35] text-[#38BDF8] flex items-center justify-center">
          <LayoutDashboard className="h-6 w-6" />
        </div>
        <div>
          <h1 className="text-3xl font-bold text-[#101C35]">Admin Control Center</h1>
          <p className="text-sm text-slate-600">Marketplace analytics, seller approvals, and audit oversight.</p>
        </div>
      </div>

      {dashboard && (
        <div className="grid gap-4 sm:grid-cols-3 lg:grid-cols-6">
          {Object.entries(dashboard.analytics).map(([key, val]: any) => (
            <div key={key} className="rounded-2xl bg-white border border-slate-200 p-4">
              <p className="text-[11px] font-medium text-slate-500 uppercase tracking-wide">
                {key.replace(/_/g, " ")}
              </p>
              <p className="mt-1.5 text-2xl font-bold text-[#101C35]">{val}</p>
            </div>
          ))}
        </div>
      )}

      <div className="rounded-2xl bg-white border border-slate-200 overflow-hidden">
        <div className="p-5 border-b border-slate-200">
          <h2 className="text-lg font-bold text-[#101C35]">Seller Approval Queue</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-[#F5F7FB] text-slate-600 text-xs uppercase">
              <tr>
                <th className="px-5 py-3">Business</th>
                <th className="px-5 py-3">GST</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {sellers.map((s) => (
                <tr key={s.id}>
                  <td className="px-5 py-3 font-semibold text-[#101C35]">{s.business_name}</td>
                  <td className="px-5 py-3 text-slate-600">{s.gst_number || "—"}</td>
                  <td className="px-5 py-3">
                    <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold">
                      {s.approval_status}
                    </span>
                  </td>
                  <td className="px-5 py-3 flex gap-2">
                    <button
                      onClick={() => updateSeller(s.id, "approved")}
                      className="inline-flex items-center gap-1 rounded-lg bg-[#E8F8EE] text-[#005320] px-2.5 py-1 text-xs font-semibold hover:bg-green-200"
                    >
                      <CheckCircle className="h-3.5 w-3.5" />
                      Approve
                    </button>
                    <button
                      onClick={() => updateSeller(s.id, "rejected")}
                      className="inline-flex items-center gap-1 rounded-lg bg-red-50 text-red-700 px-2.5 py-1 text-xs font-semibold hover:bg-red-100"
                    >
                      <XCircle className="h-3.5 w-3.5" />
                      Reject
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
