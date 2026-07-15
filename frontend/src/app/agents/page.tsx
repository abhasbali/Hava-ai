"use client";
import { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Bot, Activity, Clock, CheckCircle, XCircle, RefreshCw } from "lucide-react";

const agentDefs = [
  { name: "orchestrator", persona: "AI Systems Architect", description: "Central planner and coordinator" },
  { name: "ingestion_agent", persona: "Senior Data Engineer", description: "Imports review datasets" },
  { name: "cleaning_agent", persona: "NLP Preprocessing Specialist", description: "Cleans and normalizes text" },
  { name: "product_resolution_agent", persona: "Product Catalog Specialist", description: "Resolves products to Havells catalog" },
  { name: "aspect_discovery_agent", persona: "VoC Research Specialist", description: "Discovers complaint aspects dynamically" },
  { name: "sentiment_agent", persona: "CX Analyst", description: "Aspect-level sentiment analysis" },
  { name: "evidence_agent", persona: "Evidence Mining Specialist", description: "Extracts supporting evidence" },
  { name: "trend_agent", persona: "BI Analyst", description: "Detects complaint trends" },
  { name: "root_cause_agent", persona: "Quality Engineer", description: "Root cause analysis" },
  { name: "recommendation_agent", persona: "Senior Product Manager", description: "Engineering recommendations" },
  { name: "verification_agent", persona: "Compliance Officer", description: "Verifies all claims" },
  { name: "report_agent", persona: "Executive Analyst", description: "Generates reports" },
  { name: "conversation_agent", persona: "AI Product Analyst", description: "PM interaction interface" },
];

export default function AgentsPage() {
  const [agentStatus, setAgentStatus] = useState<Record<string, any>>({});
  const [loading, setLoading] = useState(false);

  const refreshStatus = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/agents`);
      if (res.ok) {
        const data = await res.json();
        setAgentStatus(data.agents || {});
      }
    } catch {}
    setLoading(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Agent Monitoring</h1>
          <p className="text-sm text-ink-2">13 independent agents communicating via A2A protocol</p>
        </div>
        <Button onClick={refreshStatus} variant="outline" disabled={loading}>
          <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh Status
        </Button>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {agentDefs.map((agent) => {
          const status = agentStatus[agent.name];
          const isHealthy = status?.health?.status === "healthy";
          const metrics = status?.metrics || {};
          return (
            <Card key={agent.name} className="hover:shadow-md transition-shadow">
              <CardContent className="p-5">
                <div className="flex items-start justify-between mb-3">
                  <div className="h-10 w-10 rounded-lg bg-hava-50 flex items-center justify-center">
                    <Bot className="h-5 w-5 text-hava-600" />
                  </div>
                  <Badge variant={status ? (isHealthy ? "success" : "danger") : "default"}>
                    {status ? (isHealthy ? "Healthy" : "Unhealthy") : "Unknown"}
                  </Badge>
                </div>
                <h3 className="font-semibold text-sm">{agent.name.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}</h3>
                <p className="text-xs text-ink-2 mt-0.5">{agent.persona}</p>
                <p className="text-xs text-ink-3 mt-1">{agent.description}</p>
                {metrics.total_tasks !== undefined && (
                  <div className="flex items-center gap-4 mt-3 text-xs text-ink-2">
                    <span className="flex items-center gap-1"><Activity className="h-3 w-3" />{metrics.total_tasks} tasks</span>
                    <span className="flex items-center gap-1"><Clock className="h-3 w-3" />{metrics.avg_latency_ms?.toFixed(0) || 0}ms avg</span>
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
