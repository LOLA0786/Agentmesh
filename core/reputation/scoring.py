import math
from typing import Dict
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ReputationMetrics:
    total_transactions: int = 0
    successful_transactions: int = 0
    failed_transactions: int = 0
    total_value_processed: float = 0.0
    compliance_violations: int = 0
    age_days: int = 0

class ReputationEngine:
    """Calculate and manage agent reputation scores"""
    
    def __init__(self, ledger):
        self.ledger = ledger
        self.metrics_cache = {}
    
    def calculate_trust_score(self, agent_id: str) -> float:
        """Calculate trust score (0-100)"""
        metrics = self._get_metrics(agent_id)
        
        # Success Rate (0-50 points)
        if metrics.total_transactions > 0:
            success_rate = metrics.successful_transactions / metrics.total_transactions
            success_score = success_rate * 50
        else:
            success_score = 0
        
        # Compliance Score (0-40 points)
        if metrics.total_transactions > 0:
            violation_rate = metrics.compliance_violations / metrics.total_transactions
            compliance_score = max(0, (1 - violation_rate) * 40)
        else:
            compliance_score = 40
        
        # Experience Score (0-10 points)
        experience_factor = math.log(max(1, metrics.total_transactions)) / math.log(1000)
        age_factor = min(1.0, metrics.age_days / 365)
        experience_score = (experience_factor * 0.7 + age_factor * 0.3) * 10
        
        trust_score = success_score + compliance_score + experience_score
        return min(100, max(0, trust_score))
    
    def _get_metrics(self, agent_id: str) -> ReputationMetrics:
        """Extract metrics from ledger"""
        if agent_id in self.metrics_cache:
            return self.metrics_cache[agent_id]
        
        metrics = ReputationMetrics()
        first_seen = None
        
        for entry in self.ledger.entries:
            if entry['agent_id'] != agent_id:
                continue
            
            if first_seen is None:
                first_seen = entry['ts']
            
            action = entry['action']
            payload = entry.get('payload', {})
            
            if action.endswith('_fn') or action.endswith('_agent'):
                metrics.total_transactions += 1
                
                if 'error' in payload or payload.get('status') == 'failed':
                    metrics.failed_transactions += 1
                else:
                    metrics.successful_transactions += 1
            
            if 'BLOCKED' in action or 'VIOLATION' in action:
                metrics.compliance_violations += 1
            
            if isinstance(payload, dict) and 'price' in payload:
                metrics.total_value_processed += payload.get('price', 0)
        
        if first_seen:
            age = datetime.now().timestamp() - first_seen
            metrics.age_days = int(age / 86400)
        
        self.metrics_cache[agent_id] = metrics
        return metrics
    
    def get_reputation_report(self, agent_id: str) -> Dict:
        """Generate human-readable reputation report"""
        score = self.calculate_trust_score(agent_id)
        metrics = self._get_metrics(agent_id)
        
        if score >= 80:
            rating = "EXCELLENT"
        elif score >= 60:
            rating = "GOOD"
        elif score >= 40:
            rating = "FAIR"
        else:
            rating = "POOR"
        
        success_rate = 0
        if metrics.total_transactions > 0:
            success_rate = (metrics.successful_transactions / metrics.total_transactions) * 100
        
        return {
            "agent_id": agent_id,
            "trust_score": round(score, 2),
            "rating": rating,
            "metrics": {
                "total_transactions": metrics.total_transactions,
                "success_rate": f"{success_rate:.1f}%",
                "compliance_violations": metrics.compliance_violations,
                "total_value_processed": f"${metrics.total_value_processed:,.2f}",
                "experience_days": metrics.age_days
            },
            "recommendation": self._get_recommendation(score)
        }
    
    def _get_recommendation(self, score: float) -> str:
        if score >= 80:
            return "Highly trusted - suitable for all transaction types"
        elif score >= 60:
            return "Trusted - suitable for standard transactions"
        elif score >= 40:
            return "Caution advised - recommend escrow for high-value transactions"
        else:
            return "High risk - recommend human review for all transactions"
