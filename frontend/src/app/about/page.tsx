import { ShieldCheck, Scale, Eye } from "lucide-react";

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-12 space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-[#101C35]">About VERIFAI</h1>
        <p className="mt-2 text-slate-600">
          VERIFAI – AI Trust Marketplace is designed around one principle: <strong>Shop Smart. Verify First. Buy with Trust.</strong>
        </p>
      </div>
      <div className="grid gap-6 md:grid-cols-3">
        {[
          { icon: ShieldCheck, title: "Evidence-First", desc: "Every status (Verified, Suspicious, Unverified) lists the evidence checked, risk indicators, and limitations." },
          { icon: Scale, title: "Separate Trust", desc: "Product authenticity and seller reputation are never merged into one misleading score." },
          { icon: Eye, title: "No False Guarantees", desc: "Visual AI or QR codes alone are never presented as proof of authenticity." },
        ].map((item) => (
          <div key={item.title} className="rounded-2xl bg-white border border-slate-200 p-6">
            <item.icon className="h-6 w-6 text-[#2563EB]" />
            <h2 className="mt-3 font-bold text-[#101C35]">{item.title}</h2>
            <p className="mt-2 text-sm text-slate-600">{item.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
