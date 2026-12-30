"use client";
import { useEffect, useState } from "react";
import { Store, PackageCheck, ShieldCheck, AlertCircle } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";

export default function SellerPage() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/seller/dashboard")
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-10">
      <div className="flex items-center gap-3 mb-6">
        <div className="h-11 w-11 rounded-xl bg-[#101C35] text-[#38BDF8] flex items-center justify-center">
          <Store className="h-6 w-6" />
        </div>
        <div>
          <h1 className="text-3xl font-bold text-[#101C35]">Seller Management Portal</h1>
          <p className="text-sm text-slate-600">Manage listings, verification documents, orders, and revenue.</p>
        </div>
      </div>

      {error ? (
        <div className="rounded-2xl bg-amber-50 border border-amber-200 p-6 text-sm text-amber-900 flex items-start gap-3">
          <AlertCircle className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold">Seller Sign-In Required</p>
            <p className="mt-1">
              Sign in with the demo seller account (<code className="bg-amber-100 px-1 rounded">seller@verifai.demo</code> /{" "}
              <code className="bg-amber-100 px-1 rounded">Seller@123</code>) on the{" "}
              <a href="/login" className="underline font-semibold">Sign In</a> page to view your live dashboard.
            </p>
          </div>
        </div>
      ) : data ? (
        <div className="space-y-6">
          <div className="rounded-2xl bg-white border border-slate-200 p-5 flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-xs text-slate-500">Business Name</p>
              <h2 className="text-lg font-bold text-[#101C35]">{data.seller.business_name}</h2>
            </div>
            <div className="flex gap-2 text-xs font-semibold">
              <span className="rounded-full bg-[#E8F8EE] text-[#005320] px-3 py-1">
                Approval: {data.seller.approval_status}
              </span>
              <span className="rounded-full bg-[#EEF0FF] text-[#2563EB] px-3 py-1">
                Brand Auth: {data.seller.brand_authorized ? "On File" : "Pending"}
              </span>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { label: "Total Listings", value: data.stats.total_listings, icon: PackageCheck },
              { label: "Verified Listings", value: data.stats.verified_listings, icon: ShieldCheck },
              { label: "Orders", value: data.stats.orders_count, icon: Store },
              { label: "Revenue (Sandbox)", value: formatINR(data.stats.revenue_inr), icon: Store },
            ].map((stat) => (
              <div key={stat.label} className="rounded-2xl bg-white border border-slate-200 p-5">
                <p className="text-xs font-medium text-slate-500">{stat.label}</p>
                <p className="mt-2 text-2xl font-bold text-[#101C35]">{stat.value}</p>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="h-40 rounded-2xl bg-slate-200/70 animate-pulse" />
      )}
    </div>
  );
}
