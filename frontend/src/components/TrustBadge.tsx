import { ShieldCheck, AlertTriangle, HelpCircle } from "lucide-react";

export function TrustBadge({ status }: { status: string }) {
  const s = (status || "UNVERIFIED").toUpperCase();
  if (s === "VERIFIED") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-[#E8F8EE] px-2.5 py-1 text-xs font-semibold text-[#005320] border border-[#16A34A]/20">
        <ShieldCheck className="h-3.5 w-3.5 text-[#16A34A]" />
        Verified
      </span>
    );
  }
  if (s === "SUSPICIOUS") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-[#FFEEDE] px-2.5 py-1 text-xs font-semibold text-[#653E00] border border-[#F59E0B]/30">
        <AlertTriangle className="h-3.5 w-3.5 text-[#F59E0B]" />
        Suspicious
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-[#F0F0F8] px-2.5 py-1 text-xs font-semibold text-[#3B4662] border border-[#64748B]/20">
      <HelpCircle className="h-3.5 w-3.5 text-[#64748B]" />
      Unverified
    </span>
  );
}
