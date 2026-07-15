"use client";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line, Legend, AreaChart, Area,
} from "recharts";
import { Activity, TrendingUp, AlertTriangle, CheckCircle, Zap, Package, MessageSquare, Bot } from "lucide-react";

const COLORS = ["#3b6cf7", "#10b981", "#f59e0b", "#ef4444", "#06b6d4", "#8b5cf6"];

const sampleAspects = [
  { aspect: "Noise / Vibration", count: 87, sentiment: -0.45 },
  { aspect: "Motor Quality", count: 64, sentiment: -0.32 },
  { aspect: "Durability", count: 58, sentiment: -0.55 },
  { aspect: "Installation", count: 45, sentiment: -0.28 },
  { aspect: "Customer Service", count: 42, sentiment: -0.40 },
  { aspect: "Energy Efficiency", count: 38, sentiment: 0.62 },
  { aspect: "Design", count: 35, sentiment: 0.48 },
  { aspect: "Performance", count: 31, sentiment: 0.35 },
];

const sentimentTimeline = [
  { month: "Jan", positive: 120, negative: 45, neutral: 30 },
  { month: "Feb", positive: 135, negative: 52, neutral: 28 },
  { month: "Mar", positive: 110, negative: 68, neutral: 35 },
  { month: "Apr", positive: 145, negative: 42, neutral: 32 },
  { month: "May", positive: 160, negative: 38, neutral: 25 },
  { month: "Jun", positive: 155, negative: 55, neutral: 30 },
];

const categoryData = [
  { name: "Fans", value: 340 },
  { name: "Water Solutions", value: 180 },
  { name: "Kitchen", value: 150 },
  { name: "Lighting", value: 120 },
  { name: "Air Comfort", value: 90 },
  { name: "Wires", value: 40 },
];

const statCards = [
  { label: "Reviews Analyzed", value: "12,450", change: "+8.3%", icon: MessageSquare, color: "text-hava-600" },
  { label: "Active Aspects", value: "24", change: "+3", icon: Activity, color: "text-accent-cyan" },
  { label: "Growing Concerns", value: "7", change: "+2", icon: TrendingUp, color: "text-accent-amber" },
  { label: "Critical Actions", value: "4", change: "-1", icon: AlertTriangle, color: "text-accent-red" },
];

export default function DashboardPage() {
  const [pipelineStatus, setPipelineStatus] = useState<"idle" | "running" | "done">("idle");

  const runPipeline = async () => {
    setPipelineStatus("running");
    try {
      const res = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/pipeline/run`,
        { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ limit: 200 }) }
      );
      if (res.ok) setPipelineStatus("done");
    } catch {
      setPipelineStatus("idle");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-ink-0">Dashboard</h1>
          <p className="text-sm text-ink-2 mt-1">Havells Customer Voice Intelligence Overview</p>
        </div>
        <Button onClick={runPipeline} disabled={pipelineStatus === "running"}>
          <Zap className="h-4 w-4" />
          {pipelineStatus === "running" ? "Processing..." : pipelineStatus === "done" ? "Pipeline Complete" : "Run Pipeline"}
        </Button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4">
        {statCards.map((stat, i) => (
          <motion.div key={stat.label} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }}>
            <Card>
              <CardContent className="p-5">
                <div className="flex items-center justify-between">
                  <stat.icon className={`h-5 w-5 ${stat.color}`} />
                  <Badge variant={stat.change.startsWith("+") ? "success" : "danger"}>{stat.change}</Badge>
                </div>
                <div className="mt-3">
                  <p className="text-2xl font-bold">{stat.value}</p>
                  <p className="text-sm text-ink-2">{stat.label}</p>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Sentiment Timeline</CardTitle>
            <CardDescription>Monthly review sentiment distribution</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={280}>
              <AreaChart data={sentimentTimeline}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e8ecf1" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Area type="monotone" dataKey="positive" stackId="1" stroke="#10b981" fill="#10b98130" />
                <Area type="monotone" dataKey="neutral" stackId="1" stroke="#f59e0b" fill="#f59e0b30" />
                <Area type="monotone" dataKey="negative" stackId="1" stroke="#ef4444" fill="#ef444430" />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Complaint Aspects</CardTitle>
            <CardDescription>Top complaint themes by frequency</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={sampleAspects} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e8ecf1" />
                <XAxis type="number" tick={{ fontSize: 12 }} />
                <YAxis dataKey="aspect" type="category" tick={{ fontSize: 11 }} width={120} />
                <Tooltip />
                <Bar dataKey="count" fill="#3b6cf7" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-3 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Product Categories</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={categoryData} cx="50%" cy="50%" innerRadius={50} outerRadius={90} dataKey="value" label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`} labelLine={false}>
                  {categoryData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card className="col-span-2">
          <CardHeader>
            <CardTitle>Recent Alerts</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { msg: "Noise complaints up 35% for ceiling fans", priority: "critical", time: "2h ago" },
                { msg: "New aspect detected: remote_control_failure", priority: "warning", time: "5h ago" },
                { msg: "Water heater safety concerns spike", priority: "critical", time: "1d ago" },
                { msg: "Positive trend in LED energy efficiency reviews", priority: "info", time: "2d ago" },
              ].map((alert, i) => (
                <div key={i} className="flex items-center justify-between rounded-lg border border-surface-3 p-3">
                  <div className="flex items-center gap-3">
                    <AlertTriangle className={`h-4 w-4 ${alert.priority === "critical" ? "text-accent-red" : alert.priority === "warning" ? "text-accent-amber" : "text-accent-cyan"}`} />
                    <span className="text-sm">{alert.msg}</span>
                  </div>
                  <span className="text-xs text-ink-3">{alert.time}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
