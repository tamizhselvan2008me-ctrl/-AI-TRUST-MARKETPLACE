"use client";
import { useEffect, useState } from "react";
import { Scale } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";
import { TrustBadge } from "@/components/TrustBadge";

export default function ComparePage() {
  const [products, setProducts] = useState<any[]>([]);

  useEffect(() => {
    apiFetch<{ items: any[] }>("/api/products?limit=4")
      .then((r) => setProducts(r.items))
      .catch(console.error);
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 py-10">
      <div className="flex items-center gap-3 mb-6">
        <Scale className="h-6 w-6 text-[#2563EB]" />
        <div>
          <h1 className="text-3xl font-bold text-[#101C35]">Product Comparison</h1>
          <p className="text-sm text-slate-600">
            Side-by-side comparison separating Product Trust from Seller Trust.
          </p>
        </div>
      </div>

      <div className="overflow-x-auto rounded-2xl bg-white border border-slate-200">
        <table className="w-full text-sm text-left">
          <thead className="bg-[#F5F7FB] text-[#101C35]">
            <tr>
              <th className="p-4 w-44">Attribute</th>
              {products.map((p) => (
                <th key={p.id} className="p-4 min-w-[200px] font-bold">{p.title}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            <tr>
              <td className="p-4 font-semibold text-slate-600">Brand / Model</td>
              {products.map((p) => (
                <td key={p.id} className="p-4">{p.brand} · {p.model}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-semibold text-slate-600">Price</td>
              {products.map((p) => (
                <td key={p.id} className="p-4 font-bold text-[#101C35]">{formatINR(p.price)}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-semibold text-slate-600">Product Trust</td>
              {products.map((p) => (
                <td key={p.id} className="p-4"><TrustBadge status={p.verification_status} /></td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-semibold text-slate-600">Seller Trust</td>
              {products.map((p) => (
                <td key={p.id} className="p-4 text-xs">
                  <p className="font-semibold">{p.seller_trust?.business_name}</p>
                  <p className="text-slate-500">Approval: {p.seller_trust?.approval_status}</p>
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
