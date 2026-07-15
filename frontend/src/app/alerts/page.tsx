"use client";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Bell, AlertTriangle, TrendingUp, Zap, CheckCircle } from "lucide-react";

const alerts = [
  { type: "critical", msg: "Noise complaints for ceiling fans grew 35% in the last 30 days", time: "2 hours ago", icon: AlertTriangle, read: false },
  { type: "critical", msg: "Safety concern spike detected in water heater reviews", time: "5 hours ago", icon: AlertTriangle, read: false },
  { type: "warning", msg: "New aspect cluster detected: remote_control_failure (12 mentions)", time: "1 day ago", icon: Zap, read: false },
  { type: "warning", msg: "Motor quality complaints trending upward across 3 product lines", time: "2 days ago", icon: TrendingUp, read: true },
  { type: "info", msg: "Pipeline completed: 12,450 reviews processed successfully", time: "3 days ago", icon: CheckCircle, read: true },
  { type: "info", msg: "Positive sentiment improving for LED products (+15%)", time: "4 days ago", icon: TrendingUp, read: true },
];

export default function AlertsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Alerts</h1>
        <Badge variant="danger">{alerts.filter(a => !a.read).length} unread</Badge>
      </div>
      <div className="space-y-3">
        {alerts.map((a, i) => (
          <Card key={i} className={!a.read ? "border-l-4 border-l-accent-red" : ""}>
            <CardContent className="p-4 flex items-start gap-4">
              <a.icon className={`h-5 w-5 mt-0.5 ${a.type === "critical" ? "text-accent-red" : a.type === "warning" ? "text-accent-amber" : "text-accent-green"}`} />
              <div className="flex-1">
                <p className={`text-sm ${!a.read ? "font-medium" : "text-ink-1"}`}>{a.msg}</p>
                <p className="text-xs text-ink-3 mt-1">{a.time}</p>
              </div>
              <Badge variant={a.type === "critical" ? "danger" : a.type === "warning" ? "warning" : "info"}>{a.type}</Badge>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
