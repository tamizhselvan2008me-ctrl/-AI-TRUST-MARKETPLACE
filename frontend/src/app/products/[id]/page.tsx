"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ShieldCheck, Store, ShoppingCart, Heart, ArrowLeft } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";
import { TrustBadge } from "@/components/TrustBadge";

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [product, setProduct] = useState<any>(null);
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch(`/api/products/${id}`)
      .then(setProduct)
      .catch((e) => setError(e.message));
  }, [id]);

  async function addToCart() {
    setMsg("");
    try {
      await apiFetch("/api/cart", {
        method: "POST",
        body: JSON.stringify({ product_id: Number(id), quantity: 1 }),
      });
      setMsg("Added to shopping cart.");
    } catch (e: any) {
      setMsg(`Sign in required: ${e.message}`);
    }
  }

  async function addToWishlist() {
    setMsg("");
    try {
      await apiFetch("/api/wishlist", {
        method: "POST",
        body: JSON.stringify({ product_id: Number(id) }),
      });
      setMsg("Saved to wishlist.");
    } catch (e: any) {
      setMsg(`Sign in required: ${e.message}`);
    }
  }

  if (error) {
    return <div className="mx-auto max-w-4xl px-4 py-12 text-red-600">{error}</div>;
  }
  if (!product) {
    return <div className="mx-auto max-w-5xl px-4 py-12 animate-pulse h-96 bg-slate-200/70 rounded-2xl mt-8" />;
  }

  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-10">
      <Link href="/marketplace" className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-[#101C35] mb-6">
        <ArrowLeft className="h-4 w-4" /> Back to Marketplace
      </Link>

      <div className="grid gap-8 lg:grid-cols-2">
        <div className="rounded-2xl bg-white border border-slate-200 overflow-hidden p-4">
          <img
            src={product.images?.[0]?.url || "/images/image_1.png"}
            alt={product.title}
            className="w-full h-96 object-cover rounded-xl"
          />
        </div>

        <div className="space-y-5">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              {product.brand} · {product.model}
            </p>
            <h1 className="mt-1 text-3xl font-bold text-[#101C35]">{product.title}</h1>
            <div className="mt-3 flex items-center gap-3">
              <span className="text-2xl font-bold text-[#101C35]">{formatINR(product.price)}</span>
              <TrustBadge status={product.verification_status} />
            </div>
          </div>

          <p className="text-sm text-slate-600 leading-relaxed">{product.description}</p>

          {/* Separate Trust Assessments */}
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-xl bg-[#F5F7FB] border border-slate-200 p-4">
              <div className="flex items-center gap-2 font-bold text-sm text-[#101C35]">
                <ShieldCheck className="h-4 w-4 text-[#2563EB]" />
                Product Trust
              </div>
              <p className="mt-1.5 text-xs text-slate-600">{product.product_trust?.evidence_note}</p>
            </div>
            <div className="rounded-xl bg-[#F5F7FB] border border-slate-200 p-4">
              <div className="flex items-center gap-2 font-bold text-sm text-[#101C35]">
                <Store className="h-4 w-4 text-[#2563EB]" />
                Seller Trust
              </div>
              <p className="mt-1.5 text-xs text-slate-700 font-semibold">{product.seller_trust?.business_name}</p>
              <p className="text-xs text-slate-600">Status: {product.seller_trust?.approval_status}</p>
            </div>
          </div>

          <div className="flex flex-wrap gap-3 pt-2">
            <button
              onClick={addToCart}
              className="inline-flex items-center gap-2 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white px-6 py-3 text-sm font-semibold"
            >
              <ShoppingCart className="h-4 w-4" /> Add to Cart
            </button>
            <button
              onClick={addToWishlist}
              className="inline-flex items-center gap-2 rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-[#101C35] px-5 py-3 text-sm font-semibold"
            >
              <Heart className="h-4 w-4" /> Wishlist
            </button>
          </div>
          {msg && <p className="text-xs font-medium text-[#2563EB]">{msg}</p>}

          {product.specifications && Object.keys(product.specifications).length > 0 && (
            <div className="rounded-xl bg-white border border-slate-200 p-4">
              <h3 className="text-sm font-bold text-[#101C35] mb-2">Specifications</h3>
              <dl className="grid grid-cols-2 gap-2 text-xs">
                {Object.entries(product.specifications).map(([k, v]: any) => (
                  <div key={k} className="flex justify-between border-b border-slate-100 py-1">
                    <dt className="text-slate-500">{k}</dt>
                    <dd className="font-semibold text-[#101C35]">{String(v)}</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
