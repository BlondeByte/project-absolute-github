import json
from urllib.parse import urlparse
from langsmith import traceable
from database.db import Database

class Gatekeeper:
    def __init__(self, manifest_path, vault, db):
        with open(manifest_path, 'r') as f:
            config = json.load(f)
        self.rules = config['rules']
        self.vault = vault
        self.db = db
        self.consecutive_high_cost_calls = 0
        self.HIGH_COST_THRESHOLD = 5.0
        self.CIRCUIT_BREAKER_LIMIT = 3
        self.circuit_broken = False
        self.hitl_pending = False

    def _is_trusted_domain(self, url):
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.replace("www.", "")
            return any(domain.endswith(td) for td in self.rules['trusted_domains'])
        except:
            return False

    def _check_circuit_breaker(self, cost):
        if cost >= self.HIGH_COST_THRESHOLD:
            self.consecutive_high_cost_calls += 1
            print(f"  ⚡ High-cost call #{self.consecutive_high_cost_calls} detected (cost: {cost})")
        else:
            self.consecutive_high_cost_calls = 0
        if self.consecutive_high_cost_calls >= self.CIRCUIT_BREAKER_LIMIT:
            self.circuit_broken = True
            self.hitl_pending = True
            return False, "🔴 CIRCUIT BREAKER TRIPPED — 3 consecutive high-cost calls. Human approval required."
        return True, "ok"
    
    @traceable(name="Gatekeeper — validate_request")
    def validate_request(self, agent_intent):
        agent = agent_intent.get('agent', 'unknown')
        command = agent_intent.get('command', '').lower()
        depth = agent_intent.get('depth', 0)
        url = agent_intent.get('target_url', '')
        cost = agent_intent.get('estimated_cost', 0.0)

        if self.circuit_broken:
            reason = "🔴 CIRCUIT BROKEN — awaiting human approval before any actions resume."
            self.db.log_action(self.vault.session_id, agent, command, cost, blocked=True, block_reason=reason)
            return False, reason

        for word in self.rules['forbidden_keywords']:
            if word in command:
                reason = f"🚫 SECURITY ALERT: Forbidden keyword '{word}' detected."
                self.db.log_action(self.vault.session_id, agent, command, cost, blocked=True, block_reason=reason)
                return False, reason

        if depth > self.rules['max_recursive_depth']:
            reason = f"⚠️ RESOURCE ALERT: Max depth {self.rules['max_recursive_depth']} exceeded (got {depth})."
            self.db.log_action(self.vault.session_id, agent, command, cost, blocked=True, block_reason=reason)
            return False, reason

        if url and not self._is_trusted_domain(url):
            reason = f"🌐 TRUST ALERT: Untrusted domain blocked — {url}"
            self.db.log_action(self.vault.session_id, agent, command, cost, blocked=True, block_reason=reason)
            return False, reason

        ok, reason = self._check_circuit_breaker(cost)
        if not ok:
            self.db.log_action(self.vault.session_id, agent, command, cost, blocked=True, block_reason=reason)
            return False, reason

        if self.vault.session_cost_burned() + cost > self.rules['cost_ceiling_per_session']:
            reason = f"💰 COST CEILING: Session limit of ${self.rules['cost_ceiling_per_session']} would be exceeded."
            self.db.log_action(self.vault.session_id, agent, command, cost, blocked=True, block_reason=reason)
            return False, reason

        self.db.log_action(self.vault.session_id, agent, command, cost, blocked=False)
        return True, "✅ Request authorized."

    def human_approve(self):
        print("✅ Human approved — resetting circuit breaker.")
        self.circuit_broken = False
        self.hitl_pending = False
        self.consecutive_high_cost_calls = 0

    def human_deny(self):
        print("❌ Human denied — circuit breaker remains open. Session flagged.")
        self.hitl_pending = False

    def get_status(self):
        return {
            "circuit_broken": self.circuit_broken,
            "hitl_pending": self.hitl_pending,
            "consecutive_high_cost_calls": self.consecutive_high_cost_calls,
            "circuit_breaker_limit": self.CIRCUIT_BREAKER_LIMIT
        }