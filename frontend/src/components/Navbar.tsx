"use client";
import Link from "next/link";
import { ShieldCheck, ScanLine, Bot, ShoppingCart, Store, LayoutDashboard } from "lucide-react";

export function Navbar() {
  return (
    <header className="sticky top-0 z-50 bg-[#101C35] text-white border-b border-white/10">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <Link href="/" className="flex items-center gap-2.5 font-bold text-lg tracking-tight">
          <div className="h-9 w-9 rounded-lg bg-[#2563EB] flex items-center justify-center">
            <ShieldCheck className="h-5 w-5 text-white" />
          </div>
          <span>VERIFAI</span>
        </Link>

        <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-200">
          <Link href="/marketplace" className="hover:text-[#38BDF8] transition-colors">
            Marketplace
          </Link>
          <Link href="/verify" className="flex items-center gap-1.5 hover:text-[#38BDF8] transition-colors">
            <ScanLine className="h-4 w-4 text-[#38BDF8]" />
            Verify
          </Link>
          <Link href="/assistant" className="flex items-center gap-1.5 hover:text-[#38BDF8] transition-colors">
            <Bot className="h-4 w-4 text-[#38BDF8]" />
            AI Assistant
          </Link>
          <Link href="/seller" className="flex items-center gap-1.5 hover:text-[#38BDF8] transition-colors">
            <Store className="h-4 w-4" />
            Seller Portal
          </Link>
          <Link href="/admin" className="flex items-center gap-1.5 hover:text-[#38BDF8] transition-colors">
            <LayoutDashboard className="h-4 w-4" />
            Admin
          </Link>
        </nav>

        <div className="flex items-center gap-3">
          <Link
            href="/login"
            className="hidden sm:inline-flex text-sm font-medium text-slate-200 hover:text-white px-3 py-1.5"
          >
            Sign In
          </Link>
          <Link
            href="/verify"
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#2563EB] hover:bg-blue-700 px-3.5 py-2 text-sm font-semibold text-white transition-colors"
          >
            <ScanLine className="h-4 w-4" />
            Verify Now
          </Link>
        </div>
      </div>
    </header>
  );
}
