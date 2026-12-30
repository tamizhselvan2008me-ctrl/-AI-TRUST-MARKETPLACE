"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { ShoppingCart, Trash2 } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";

export default function CartPage() {
  const [cart, setCart] = useState<{ items: any[]; subtotal: number }>({ items: [], subtotal: 0 });
  const [error, setError] = useState("");

  async function loadCart() {
    try {
      setCart(await apiFetch("/api/cart"));
    } catch (e: any) {
      setError(e.message);
    }
  }

  useEffect(() => {
    loadCart();
  }, []);

  async function removeItem(itemId: number) {
    await apiFetch(`/api/cart/${itemId}`, { method: "DELETE" });
    loadCart();
  }

  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-10">
      <div className="flex items-center gap-3 mb-6">
        <ShoppingCart className="h-6 w-6 text-[#2563EB]" />
        <h1 className="text-3xl font-bold text-[#101C35]">Shopping Cart</h1>
      </div>

      {error ? (
        <div className="rounded-2xl bg-amber-50 border border-amber-200 p-6 text-sm text-amber-900">
          Please <Link href="/login" className="underline font-semibold">sign in</Link> to view your cart.
        </div>
      ) : cart.items.length === 0 ? (
        <div className="rounded-2xl bg-white border border-slate-200 p-10 text-center text-slate-600">
          Your cart is empty. <Link href="/marketplace" className="text-[#2563EB] font-semibold underline">Browse products</Link>.
        </div>
      ) : (
        <div className="space-y-4">
          {cart.items.map((item) => (
            <div key={item.id} className="rounded-2xl bg-white border border-slate-200 p-4 flex items-center justify-between gap-4">
              <div>
                <p className="font-bold text-[#101C35]">{item.title}</p>
                <p className="text-xs text-slate-500">
                  {formatINR(item.price)} × {item.quantity}
                </p>
              </div>
              <div className="flex items-center gap-4">
                <span className="font-bold text-[#101C35]">{formatINR(item.line_total)}</span>
                <button
                  onClick={() => removeItem(item.id)}
                  className="text-red-600 hover:bg-red-50 p-2 rounded-lg"
                  aria-label="Remove item"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}

          <div className="rounded-2xl bg-[#101C35] text-white p-6 flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-xs text-slate-300">Subtotal</p>
              <p className="text-2xl font-bold">{formatINR(cart.subtotal)}</p>
            </div>
            <Link
              href="/checkout"
              className="rounded-xl bg-[#2563EB] hover:bg-blue-700 px-6 py-3 text-sm font-semibold"
            >
              Proceed to Sandbox Checkout
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
