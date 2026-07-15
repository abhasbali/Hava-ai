"use client";
import { useState } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Search, Filter, Star } from "lucide-react";

const sampleReviews = [
  { id: "R001", text: "The ceiling fan works great but makes a slight noise at high speed. Motor quality could be better.", product: "Havells Velocity Fan", rating: 3, date: "2024-05-12", sentiment: "neutral", verified: true },
  { id: "R002", text: "Water heater stopped working after 2 months. Very disappointed with the build quality.", product: "Havells Aqua Heater", rating: 1, date: "2024-05-10", sentiment: "negative", verified: true },
  { id: "R003", text: "Excellent air purifier! HEPA filter captures dust effectively. Room smells fresh.", product: "Havells MaxLife Purifier", rating: 5, date: "2024-05-08", sentiment: "positive", verified: true },
  { id: "R004", text: "Mixer grinder jar cracked within a week. The plastic quality is terrible.", product: "Havells Fusion Grinder", rating: 1, date: "2024-05-05", sentiment: "negative", verified: false },
  { id: "R005", text: "LED panel light is very bright and energy efficient. Perfect for my living room.", product: "Havells Bloom LED", rating: 5, date: "2024-04-28", sentiment: "positive", verified: true },
  { id: "R006", text: "The installation was difficult. Instruction manual is confusing and incomplete.", product: "Havells Sprint Fan", rating: 2, date: "2024-04-25", sentiment: "negative", verified: true },
  { id: "R007", text: "Customer service was helpful when my iron stopped heating. Got a replacement quickly.", product: "Havells Iron", rating: 4, date: "2024-04-20", sentiment: "positive", verified: true },
  { id: "R008", text: "Fan wobbles after a month of use. Balance seems off. Not safe for kids room.", product: "Havells Velocity Fan", rating: 2, date: "2024-04-15", sentiment: "negative", verified: true },
];

export default function ReviewsPage() {
  const [search, setSearch] = useState("");
  const [filterSentiment, setFilterSentiment] = useState<string>("");

  const filtered = sampleReviews.filter((r) => {
    if (search && !r.text.toLowerCase().includes(search.toLowerCase()) && !r.product.toLowerCase().includes(search.toLowerCase())) return false;
    if (filterSentiment && r.sentiment !== filterSentiment) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Review Explorer</h1>
      <div className="flex gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-ink-3" />
          <Input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search reviews..." className="pl-9" />
        </div>
        {["positive", "negative", "neutral"].map((s) => (
          <Button key={s} variant={filterSentiment === s ? "default" : "outline"} size="sm" onClick={() => setFilterSentiment(filterSentiment === s ? "" : s)}>
            {s}
          </Button>
        ))}
      </div>
      <div className="space-y-3">
        {filtered.map((r) => (
          <Card key={r.id}>
            <CardContent className="p-4">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <div className="flex">
                      {[1, 2, 3, 4, 5].map((s) => (
                        <Star key={s} className={`h-3.5 w-3.5 ${s <= r.rating ? "text-accent-amber fill-accent-amber" : "text-surface-3"}`} />
                      ))}
                    </div>
                    <Badge variant={r.sentiment === "positive" ? "success" : r.sentiment === "negative" ? "danger" : "warning"}>
                      {r.sentiment}
                    </Badge>
                    {r.verified && <Badge variant="info">Verified</Badge>}
                  </div>
                  <p className="text-sm">{r.text}</p>
                  <div className="flex items-center gap-3 mt-2 text-xs text-ink-3">
                    <span>{r.product}</span>
                    <span>{r.date}</span>
                    <span>{r.id}</span>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
