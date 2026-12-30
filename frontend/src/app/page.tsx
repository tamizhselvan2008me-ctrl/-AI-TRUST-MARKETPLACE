import Link from "next/link";
import { ShieldCheck, ScanLine, Bot, Store, ArrowRight, CheckCircle2, FileCheck2 } from "lucide-react";

export default function HomePage() {
  return (
    <div>
      {/* Hero */}
      <section className="bg-[#101C35] text-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 py-16 md:py-24 grid gap-10 lg:grid-cols-2 items-center">
          <div>
            <span className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-[#38BDF8]">
              <ShieldCheck className="h-4 w-4" />
              AI-Powered Trust Marketplace
            </span>
            <h1 className="mt-5 text-4xl sm:text-5xl font-bold leading-tight tracking-tight">
              Shop Smart.<br />
              Verify First.<br />
              <span className="text-[#38BDF8]">Buy with Trust.</span>
            </h1>
            <p className="mt-5 text-slate-300 text-base sm:text-lg max-w-xl">
              VERIFAI unites multi-vendor shopping, transparent product authentication evidence,
              separate seller verification, and an English/Tamil AI shopping assistant.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                href="/verify"
                className="inline-flex items-center gap-2 rounded-xl bg-[#2563EB] hover:bg-blue-700 px-5 py-3 text-sm font-semibold text-white transition"
              >
                <ScanLine className="h-4 w-4" />
                Launch Verification Scanner
              </Link>
              <Link
                href="/marketplace"
                className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 px-5 py-3 text-sm font-semibold text-white transition"
              >
                Browse Marketplace
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>

          <div className="relative">
            <div className="rounded-2xl overflow-hidden border border-white/10 bg-[#0F1B34] p-4">
              <img
                src="/images/image_1.png"
                alt="VERIFAI Featured Verified Product"
                className="w-full h-72 object-cover rounded-xl"
              />
              <div className="mt-4 flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-400">Sample Verification Record (Demo)</p>
                  <p className="font-semibold text-white">Sony WH-1000XM5 Headphones</p>
                </div>
                <span className="inline-flex items-center gap-1 rounded-full bg-[#16A34A]/20 text-green-300 px-3 py-1 text-xs font-semibold">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  Verified
                </span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Three Pillars */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto">
          <h2 className="text-3xl font-bold text-[#101C35]">Three Systems. One Trusted Platform.</h2>
          <p className="mt-3 text-slate-600">
            Product authenticity and seller reputation are evaluated separately—so you always see
            evidence-backed facts, never misleading scores.
          </p>
        </div>

        <div className="mt-10 grid gap-6 md:grid-cols-3">
          {[
            {
              icon: ScanLine,
              title: "AI Product Authentication",
              desc: "Verify serial numbers, scan barcodes/QR codes, and upload product photos for conservative risk analysis with transparent evidence.",
              href: "/verify",
              cta: "Open Scanner",
            },
            {
              icon: Store,
              title: "Multi-Vendor Marketplace",
              desc: "Discover electronics, smartphones, watches, and fashion from approved sellers with distinct Product Trust & Seller Trust badges.",
              href: "/marketplace",
              cta: "Shop Now",
            },
            {
              icon: Bot,
              title: "VERIFAI AI Assistant",
              desc: "Ask questions in English or Tamil. Compare products, inspect specifications, and understand verification statuses using live catalog data.",
              href: "/assistant",
              cta: "Chat Now",
            },
          ].map((item) => (
            <div
              key={item.title}
              className="rounded-2xl bg-white border border-slate-200 p-6 hover:border-[#2563EB]/40 transition"
            >
              <div className="h-11 w-11 rounded-xl bg-[#EEF0FF] text-[#2563EB] flex items-center justify-center">
                <item.icon className="h-5 w-5" />
              </div>
              <h3 className="mt-4 text-lg font-bold text-[#101C35]">{item.title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">{item.desc}</p>
              <Link
                href={item.href}
                className="mt-4 inline-flex items-center gap-1.5 text-sm font-semibold text-[#2563EB] hover:underline"
              >
                {item.cta}
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          ))}
        </div>
      </section>

      {/* Transparency Banner */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 pb-8">
        <div className="rounded-2xl bg-white border border-slate-200 p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="flex items-start gap-4">
            <div className="h-11 w-11 shrink-0 rounded-xl bg-[#E8F8EE] text-[#16A34A] flex items-center justify-center">
              <FileCheck2 className="h-6 w-6" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-[#101C35]">Signed Digital Verification Records</h3>
              <p className="mt-1 text-sm text-slate-600 max-w-2xl">
                Every verification generates a unique ID, evidence log, risk indicators, confidence
                limitations, and timestamp. Image analysis alone never guarantees authenticity.
              </p>
            </div>
          </div>
          <Link
            href="/verify"
            className="shrink-0 rounded-xl bg-[#101C35] hover:bg-slate-800 text-white px-5 py-2.5 text-sm font-semibold transition"
          >
            Try Serial Check
          </Link>
        </div>
      </section>
    </div>
  );
}
