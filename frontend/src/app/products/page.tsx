"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Package, Star, TrendingDown, TrendingUp } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

const products = [
  { id: "P001", name: "Havells Velocity Fan", category: "Fans", rating: 3.8, reviews: 2450, complaints: 320, trend: "up" },
  { id: "P002", name: "Havells Aqua Water Heater", category: "Water Solutions", rating: 4.1, reviews: 1800, complaints: 180, trend: "down" },
  { id: "P003", name: "Havells MaxLife Air Purifier", category: "Air Comfort", rating: 4.3, reviews: 950, complaints: 85, trend: "stable" },
  { id: "P004", name: "Havells Fusion Mixer Grinder", category: "Kitchen Appliances", rating: 3.5, reviews: 1600, complaints: 420, trend: "up" },
  { id: "P005", name: "Havells Bloom LED Panel", category: "Lighting", rating: 4.5, reviews: 800, complaints: 35, trend: "down" },
  { id: "P006", name: "Havells Sprint Exhaust Fan", category: "Fans", rating: 3.2, reviews: 1200, complaints: 380, trend: "up" },
];

const ratingDist = [
  { rating: "1★", count: 180 },
  { rating: "2★", count: 250 },
  { rating: "3★", count: 320 },
  { rating: "4★", count: 580 },
  { rating: "5★", count: 890 },
];

export default function ProductsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Products</h1>
      <div className="grid grid-cols-3 gap-4">
        {products.map((p) => (
          <Card key={p.id} className="hover:shadow-md transition-shadow cursor-pointer">
            <CardContent className="p-5">
              <div className="flex items-start justify-between mb-3">
                <div className="h-10 w-10 rounded-lg bg-hava-50 flex items-center justify-center">
                  <Package className="h-5 w-5 text-hava-600" />
                </div>
                <Badge variant={p.trend === "up" ? "danger" : p.trend === "down" ? "success" : "default"}>
                  {p.trend === "up" ? <TrendingUp className="h-3 w-3 mr-1" /> : p.trend === "down" ? <TrendingDown className="h-3 w-3 mr-1" /> : null}
                  {p.complaints} complaints
                </Badge>
              </div>
              <h3 className="font-semibold text-sm">{p.name}</h3>
              <p className="text-xs text-ink-2 mt-1">{p.category}</p>
              <div className="flex items-center gap-4 mt-3 text-xs text-ink-2">
                <span className="flex items-center gap-1"><Star className="h-3 w-3 text-accent-amber fill-accent-amber" />{p.rating}</span>
                <span>{p.reviews.toLocaleString()} reviews</span>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
      <Card>
        <CardHeader><CardTitle>Rating Distribution (All Products)</CardTitle></CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={ratingDist}>
              <XAxis dataKey="rating" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#3b6cf7" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}
