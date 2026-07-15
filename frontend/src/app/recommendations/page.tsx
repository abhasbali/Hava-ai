"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Lightbulb, AlertTriangle, ArrowRight } from "lucide-react";
import { priorityColor } from "@/lib/utils";

const recommendations = [
  { title: "Address Noise Vibration: Bearing wear or misalignment", priority: "critical", cluster: "noise_vibration", count: 87, description: "Based on 87 customer complaints about noise vibration, the probable root cause is bearing wear or misalignment. Recommend immediate investigation." },
  { title: "Address Durability: Substandard material grade", priority: "critical", cluster: "durability", count: 58, description: "Based on 58 complaints about durability, materials used may not meet quality standards. Recommend material testing audit." },
  { title: "Address Motor Quality: Winding insulation failure", priority: "high", cluster: "motor_quality", count: 64, description: "Motor winding insulation failures detected across 64 complaints. Recommend supplier quality review." },
  { title: "Improve Installation: Unclear instruction documentation", priority: "high", cluster: "installation", count: 45, description: "Installation difficulty reported 45 times. Recommend instruction manual redesign with visual guides." },
  { title: "Address Safety: Insulation class mismatch", priority: "critical", cluster: "safety", count: 28, description: "Safety concerns identified in 28 reviews. Recommend safety testing protocol review." },
  { title: "Address Water Leakage: O-ring seal degradation", priority: "medium", cluster: "water_leakage", count: 22, description: "Water leakage in 22 complaints likely due to seal degradation. Recommend seal material upgrade." },
];

export default function RecommendationsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Recommendations</h1>
      <div className="space-y-4">
        {recommendations.map((rec, i) => (
          <Card key={i} className="hover:shadow-md transition-shadow">
            <CardContent className="p-5">
              <div className="flex items-start gap-4">
                <div className={`mt-0.5 h-10 w-10 rounded-lg flex items-center justify-center ${rec.priority === "critical" ? "bg-red-50" : rec.priority === "high" ? "bg-orange-50" : "bg-amber-50"}`}>
                  <Lightbulb className={`h-5 w-5 ${rec.priority === "critical" ? "text-red-600" : rec.priority === "high" ? "text-orange-600" : "text-amber-600"}`} />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-semibold text-sm">{rec.title}</h3>
                    <Badge className={priorityColor(rec.priority)}>{rec.priority.toUpperCase()}</Badge>
                  </div>
                  <p className="text-sm text-ink-1">{rec.description}</p>
                  <div className="flex items-center gap-3 mt-2">
                    <Badge variant="info">{rec.cluster.replace(/_/g, " ")}</Badge>
                    <span className="text-xs text-ink-3">{rec.count} supporting complaints</span>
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
