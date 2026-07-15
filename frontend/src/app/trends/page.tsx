"use client";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { TrendingUp, TrendingDown, Minus, Zap } from "lucide-react";

const trendData = [
  { month: "2024-01", noise: 12, durability: 8, motor: 6, safety: 3, installation: 5 },
  { month: "2024-02", noise: 15, durability: 10, motor: 7, safety: 4, installation: 6 },
  { month: "2024-03", noise: 18, durability: 9, motor: 9, safety: 5, installation: 4 },
  { month: "2024-04", noise: 22, durability: 12, motor: 8, safety: 3, installation: 7 },
  { month: "2024-05", noise: 28, durability: 11, motor: 10, safety: 6, installation: 5 },
  { month: "2024-06", noise: 32, durability: 14, motor: 12, safety: 8, installation: 6 },
];

const trends = [
  { aspect: "Noise / Vibration", direction: "growing", change: "+167%", mentions: 127, icon: TrendingUp, color: "text-accent-red" },
  { aspect: "Durability", direction: "growing", change: "+75%", mentions: 64, icon: TrendingUp, color: "text-accent-red" },
  { aspect: "Motor Quality", direction: "growing", change: "+100%", mentions: 52, icon: TrendingUp, color: "text-accent-amber" },
  { aspect: "Safety Concerns", direction: "emerging", change: "NEW", mentions: 29, icon: Zap, color: "text-accent-red" },
  { aspect: "Installation", direction: "stable", change: "+20%", mentions: 33, icon: Minus, color: "text-ink-2" },
  { aspect: "Energy Efficiency", direction: "declining", change: "-30%", mentions: 18, icon: TrendingDown, color: "text-accent-green" },
];

export default function TrendsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Trend Analytics</h1>
      <Card>
        <CardHeader>
          <CardTitle>Complaint Trends Over Time</CardTitle>
          <CardDescription>Monthly complaint frequency by aspect</CardDescription>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={350}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e8ecf1" />
              <XAxis dataKey="month" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="noise" stroke="#ef4444" strokeWidth={2} dot={{ r: 3 }} name="Noise" />
              <Line type="monotone" dataKey="durability" stroke="#f59e0b" strokeWidth={2} dot={{ r: 3 }} name="Durability" />
              <Line type="monotone" dataKey="motor" stroke="#3b6cf7" strokeWidth={2} dot={{ r: 3 }} name="Motor" />
              <Line type="monotone" dataKey="safety" stroke="#8b5cf6" strokeWidth={2} dot={{ r: 3 }} name="Safety" />
              <Line type="monotone" dataKey="installation" stroke="#06b6d4" strokeWidth={2} dot={{ r: 3 }} name="Installation" />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <div className="grid grid-cols-2 gap-4">
        {trends.map((t) => (
          <Card key={t.aspect}>
            <CardContent className="p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <t.icon className={`h-5 w-5 ${t.color}`} />
                <div>
                  <p className="font-medium text-sm">{t.aspect}</p>
                  <p className="text-xs text-ink-2">{t.mentions} total mentions</p>
                </div>
              </div>
              <div className="text-right">
                <Badge variant={t.direction === "growing" || t.direction === "emerging" ? "danger" : t.direction === "declining" ? "success" : "default"}>
                  {t.change}
                </Badge>
                <p className="text-xs text-ink-3 mt-1">{t.direction}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
