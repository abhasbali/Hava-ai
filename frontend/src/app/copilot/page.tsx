"use client";
import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Send, Bot, User, Loader2, Sparkles, AlertCircle } from "lucide-react";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  grounded?: any;
  timestamp: Date;
  loading?: boolean;
}

const SUGGESTIONS = [
  "What are the top complaints about ceiling fans?",
  "Show me the trend for motor noise issues",
  "What are the root causes of durability complaints?",
  "Compare water heaters vs air purifiers sentiment",
  "Generate recommendations for improving fan quality",
  "Give me an executive summary of customer voice data",
];

export default function CopilotPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (query?: string) => {
    const text = query || input.trim();
    if (!text || loading) return;
    setInput("");

    const userMsg: Message = { id: Date.now().toString(), role: "user", content: text, timestamp: new Date() };
    const loadingMsg: Message = { id: (Date.now() + 1).toString(), role: "assistant", content: "", timestamp: new Date(), loading: true };
    setMessages((prev) => [...prev, userMsg, loadingMsg]);
    setLoading(true);

    try {
      const res = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/query`,
        { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query: text }) }
      );
      const data = await res.json();
      const payload = data?.payload || data;
      const response = payload?.response || payload?.payload?.response || "Insufficient evidence available.";
      const grounded = payload?.grounded || payload?.payload?.grounded || {};

      setMessages((prev) =>
        prev.map((m) =>
          m.loading
            ? { ...m, content: response, grounded, loading: false }
            : m
        )
      );
    } catch (err) {
      setMessages((prev) =>
        prev.map((m) =>
          m.loading
            ? { ...m, content: "Connection error. Please check if the backend is running.", loading: false }
            : m
        )
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-7rem)]">
      <div className="mb-4">
        <h1 className="text-2xl font-bold">PM Copilot</h1>
        <p className="text-sm text-ink-2">Ask questions about customer feedback. Every answer is grounded in real reviews.</p>
      </div>

      {/* Chat Area */}
      <Card className="flex-1 flex flex-col overflow-hidden">
        <div ref={scrollRef} className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="h-12 w-12 rounded-xl bg-hava-100 flex items-center justify-center mb-4">
                <Sparkles className="h-6 w-6 text-hava-600" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Voice Intelligence Copilot</h3>
              <p className="text-sm text-ink-2 max-w-md mb-6">
                Ask me anything about customer reviews. I'll analyze the data and provide evidence-backed answers.
              </p>
              <div className="grid grid-cols-2 gap-2 max-w-lg">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    onClick={() => sendMessage(s)}
                    className="text-left text-sm p-3 rounded-lg border border-surface-3 hover:bg-surface-1 transition-colors text-ink-1"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          <AnimatePresence>
            {messages.map((msg) => (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex gap-3 ${msg.role === "user" ? "justify-end" : ""}`}
              >
                {msg.role === "assistant" && (
                  <div className="h-8 w-8 rounded-lg bg-hava-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Bot className="h-4 w-4 text-hava-600" />
                  </div>
                )}
                <div className={`max-w-2xl rounded-xl p-4 ${
                  msg.role === "user"
                    ? "bg-hava-600 text-white"
                    : "bg-surface-1 border border-surface-3"
                }`}>
                  {msg.loading ? (
                    <div className="flex items-center gap-2 text-ink-2">
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span className="text-sm">Analyzing reviews...</span>
                    </div>
                  ) : (
                    <>
                      <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                      {msg.grounded && msg.grounded.evidence_count > 0 && (
                        <div className="mt-3 pt-3 border-t border-surface-3 space-y-2">
                          <div className="flex items-center gap-2 flex-wrap">
                            <Badge variant="success">
                              {msg.grounded.verified ? "Verified" : "Unverified"}
                            </Badge>
                            <Badge variant="info">
                              {msg.grounded.evidence_count} evidence items
                            </Badge>
                            <Badge>
                              {(msg.grounded.confidence_score * 100).toFixed(0)}% confidence
                            </Badge>
                          </div>
                          {msg.grounded.supporting_quotes?.slice(0, 2).map((q: string, i: number) => (
                            <div key={i} className="text-xs text-ink-2 italic bg-surface-2 rounded p-2">
                              "{q.slice(0, 200)}"
                            </div>
                          ))}
                        </div>
                      )}
                    </>
                  )}
                </div>
                {msg.role === "user" && (
                  <div className="h-8 w-8 rounded-lg bg-hava-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <User className="h-4 w-4 text-white" />
                  </div>
                )}
              </motion.div>
            ))}
          </AnimatePresence>
        </div>

        {/* Input */}
        <div className="border-t border-surface-3 p-4">
          <div className="flex items-center gap-3">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
              placeholder="Ask about customer feedback..."
              className="flex-1 rounded-lg border border-surface-3 bg-surface-0 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-hava-500"
              disabled={loading}
            />
            <Button onClick={() => sendMessage()} disabled={loading || !input.trim()}>
              <Send className="h-4 w-4" />
            </Button>
          </div>
          <div className="flex items-center gap-2 mt-2">
            <AlertCircle className="h-3 w-3 text-ink-3" />
            <span className="text-xs text-ink-3">All answers are grounded in actual review evidence</span>
          </div>
        </div>
      </Card>
    </div>
  );
}
