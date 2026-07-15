"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { GitBranch, Clock, CheckCircle, ArrowRight } from "lucide-react";

const workflows = [
  {
    id: "wf-001",
    query: "What are the top complaints about ceiling fans?",
    status: "completed",
    steps: [
      { name: "parse_query", agent: "conversation_agent", time: 45, status: "completed" },
      { name: "extract_evidence", agent: "evidence_agent", time: 320, status: "completed" },
      { name: "detect_trends", agent: "trend_agent", time: 280, status: "completed" },
      { name: "root_cause_analysis", agent: "root_cause_agent", time: 190, status: "completed" },
      { name: "verification", agent: "verification_agent", time: 85, status: "completed" },
      { name: "format", agent: "conversation_agent", time: 30, status: "completed" },
    ],
    total_time: 950,
  },
  {
    id: "wf-002",
    query: "Run pipeline",
    status: "completed",
    steps: [
      { name: "ingestion", agent: "ingestion_agent", time: 1200, status: "completed" },
      { name: "cleaning", agent: "cleaning_agent", time: 800, status: "completed" },
      { name: "product_resolution", agent: "product_resolution_agent", time: 150, status: "completed" },
      { name: "aspect_discovery", agent: "aspect_discovery_agent", time: 450, status: "completed" },
      { name: "sentiment_analysis", agent: "sentiment_agent", time: 380, status: "completed" },
    ],
    total_time: 2980,
  },
];

export default function WorkflowsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Workflow Trace</h1>
      {workflows.map((wf) => (
        <Card key={wf.id}>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <GitBranch className="h-4 w-4 text-hava-600" />
                {wf.id}
              </CardTitle>
              <div className="flex items-center gap-2">
                <Badge variant="success">{wf.status}</Badge>
                <span className="text-xs text-ink-3 flex items-center gap-1"><Clock className="h-3 w-3" />{wf.total_time}ms</span>
              </div>
            </div>
            <p className="text-sm text-ink-2 mt-1">"{wf.query}"</p>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2 overflow-x-auto pb-2">
              {wf.steps.map((step, i) => (
                <div key={i} className="flex items-center gap-2">
                  <div className="rounded-lg border border-surface-3 p-3 min-w-[140px]">
                    <div className="flex items-center gap-1.5 mb-1">
                      <CheckCircle className="h-3 w-3 text-accent-green" />
                      <span className="text-xs font-medium">{step.name}</span>
                    </div>
                    <p className="text-[10px] text-ink-3">{step.agent}</p>
                    <p className="text-[10px] text-ink-3">{step.time}ms</p>
                  </div>
                  {i < wf.steps.length - 1 && <ArrowRight className="h-3 w-3 text-ink-3 flex-shrink-0" />}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
