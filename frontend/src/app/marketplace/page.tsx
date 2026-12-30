"use client";
import { useEffect, useState } from "react";
import { Search, ShieldCheck, Store } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";
import { TrustBadge } from "@/components/TrustBadge";

interface Product {
  id: number;
  title: string;
  brand: string;
  model: string;
  price: number;
  stock: number;
  verification_status: string;
  trust_summary: string;
  is_demo: boolean;
  images: { url: string }[];
  category: { name: string; slug: string } | null;
  seller_trust: {
    business_name: string;
    approval_status: string;
    brand_authorized: boolean;
  };
}

export default function MarketplacePage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadProducts() {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (query) params.set("q", query);
      if (statusFilter) params.set("status", statusFilter);
      const data = await apiFetch<{ items: Product[] }>(`/api/products?${params.toString()}`);
      setProducts(data.items);
    } catch (e: any) {
      setError(e.message || "Failed to load marketplace products.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadProducts();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 py-10">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-[#101C35]">VERIFAI Marketplace</h1>
          <p className="mt-1 text-sm text-slate-600">
            Browse listings with separate Product Trust and Seller Trust indicators. (Demo catalog)
          </p>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            loadProducts();
          }}
          className="flex items-center gap-2 w-full md:w-auto"
        >
          <div className="relative flex-1 md:w-72">
            <Search className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search brand, model, product..."
              className="w-full rounded-xl border border-slate-300 bg-white pl-9 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
          >
            <option value="">All Statuses</option>
            <option value="VERIFIED">Verified</option>
            <option value="UNVERIFIED">Unverified</option>
            <option value="SUSPICIOUS">Suspicious</option>
          </select>
          <button
            type="submit"
            className="rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white px-4 py-2 text-sm font-semibold"
          >
            Search
          </button>
        </form>
      </div>

      {error && (
        <div className="mt-6 rounded-xl bg-red-50 border border-red-200 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-80 rounded-2xl bg-slate-200/70 animate-pulse" />
          ))}
        </div>
      ) : products.length === 0 ? (
        <div className="mt-10 rounded-2xl bg-white border border-slate-200 p-10 text-center text-slate-600">
          No matching products found.
        </div>
      ) : (
        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {products.map((p) => (
            <div
              key={p.id}
              className="rounded-2xl bg-white border border-slate-200 overflow-hidden flex flex-col hover:shadow-md transition"
            >
              <div className="relative h-48 bg-slate-100">
                <img
                  src={p.images[0]?.url || "/images/image_1.png"}
                  alt={p.title}
                  className="h-full w-full object-cover"
                />
                <div className="absolute top-3 left-3">
                  <TrustBadge status={p.verification_status} />
                </div>
              </div>
              <div className="p-4 flex-1 flex flex-col">
                <p className="text-xs font-medium text-slate-500 uppercase tracking-wide">
                  {p.brand} · {p.model}
                </p>
                <h3 className="mt-1 text-sm font-bold text-[#101C35] line-clamp-2">{p.title}</h3>
                <p className="mt-2 text-lg font-bold text-[#101C35]">{formatINR(p.price)}</p>

                <div className="mt-3 space-y-1.5 text-xs text-slate-600 border-t border-slate-100 pt-3">
                  <div className="flex items-center gap-1.5">
                    <ShieldCheck className="h-3.5 w-3.5 text-[#2563EB] shrink-0" />
                    <span className="line-clamp-1">{p.trust_summary}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <Store className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                    <span className="truncate">
                      {p.seller_trust.business_name}{" "}
                      <span className={p.seller_trust.approval_status === "approved" ? "text-green-700 font-semibold" : "text-amber-700 font-semibold"}>
                        ({p.seller_trust.approval_status})
                      </span>
                    </span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
