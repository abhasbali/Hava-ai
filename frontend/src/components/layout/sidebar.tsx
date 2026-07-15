"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  LayoutDashboard, Package, AlertTriangle, TrendingUp,
  Network, FileText, MessageSquare, Lightbulb, Bell,
  Bot, GitBranch, Activity,
} from "lucide-react";

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/products", label: "Products", icon: Package },
  { href: "/complaints", label: "Complaint Explorer", icon: AlertTriangle },
  { href: "/trends", label: "Trend Analytics", icon: TrendingUp },
  { href: "/knowledge-graph", label: "Knowledge Graph", icon: Network },
  { href: "/reviews", label: "Review Explorer", icon: FileText },
  { href: "/copilot", label: "PM Copilot", icon: MessageSquare },
  { href: "/recommendations", label: "Recommendations", icon: Lightbulb },
  { href: "/alerts", label: "Alerts", icon: Bell },
  { href: "/agents", label: "Agent Monitoring", icon: Bot },
  { href: "/workflows", label: "Workflow Trace", icon: GitBranch },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="fixed left-0 top-0 z-30 flex h-screen w-60 flex-col border-r border-surface-3 bg-surface-0">
      <div className="flex h-16 items-center gap-3 border-b border-surface-3 px-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-hava-600">
          <Activity className="h-4 w-4 text-white" />
        </div>
        <div>
          <span className="text-sm font-bold text-ink-0 tracking-tight">HAVA</span>
          <p className="text-[10px] text-ink-3 leading-tight">Voice Analytics</p>
        </div>
      </div>
      <nav className="flex-1 overflow-y-auto py-3 px-3">
        {nav.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors mb-0.5",
                active
                  ? "bg-hava-50 text-hava-700 font-medium"
                  : "text-ink-2 hover:bg-surface-1 hover:text-ink-0"
              )}
            >
              <item.icon className="h-4 w-4 flex-shrink-0" />
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="border-t border-surface-3 p-4">
        <div className="flex items-center gap-2">
          <div className="h-2 w-2 rounded-full bg-accent-green" />
          <span className="text-xs text-ink-2">System Online</span>
        </div>
      </div>
    </aside>
  );
}
