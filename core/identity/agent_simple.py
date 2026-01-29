import uuid
from typing import Dict

class AgentIdentity:
    """Agent identity (simplified for demo)"""
    
    def __init__(self, agent_type: str = "generic"):
        self.id = str(uuid.uuid4())
        self.agent_type = agent_type
        self.created_at = None
    
    def export(self) -> Dict:
        """Export public identity"""
        return {
            "agent_id": self.id,
            "agent_type": self.agent_type
        }
    
    def __repr__(self):
        return f"Agent({self.agent_type}:{self.id[:8]}...)"
