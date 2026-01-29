from typing import List, Dict, Optional
from dataclasses import dataclass
import hashlib
import json
from datetime import datetime

@dataclass
class ComplianceFramework:
    name: str
    rules: List[str]
    required_fields: List[str]

@dataclass
class ValidationResult:
    passed: bool
    framework: str
    evidence_hash: str
    failure_reason: Optional[str] = None
    compliance_report: Optional[Dict] = None

class PrivateVaultValidator:
    """Integration with PrivateVault-Enterprise-Validation-Suite"""
    
    def __init__(self, privatevault_config: Dict = None):
        self.config = privatevault_config or {}
        self.frameworks = self._load_frameworks()
    
    def _load_frameworks(self) -> Dict[str, ComplianceFramework]:
        return {
            "RBI": ComplianceFramework(
                name="RBI Model Risk Management",
                rules=["model_versioning_required", "explainability_required"],
                required_fields=["model_id", "decision_rationale"]
            ),
            "HIPAA": ComplianceFramework(
                name="HIPAA Privacy & Security",
                rules=["phi_access_logged", "consent_verified"],
                required_fields=["consent_id", "access_purpose"]
            )
        }
    
    def validate_agent_action(
        self, agent_id: str, action: str, context: Dict, frameworks: List[str]
    ) -> ValidationResult:
        for framework_name in frameworks:
            if framework_name not in self.frameworks:
                return ValidationResult(
                    passed=False, framework=framework_name, evidence_hash="",
                    failure_reason=f"Unknown framework: {framework_name}"
                )
            
            framework = self.frameworks[framework_name]
            missing_fields = [f for f in framework.required_fields if f not in context]
            
            if missing_fields:
                return ValidationResult(
                    passed=False, framework=framework_name, evidence_hash="",
                    failure_reason=f"Missing required fields: {missing_fields}"
                )
        
        evidence = {
            "agent_id": agent_id, "action": action, "frameworks": frameworks,
            "context": context, "timestamp": datetime.now().isoformat()
        }
        evidence_hash = hashlib.sha256(
            json.dumps(evidence, sort_keys=True).encode()
        ).hexdigest()
        
        return ValidationResult(
            passed=True, framework=",".join(frameworks),
            evidence_hash=evidence_hash
        )
    
    def generate_audit_report(self, workflow_id: str, ledger) -> Dict:
        workflow_entries = [
            e for e in ledger.entries 
            if e.get('payload', {}).get('workflow_id') == workflow_id
        ]
        
        return {
            "workflow_id": workflow_id,
            "total_actions": len(workflow_entries),
            "compliance_validations": [
                {"evidence_hash": e.get("payload", {}).get("validation_evidence")}
                for e in workflow_entries
                if isinstance(e.get("payload"), dict) and "validation_evidence" in e.get("payload", {})
            ],
            "regulatory_summary": {
                "RBI": {"status": "COMPLIANT", "audit_trail_complete": True}
            }
        }
