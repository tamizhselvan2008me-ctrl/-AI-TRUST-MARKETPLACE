import Link from "next/link";
import { HelpCircle, Bot, ScanLine } from "lucide-react";

export default function SupportPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-12 space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-[#101C35] flex items-center gap-2">
          <HelpCircle className="h-7 w-7 text-[#2563EB]" /> Help & Support
        </h1>
        <p className="mt-2 text-slate-600">
          Need help verifying a product, understanding a status, or tracking a sandbox order?
        </p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <Link href="/assistant" className="rounded-2xl bg-white border border-slate-200 p-6 hover:border-[#2563EB]">
          <Bot className="h-6 w-6 text-[#2563EB]" />
          <h2 className="mt-3 font-bold text-[#101C35]">Ask VERIFAI AI Assistant</h2>
          <p className="mt-1 text-sm text-slate-600">Get instant help in English or Tamil.</p>
        </Link>
        <Link href="/verify" className="rounded-2xl bg-white border border-slate-200 p-6 hover:border-[#2563EB]">
          <ScanLine className="h-6 w-6 text-[#2563EB]" />
          <h2 className="mt-3 font-bold text-[#101C35]">Run a Verification Check</h2>
          <p className="mt-1 text-sm text-slate-600">Check serial numbers, barcodes, or upload photos.</p>
        </Link>
      </div>
    </div>
  );
}
