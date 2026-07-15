export interface Review {
  review_id: string;
  product_id: string;
  product_title: string;
  rating: number;
  review_text: string;
  review_title?: string;
  reviewer_id?: string;
  verified_purchase: boolean;
  helpful_votes: number;
  review_date?: string;
  source: string;
  havells_category?: string;
  sentiment?: { sentiment: string; score: number; confidence: number };
  aspects?: string[];
}

export interface Agent {
  name: string;
  persona: string;
  description: string;
  capabilities: string[];
  status: "healthy" | "unhealthy" | "unknown";
  metrics: { total_tasks: number; avg_latency_ms: number };
}

export interface GroundedResponse {
  answer: string;
  supporting_review_ids: string[];
  supporting_quotes: string[];
  evidence_count: number;
  confidence_score: number;
  verified: boolean;
  insufficient_evidence: boolean;
}

export interface WorkflowStep {
  step: string;
  status: string;
  time_ms: number;
  timestamp: string;
}

export interface Trend {
  aspect: string;
  direction: "growing" | "declining" | "stable" | "emerging";
  total_mentions: number;
  data_points: Array<{ month: string; count: number }>;
}

export interface Recommendation {
  title: string;
  description: string;
  priority: "critical" | "high" | "medium" | "low";
  cluster: string;
  evidence_count: number;
}
