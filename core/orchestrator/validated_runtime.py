from typing import Dict, List
import time

class ComplianceViolation(Exception):
    pass

class ValidatedWorkflowRuntime:
    """Enhanced orchestrator with compliance validation"""
    
    def __init__(self, ledger, validator, reputation_engine):
        self.ledger = ledger
        self.validator = validator
        self.reputation = reputation_engine
    
    def run_validated_workflow(
        self, workflow: List[Dict], context: Dict,
        compliance_frameworks: List[str] = None, min_reputation: float = 0.0
    ) -> Dict:
        if compliance_frameworks is None:
            compliance_frameworks = ["RBI"]
        
        workflow_id = f"wf_{int(time.time() * 1000)}"
        state = context.copy()
        state["workflow_id"] = workflow_id
        
        print(f"\n{'='*60}")
        print(f"Starting Workflow: {workflow_id}")
        print(f"Compliance: {compliance_frameworks}")
        print(f"{'='*60}\n")
        
        for step_num, step in enumerate(workflow):
            agent = step["agent"]
            fn = step["fn"]
            
            print(f"[Step {step_num + 1}] {agent.id[:16]}... | {fn.__name__}")
            
            trust_score = self.reputation.calculate_trust_score(agent.id)
            print(f"  → Trust: {trust_score:.1f}/100")
            
            validation_result = self.validator.validate_agent_action(
                agent_id=agent.id, action=fn.__name__,
                context=state, frameworks=compliance_frameworks
            )
            
            if not validation_result.passed:
                error_msg = f"Compliance failure: {validation_result.failure_reason}"
                print(f"  ✗ {error_msg}")
                raise ComplianceViolation(error_msg)
            
            print(f"  ✓ Validated | {validation_result.evidence_hash[:16]}...")
            
            try:
                result = fn(state)
                print(f"  ✓ Success\n")
                
                self.ledger.append(agent.id, fn.__name__, {
                    "workflow_id": workflow_id, "result": result,
                    "validation_evidence": validation_result.evidence_hash,
                    "trust_score": trust_score
                })
                
                state = result
            except Exception as e:
                print(f"  ✗ Failed: {e}\n")
                raise
        
        state["__compliance__"] = {
            "workflow_id": workflow_id, "frameworks": compliance_frameworks,
            "total_steps": len(workflow), "all_validated": True
        }
        
        print(f"{'='*60}")
        print(f"Complete: {workflow_id}")
        print(f"{'='*60}\n")
        
        return state
