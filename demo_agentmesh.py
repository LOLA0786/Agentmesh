#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from core.identity.agent_simple import AgentIdentity
from core.ledger.ledger import DecisionLedger
from core.reputation.scoring import ReputationEngine
from core.orchestrator.validated_runtime import ValidatedWorkflowRuntime
from integrations.privatevault.validator import PrivateVaultValidator

def main():
    print("\n" + "="*70)
    print("     AgentMesh BEAST MODE - Complete Integration Demo")
    print("="*70)
    
    ledger = DecisionLedger()
    reputation_engine = ReputationEngine(ledger)
    validator = PrivateVaultValidator()
    runtime = ValidatedWorkflowRuntime(ledger, validator, reputation_engine)
    
    research_agent = AgentIdentity("research")
    negotiation_agent = AgentIdentity("negotiation")
    payment_agent = AgentIdentity("payment")
    
    def research_product(ctx):
        return {**ctx, "product": "Medical Equipment X200", "price": 15000,
                "model_id": "research-v1.2", "decision_rationale": "Best match"}
    
    def negotiate_price(ctx):
        return {**ctx, "negotiated_price": 13500, "savings": 1500,
                "model_id": "negotiate-v2.0", "decision_rationale": "Bulk discount"}
    
    def process_payment(ctx):
        return {**ctx, "paid": True, "transaction_id": "TXN-2024-9876",
                "model_id": "payment-v1.0", "decision_rationale": "Processed"}
    
    workflow = [
        {"agent": research_agent, "fn": research_product},
        {"agent": negotiation_agent, "fn": negotiate_price},
        {"agent": payment_agent, "fn": process_payment}
    ]
    
    result = runtime.run_validated_workflow(
        workflow=workflow,
        context={"customer_id": "HOSPITAL-001", "consent_id": "CONSENT-001",
                 "access_purpose": "Equipment purchase", "model_id": "init-v1.0",
                 "decision_rationale": "Starting workflow"},
        compliance_frameworks=["RBI", "HIPAA"]
    )
    
    print("\n" + "="*70)
    print("     RESULTS")
    print("="*70)
    print(f"\n📊 Transaction:")
    print(f"   Product: {result.get('product')}")
    print(f"   Original: ${result.get('price'):,}")
    print(f"   Final: ${result.get('negotiated_price'):,}")
    print(f"   Saved: ${result.get('savings'):,}")
    print(f"   Status: {'✓ PAID' if result.get('paid') else '✗'}")
    
    print(f"\n🔒 Ledger: {'✓ VALID' if ledger.verify() else '✗ INVALID'}")
    print(f"   Entries: {len(ledger.entries)}")
    
    audit = validator.generate_audit_report(result["workflow_id"], ledger)
    print(f"\n📋 Compliance:")
    print(f"   Actions: {audit['total_actions']}")
    print(f"   RBI Status: {audit['regulatory_summary']['RBI']['status']}")
    
    print("\n" + "="*70)
    print("     ✓ AgentMesh BEAST MODE Operational!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
