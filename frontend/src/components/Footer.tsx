import Link from "next/link";
import { ShieldCheck } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-[#101C35] text-slate-300 mt-16 border-t border-white/10">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 py-10 grid gap-8 md:grid-cols-4">
        <div className="md:col-span-2">
          <div className="flex items-center gap-2 text-white font-bold text-lg">
            <ShieldCheck className="h-5 w-5 text-[#38BDF8]" />
            VERIFAI – AI Trust Marketplace
          </div>
          <p className="mt-2 text-sm text-slate-400 max-w-md">
            Shop Smart. Verify First. Buy with Trust. Transparent product authentication,
            approved multi-vendor shopping, and bilingual English/Tamil AI assistance.
          </p>
          <p className="mt-3 text-xs text-amber-300/90">
            Development Demo Mode: Sample catalog items, manufacturer records, and sandbox payments
            are clearly labeled for testing and do not represent live brand endorsements.
          </p>
        </div>
        <div>
          <h4 className="text-white font-semibold text-sm mb-3">Platform</h4>
          <ul className="space-y-2 text-sm">
            <li><Link href="/marketplace" className="hover:text-white">Marketplace</Link></li>
            <li><Link href="/verify" className="hover:text-white">AI Verification Scanner</Link></li>
            <li><Link href="/assistant" className="hover:text-white">VERIFAI AI Assistant</Link></li>
            <li><Link href="/seller" className="hover:text-white">Seller Portal</Link></li>
          </ul>
        </div>
        <div>
          <h4 className="text-white font-semibold text-sm mb-3">Trust & Governance</h4>
          <ul className="space-y-2 text-sm">
            <li><Link href="/admin" className="hover:text-white">Admin Control Center</Link></li>
            <li><Link href="/login" className="hover:text-white">Account Sign In</Link></li>
          </ul>
        </div>
      </div>
    </footer>
  );
}
