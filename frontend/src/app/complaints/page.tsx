"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ResponsiveContainer, Treemap, Tooltip } from "recharts";

const complaintData = [
  { name: "Noise/Vibration", size: 87, fill: "#ef4444" },
  { name: "Motor Quality", size: 64, fill: "#f59e0b" },
  { name: "Durability", size: 58, fill: "#ef4444" },
  { name: "Installation", size: 45, fill: "#f59e0b" },
  { name: "Service", size: 42, fill: "#f59e0b" },
  { name: "Safety", size: 28, fill: "#ef4444" },
  { name: "Water Leak", size: 22, fill: "#ef4444" },
  { name: "Finish", size: 18, fill: "#f59e0b" },
  { name: "Packaging", size: 15, fill: "#06b6d4" },
  { name: "Remote", size: 12, fill: "#06b6d4" },
];

const complaints = [
  { id: "R001", text: "The ceiling fan makes a slight noise at high speed. Motor quality could be better.", product: "Velocity Fan", aspect: "noise_vibration", rating: 3 },
  { id: "R002", text: "Water heater stopped working after 2 months. Very disappointed with the build quality.", product: "Aqua Heater", aspect: "durability", rating: 1 },
  { id: "R003", text: "Mixer grinder jar cracked within a week. The plastic quality is terrible.", product: "Fusion Grinder", aspect: "material_quality", rating: 1 },
  { id: "R004", text: "The installation was difficult. Instruction manual is confusing and incomplete.", product: "Sprint Fan", aspect: "installation", rating: 2 },
  { id: "R005", text: "Fan wobbles after a month of use. Balance seems off. Not safe for kids room.", product: "Velocity Fan", aspect: "safety", rating: 2 },
  { id: "R006", text: "Extremely noisy exhaust fan. Cannot use it at night. Vibration is also excessive.", product: "Sprint Exhaust", aspect: "noise_vibration", rating: 1 },
];

export default function ComplaintsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Complaint Explorer</h1>
      <Card>
        <CardHeader><CardTitle>Complaint Heatmap</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-5 gap-2">
            {complaintData.map((d) => (
              <div key={d.name} className="rounded-lg p-3 text-center" style={{ backgroundColor: d.fill + "20", borderLeft: `3px solid ${d.fill}` }}>
                <p className="text-xs font-medium">{d.name}</p>
                <p className="text-lg font-bold mt-1">{d.size}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>Recent Complaints</CardTitle></CardHeader>
        <CardContent>
          <div className="space-y-3">
            {complaints.map((c) => (
              <div key={c.id} className="flex items-start gap-4 p-3 rounded-lg border border-surface-3 hover:bg-surface-1 transition-colors">
                <div className={`mt-1 flex h-8 w-8 items-center justify-center rounded-full text-sm font-bold ${c.rating <= 2 ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-700"}`}>
                  {c.rating}★
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm">{c.text}</p>
                  <div className="flex items-center gap-2 mt-2">
                    <Badge variant="info">{c.product}</Badge>
                    <Badge>{c.aspect.replace("_", " ")}</Badge>
                    <span className="text-xs text-ink-3">{c.id}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
