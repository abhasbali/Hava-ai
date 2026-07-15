"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Network } from "lucide-react";

const nodes = [
  { id: "Fans", type: "category", x: 400, y: 100, size: 40 },
  { id: "Water Solutions", type: "category", x: 200, y: 300, size: 35 },
  { id: "Kitchen", type: "category", x: 600, y: 300, size: 30 },
  { id: "noise", type: "aspect", x: 300, y: 50, size: 25, color: "#ef4444" },
  { id: "motor", type: "aspect", x: 500, y: 50, size: 22, color: "#f59e0b" },
  { id: "durability", type: "aspect", x: 150, y: 200, size: 24, color: "#ef4444" },
  { id: "safety", type: "aspect", x: 350, y: 200, size: 20, color: "#ef4444" },
  { id: "leakage", type: "aspect", x: 100, y: 400, size: 18, color: "#f59e0b" },
  { id: "material", type: "aspect", x: 500, y: 400, size: 22, color: "#f59e0b" },
  { id: "Bearing wear", type: "cause", x: 350, y: 120, size: 15, color: "#8b5cf6" },
  { id: "Seal failure", type: "cause", x: 150, y: 350, size: 15, color: "#8b5cf6" },
];

const edges = [
  { from: "Fans", to: "noise" }, { from: "Fans", to: "motor" }, { from: "Fans", to: "safety" },
  { from: "Water Solutions", to: "durability" }, { from: "Water Solutions", to: "leakage" },
  { from: "Kitchen", to: "material" }, { from: "Kitchen", to: "durability" },
  { from: "noise", to: "Bearing wear" }, { from: "leakage", to: "Seal failure" },
];

export default function KnowledgeGraphPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Knowledge Graph</h1>
      <Card>
        <CardHeader>
          <CardTitle>Product-Aspect-Cause Relationships</CardTitle>
        </CardHeader>
        <CardContent>
          <svg viewBox="0 0 700 500" className="w-full h-[500px]">
            {edges.map((e, i) => {
              const fromN = nodes.find((n) => n.id === e.from);
              const toN = nodes.find((n) => n.id === e.to);
              if (!fromN || !toN) return null;
              return <line key={i} x1={fromN.x} y1={fromN.y} x2={toN.x} y2={toN.y} stroke="#94a3b8" strokeWidth={1.5} opacity={0.5} />;
            })}
            {nodes.map((n) => (
              <g key={n.id}>
                <circle cx={n.x} cy={n.y} r={n.size}
                  fill={n.type === "category" ? "#3b6cf720" : (n.color || "#94a3b8") + "30"}
                  stroke={n.type === "category" ? "#3b6cf7" : n.color || "#94a3b8"}
                  strokeWidth={2}
                />
                <text x={n.x} y={n.y + n.size + 14} textAnchor="middle" className="text-[11px] fill-ink-1 font-medium">{n.id}</text>
              </g>
            ))}
          </svg>
          <div className="flex items-center gap-6 mt-4 justify-center text-xs">
            <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-hava-500" /> Category</span>
            <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-accent-red" /> Aspect</span>
            <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-purple-500" /> Root Cause</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
