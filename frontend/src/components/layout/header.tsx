"use client";
import { Bell, Search } from "lucide-react";
import { Input } from "@/components/ui/input";

export function Header() {
  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-surface-3 bg-surface-0/80 backdrop-blur-sm px-6">
      <div className="flex items-center gap-4 flex-1">
        <div className="relative max-w-md flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-3" />
          <Input placeholder="Search reviews, products, aspects..." className="pl-9" />
        </div>
      </div>
      <div className="flex items-center gap-3">
        <button className="relative rounded-lg p-2 text-ink-2 hover:bg-surface-1 transition-colors">
          <Bell className="h-5 w-5" />
          <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-accent-red" />
        </button>
        <div className="h-8 w-8 rounded-full bg-hava-100 flex items-center justify-center">
          <span className="text-xs font-medium text-hava-700">PM</span>
        </div>
      </div>
    </header>
  );
}
