"use client";
import { useState } from "react";
import { Bot, Send, Languages } from "lucide-react";
import { apiFetch, formatINR } from "@/lib/api";
import { TrustBadge } from "@/components/TrustBadge";

interface Msg {
  role: "user" | "assistant";
  text: string;
  products?: {
    id: number;
    title: string;
    brand: string;
    price: number;
    verification_status: string;
    seller_name: string;
    seller_approved: boolean;
  }[];
  disclaimer?: string;
}

export default function AssistantPage() {
  const [lang, setLang] = useState<"en" | "ta">("en");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<Msg[]>([
    {
      role: "assistant",
      text: "Hello! I am VERIFAI AI Assistant. Ask me about products, comparisons, prices, or how our verification works. Switch to Tamil anytime.",
    },
  ]);

  async function sendMessage(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim()) return;
    const text = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", text }]);
    setLoading(true);
    try {
      const res = await apiFetch<{ reply: string; products: Msg["products"]; disclaimer: string }>(
        "/api/assistant/chat",
        {
          method: "POST",
          body: JSON.stringify({ message: text, language: lang }),
        }
      );
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: res.reply, products: res.products, disclaimer: res.disclaimer },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: `Error: ${err.message || "Could not reach assistant."}` },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-4xl px-4 sm:px-6 py-10">
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <div className="flex items-center gap-3">
          <div className="h-11 w-11 rounded-xl bg-[#101C35] text-[#38BDF8] flex items-center justify-center">
            <Bot className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-[#101C35]">VERIFAI AI Assistant</h1>
            <p className="text-xs text-slate-600">Grounded in live marketplace data · English & Tamil</p>
          </div>
        </div>

        <button
          onClick={() => setLang(lang === "en" ? "ta" : "en")}
          className="inline-flex items-center gap-2 rounded-xl bg-white border border-slate-300 px-3.5 py-2 text-sm font-semibold text-[#101C35] hover:bg-slate-50"
        >
          <Languages className="h-4 w-4 text-[#2563EB]" />
          {lang === "en" ? "English (Switch to தமிழ்)" : "தமிழ் (Switch to English)"}
        </button>
      </div>

      <div className="rounded-2xl bg-white border border-slate-200 flex flex-col h-[520px]">
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.map((m, idx) => (
            <div key={idx} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm ${
                  m.role === "user"
                    ? "bg-[#2563EB] text-white"
                    : "bg-[#F5F7FB] text-[#111827] border border-slate-200"
                }`}
              >
                <p className="leading-relaxed">{m.text}</p>
                {m.products && m.products.length > 0 && (
                  <div className="mt-3 grid gap-2 sm:grid-cols-2">
                    {m.products.map((p) => (
                      <div key={p.id} className="rounded-xl bg-white border border-slate-200 p-2.5 text-xs">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-bold text-[#101C35] truncate">{p.brand}</span>
                          <TrustBadge status={p.verification_status} />
                        </div>
                        <p className="mt-1 font-medium text-slate-800 line-clamp-1">{p.title}</p>
                        <p className="mt-0.5 font-bold text-[#101C35]">{formatINR(p.price)}</p>
                      </div>
                    ))}
                  </div>
                )}
                {m.disclaimer && (
                  <p className="mt-2 text-[11px] text-slate-500">{m.disclaimer}</p>
                )}
              </div>
            </div>
          ))}
        </div>

        <form onSubmit={sendMessage} className="p-4 border-t border-slate-200 flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              lang === "en"
                ? "Ask: How do you verify products? Compare Sony and Apple..."
                : "கேளுங்கள்: தயாரிப்புகளை எப்படி சரிபார்க்கிறீர்கள்?"
            }
            className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
          />
          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#101C35] hover:bg-slate-800 text-white px-5 py-2.5 text-sm font-semibold disabled:opacity-50"
          >
            <Send className="h-4 w-4" />
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
