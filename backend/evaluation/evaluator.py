"""Evaluation module for HAVA platform metrics."""
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import time


@dataclass
class EvaluationResult:
    metric: str
    value: float
    details: Dict[str, Any] = field(default_factory=dict)


class HAVAEvaluator:
    """Evaluates system performance across multiple dimensions."""

    def aspect_precision(self, predicted: List[str], ground_truth: List[str]) -> EvaluationResult:
        if not predicted:
            return EvaluationResult("aspect_precision", 0.0)
        tp = len(set(predicted) & set(ground_truth))
        precision = tp / len(predicted)
        return EvaluationResult("aspect_precision", round(precision, 4))

    def aspect_recall(self, predicted: List[str], ground_truth: List[str]) -> EvaluationResult:
        if not ground_truth:
            return EvaluationResult("aspect_recall", 0.0)
        tp = len(set(predicted) & set(ground_truth))
        recall = tp / len(ground_truth)
        return EvaluationResult("aspect_recall", round(recall, 4))

    def aspect_f1(self, predicted: List[str], ground_truth: List[str]) -> EvaluationResult:
        p = self.aspect_precision(predicted, ground_truth).value
        r = self.aspect_recall(predicted, ground_truth).value
        f1 = 2 * p * r / (p + r) if (p + r) > 0 else 0.0
        return EvaluationResult("aspect_f1", round(f1, 4))

    def sentiment_accuracy(
        self, predictions: List[str], ground_truth: List[str]
    ) -> EvaluationResult:
        if not predictions or len(predictions) != len(ground_truth):
            return EvaluationResult("sentiment_accuracy", 0.0)
        correct = sum(1 for p, g in zip(predictions, ground_truth) if p == g)
        return EvaluationResult("sentiment_accuracy", round(correct / len(predictions), 4))

    def evidence_recall(
        self, retrieved_ids: List[str], relevant_ids: List[str]
    ) -> EvaluationResult:
        if not relevant_ids:
            return EvaluationResult("evidence_recall", 0.0)
        found = len(set(retrieved_ids) & set(relevant_ids))
        return EvaluationResult("evidence_recall", round(found / len(relevant_ids), 4))

    def citation_precision(
        self, cited_ids: List[str], actually_supporting: List[str]
    ) -> EvaluationResult:
        if not cited_ids:
            return EvaluationResult("citation_precision", 0.0)
        correct = len(set(cited_ids) & set(actually_supporting))
        return EvaluationResult("citation_precision", round(correct / len(cited_ids), 4))

    def retrieval_recall_at_k(
        self, retrieved: List[str], relevant: List[str], k: int = 10
    ) -> EvaluationResult:
        top_k = set(retrieved[:k])
        relevant_set = set(relevant)
        if not relevant_set:
            return EvaluationResult(f"recall@{k}", 0.0)
        found = len(top_k & relevant_set)
        return EvaluationResult(f"recall@{k}", round(found / len(relevant_set), 4))

    def mrr(self, retrieved: List[str], relevant: List[str]) -> EvaluationResult:
        relevant_set = set(relevant)
        for i, item in enumerate(retrieved):
            if item in relevant_set:
                return EvaluationResult("mrr", round(1.0 / (i + 1), 4))
        return EvaluationResult("mrr", 0.0)

    def faithfulness(
        self, claims: List[str], evidence: List[Dict[str, Any]]
    ) -> EvaluationResult:
        if not claims:
            return EvaluationResult("faithfulness", 1.0)
        evidence_texts = " ".join(e.get("sentence", e.get("text", "")) for e in evidence).lower()
        supported = 0
        for claim in claims:
            words = claim.lower().split()
            overlap = sum(1 for w in words if w in evidence_texts) / max(len(words), 1)
            if overlap > 0.3:
                supported += 1
        return EvaluationResult("faithfulness", round(supported / len(claims), 4))

    def hallucination_rate(
        self, response: str, evidence: List[Dict[str, Any]]
    ) -> EvaluationResult:
        if not response or response == "Insufficient evidence available.":
            return EvaluationResult("hallucination_rate", 0.0)
        evidence_texts = " ".join(e.get("sentence", e.get("text", "")) for e in evidence).lower()
        sentences = [s.strip() for s in response.split(".") if len(s.strip()) > 10]
        if not sentences:
            return EvaluationResult("hallucination_rate", 0.0)
        hallucinated = 0
        for sent in sentences:
            words = sent.lower().split()
            overlap = sum(1 for w in words if w in evidence_texts) / max(len(words), 1)
            if overlap < 0.15:
                hallucinated += 1
        return EvaluationResult(
            "hallucination_rate", round(hallucinated / len(sentences), 4)
        )

    def grounding_accuracy(
        self, response_claims: List[str], review_ids: List[str], evidence: List[Dict]
    ) -> EvaluationResult:
        if not response_claims:
            return EvaluationResult("grounding_accuracy", 1.0)
        grounded = sum(1 for c in response_claims if any(
            c.lower() in e.get("sentence", "").lower() for e in evidence
        ))
        return EvaluationResult(
            "grounding_accuracy", round(grounded / len(response_claims), 4)
        )

    def agent_latency(self, execution_times: Dict[str, float]) -> EvaluationResult:
        if not execution_times:
            return EvaluationResult("agent_latency", 0.0)
        avg = sum(execution_times.values()) / len(execution_times)
        return EvaluationResult("agent_latency_ms", round(avg, 2), details=execution_times)

    def workflow_latency(self, start_time: float, end_time: float) -> EvaluationResult:
        return EvaluationResult("workflow_latency_ms", round((end_time - start_time) * 1000, 2))

    def run_full_evaluation(
        self,
        predicted_aspects: List[str],
        true_aspects: List[str],
        predicted_sentiments: List[str],
        true_sentiments: List[str],
        retrieved_evidence: List[Dict],
        relevant_ids: List[str],
        response: str,
        claims: List[str],
    ) -> Dict[str, EvaluationResult]:
        retrieved_ids = [e.get("review_id", "") for e in retrieved_evidence]
        return {
            "aspect_precision": self.aspect_precision(predicted_aspects, true_aspects),
            "aspect_recall": self.aspect_recall(predicted_aspects, true_aspects),
            "aspect_f1": self.aspect_f1(predicted_aspects, true_aspects),
            "sentiment_accuracy": self.sentiment_accuracy(predicted_sentiments, true_sentiments),
            "evidence_recall": self.evidence_recall(retrieved_ids, relevant_ids),
            "citation_precision": self.citation_precision(retrieved_ids, relevant_ids),
            "recall@5": self.retrieval_recall_at_k(retrieved_ids, relevant_ids, 5),
            "recall@10": self.retrieval_recall_at_k(retrieved_ids, relevant_ids, 10),
            "mrr": self.mrr(retrieved_ids, relevant_ids),
            "faithfulness": self.faithfulness(claims, retrieved_evidence),
            "hallucination_rate": self.hallucination_rate(response, retrieved_evidence),
            "grounding_accuracy": self.grounding_accuracy(claims, retrieved_ids, retrieved_evidence),
        }
