"use client";
import { useState } from "react";
import { ScanLine, Barcode, UploadCloud, ShieldCheck, AlertTriangle, FileCheck2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { TrustBadge } from "@/components/TrustBadge";

interface VerificationResult {
  verification_id: string;
  method: string;
  input_summary: string;
  status: string;
  evidence: { type: string; source: string; summary: string; supports_authenticity: boolean | null }[];
  risk_indicators: string[];
  confidence_limitations: string;
  recommended_next_steps: string[];
  verified_at: string;
  certificate?: {
    certificate_uid: string;
    brand: string;
    model: string;
    status: string;
    source: string;
    signature: string;
    note: string;
  } | null;
}

export default function VerifyPage() {
  const [tab, setTab] = useState<"serial" | "barcode" | "image">("serial");
  const [serial, setSerial] = useState("SNY-XM5-2026-001");
  const [barcode, setBarcode] = useState("4548736132566");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<VerificationResult | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      let data: VerificationResult;
      if (tab === "serial") {
        data = await apiFetch("/api/verify/serial", {
          method: "POST",
          body: JSON.stringify({ serial_number: serial }),
        });
      } else if (tab === "barcode") {
        data = await apiFetch("/api/verify/barcode", {
          method: "POST",
          body: JSON.stringify({ code: barcode, code_type: "barcode" }),
        });
      } else {
        if (!file) throw new Error("Please select an image file first.");
        const form = new FormData();
        form.append("file", file);
        data = await apiFetch("/api/verify/image", {
          method: "POST",
          body: form,
        });
      }
      setResult(data);
    } catch (err: any) {
      setError(err.message || "Verification request failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-4 sm:px-6 py-10">
      <div className="text-center max-w-2xl mx-auto">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-[#EEF0FF] text-[#2563EB] px-3 py-1 text-xs font-semibold">
          <ScanLine className="h-3.5 w-3.5" />
          VERIFAI Authentication Engine
        </span>
        <h1 className="mt-3 text-3xl font-bold text-[#101C35]">Verify a Product Before You Buy</h1>
        <p className="mt-2 text-sm text-slate-600">
          Run a serial number lookup, barcode/QR check, or photo inspection. Results always list
          the evidence considered, risk indicators, and confidence limitations.
        </p>
      </div>

      {/* Tabs */}
      <div className="mt-8 bg-white rounded-2xl border border-slate-200 p-6">
        <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-4">
          {[
            { id: "serial", label: "Serial Number", icon: ShieldCheck },
            { id: "barcode", label: "Barcode / QR", icon: Barcode },
            { id: "image", label: "Image Analysis", icon: UploadCloud },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id as any)}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition ${
                tab === t.id
                  ? "bg-[#101C35] text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              <t.icon className="h-4 w-4" />
              {t.label}
            </button>
          ))}
        </div>

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          {tab === "serial" && (
            <div>
              <label className="block text-sm font-semibold text-[#101C35]">Manufacturer Serial Number</label>
              <input
                value={serial}
                onChange={(e) => setSerial(e.target.value)}
                placeholder="e.g. SNY-XM5-2026-001"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
              />
              <p className="mt-2 text-xs text-slate-500">
                Demo serials: <code className="bg-slate-100 px-1 rounded">SNY-XM5-2026-001</code> (Verified),{" "}
                <code className="bg-slate-100 px-1 rounded">ARS-FLAG-009</code> (Suspicious), or any unknown code (Unverified).
              </p>
            </div>
          )}

          {tab === "barcode" && (
            <div>
              <label className="block text-sm font-semibold text-[#101C35]">Barcode or QR Identifier</label>
              <input
                value={barcode}
                onChange={(e) => setBarcode(e.target.value)}
                placeholder="e.g. 4548736132566"
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
              />
              <p className="mt-2 text-xs text-slate-500">
                Note: A QR code or barcode alone is never proof of authenticity.
              </p>
            </div>
          )}

          {tab === "image" && (
            <div>
              <label className="block text-sm font-semibold text-[#101C35]">Upload Product Photo (JPEG, PNG, WebP)</label>
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="mt-1.5 block w-full text-sm text-slate-600 file:mr-4 file:rounded-xl file:border-0 file:bg-[#EEF0FF] file:px-4 file:py-2 file:text-sm file:font-semibold file:text-[#2563EB]"
              />
              <p className="mt-2 text-xs text-slate-500">
                Visual inspection never guarantees authenticity on its own.
              </p>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-[#2563EB] hover:bg-blue-700 disabled:opacity-50 text-white px-6 py-2.5 text-sm font-semibold transition"
          >
            {loading ? "Analyzing Evidence..." : "Run Verification"}
          </button>
        </form>

        {error && (
          <div className="mt-4 rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="mt-8 rounded-2xl bg-white border border-slate-200 p-6 space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
            <div>
              <p className="text-xs text-slate-500">Verification ID: {result.verification_id}</p>
              <h2 className="text-xl font-bold text-[#101C35] mt-1">Verification Report</h2>
            </div>
            <TrustBadge status={result.status} />
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div>
              <h3 className="text-sm font-bold text-[#101C35] mb-2">Evidence Considered</h3>
              <ul className="space-y-2">
                {result.evidence.map((e, i) => (
                  <li key={i} className="rounded-xl bg-[#F5F7FB] p-3 text-xs text-slate-700 border border-slate-200">
                    <span className="font-semibold text-[#101C35]">{e.type}</span> ·{" "}
                    <span className="text-slate-500">{e.source}</span>
                    <p className="mt-1">{e.summary}</p>
                  </li>
                ))}
              </ul>
            </div>

            <div className="space-y-4">
              {result.risk_indicators.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold text-[#101C35] mb-2 flex items-center gap-1.5">
                    <AlertTriangle className="h-4 w-4 text-[#F59E0B]" />
                    Risk Indicators
                  </h3>
                  <ul className="list-disc pl-5 text-xs text-slate-700 space-y-1">
                    {result.risk_indicators.map((r, i) => <li key={i}>{r}</li>)}
                  </ul>
                </div>
              )}

              <div>
                <h3 className="text-sm font-bold text-[#101C35] mb-1">Confidence Limitations</h3>
                <p className="text-xs text-slate-600">{result.confidence_limitations}</p>
              </div>

              <div>
                <h3 className="text-sm font-bold text-[#101C35] mb-1">Recommended Next Steps</h3>
                <ul className="list-disc pl-5 text-xs text-slate-700 space-y-1">
                  {result.recommended_next_steps.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
            </div>
          </div>

          {result.certificate && (
            <div className="rounded-xl bg-[#101C35] text-white p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex items-start gap-3">
                <FileCheck2 className="h-5 w-5 text-[#38BDF8] shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-bold">Digital Certificate: {result.certificate.certificate_uid}</p>
                  <p className="text-xs text-slate-300">
                    {result.certificate.brand} {result.certificate.model} · Signature: {result.certificate.signature}
                  </p>
                  <p className="text-[11px] text-slate-400 mt-1">{result.certificate.note}</p>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
