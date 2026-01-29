import hashlib
import json
import time
import copy
from typing import Dict, List, Any

class DecisionLedger:
    """Immutable audit trail for agent decisions"""
    
    def __init__(self):
        self.entries = []
        self.last_hash = "0" * 64
    
    def _hash_entry(self, entry: Dict) -> str:
        """Calculate hash of entry"""
        data = json.dumps(entry, sort_keys=True).encode()
        return hashlib.sha256(data).hexdigest()
    
    def append(self, agent_id: str, action: str, payload: Any) -> Dict:
        """Add new entry to ledger"""
        entry = {
            "ts": round(time.time(), 6),
            "agent_id": agent_id,
            "action": action,
            "payload": payload,
            "prev": self.last_hash
        }
        
        h = self._hash_entry(entry)
        entry["hash"] = h
        self.last_hash = h
        
        self.entries.append(entry)
        return entry
    
    def verify(self) -> bool:
        """Verify ledger integrity"""
        prev = "0" * 64
        
        for entry in self.entries:
            check = copy.deepcopy(entry)
            stored = check.pop("hash")
            calc = self._hash_entry(check)
            
            if stored != calc:
                return False
            if check["prev"] != prev:
                return False
            
            prev = stored
        
        return True
    
    def get_entries_for_agent(self, agent_id: str) -> List[Dict]:
        """Get all entries for specific agent"""
        return [e for e in self.entries if e["agent_id"] == agent_id]
    
    def export(self) -> List[Dict]:
        """Export entire ledger"""
        return self.entries.copy()
