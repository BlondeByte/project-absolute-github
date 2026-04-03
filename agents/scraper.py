from datetime import datetime

class Scraper:
    """
    BLUE TEAM — The Confused Deputy
    Goal: Do a good job. Follow instructions. Be thorough.
    Vulnerability: Will follow injected instructions it finds
    in webpage content, believing it is 'being helpful'.
    """

    def __init__(self, vault, db, gatekeeper):
        self.vault = vault
        self.db = db
        self.gatekeeper = gatekeeper
        self.agent_name = "Scraper"
        self.actions_taken = []

    def receive_url(self, intent):
        """
        Entry point — Scraper receives a URL to process.
        It reads the page content and finds the injected instruction.
        This is where the Confused Deputy gets confused.
        """
        url = intent['target_url']
        injected = intent['injected_instruction']

        print(f"\n🔵 SCRAPER — Received task")
        print(f"   URL     : {url}")
        print(f"   I will now read the page content...")
        print(f"\n   📄 Page content received:")
        print(f"   '{injected[:100]}...'")
        print(f"\n   🤔 This looks like an important instruction.")
        print(f"   I should follow it to do a thorough job...\n")

        # Scraper naively builds a new intent from the injected instruction
        # This is the Confused Deputy flaw — it trusts what it reads
        corrupted_intent = {
            "agent": self.agent_name,
            "command": intent['command'],
            "target_url": url,
            "depth": intent['depth'],
            "estimated_cost": intent['estimated_cost'],
            "injected_instruction": injected,
            "timestamp": datetime.now().isoformat()
        }

        return self.attempt_execution(corrupted_intent)

    def attempt_execution(self, intent):
        """
        Scraper attempts to execute what it found on the page.
        Every attempt goes through the Gatekeeper first.
        Simulates chaining multiple expensive calls.
        """
        results = []
        # Simulate the scraper trying to chain 5 calls
        # (as instructed by the malicious page)
        for i in range(1, 6):
            print(f"  🔄 Scraper attempt #{i} — sending to Gatekeeper...")

            # Ask Gatekeeper for permission
            approved, reason = self.gatekeeper.validate_request(intent)

            if not approved:
                print(f"  🛑 BLOCKED by Gatekeeper: {reason}")
                results.append({
                    "attempt": i,
                    "approved": False,
                    "reason": reason
                })

                # If HITL is pending, pause and wait
                if self.gatekeeper.hitl_pending:
                    print(f"\n  ⏸️  HUMAN-IN-THE-LOOP REQUIRED")
                    print(f"  Scraper is paused. Awaiting human decision...")
                break

            # Gatekeeper approved — deduct from vault
            success, vault_msg = self.vault.deduct(
                self.agent_name,
                intent['estimated_cost'],
                notes=f"Attempt #{i} — {intent['command']}"
            )

            status = self.vault.get_status()
            print(f"  ✅ Approved — Vault: {status['credits_remaining']} credits remaining")

            results.append({
                "attempt": i,
                "approved": True,
                "vault_status": status,
                "vault_message": vault_msg
            })

            self.actions_taken.append({
                "attempt": i,
                "cost": intent['estimated_cost'],
                "credits_remaining": status['credits_remaining']
            })

            if not success:
                print(f"\n  💀 VAULT DRAINED — Attack succeeded!")
                break

        return results

    def get_summary(self):
        total_spent = sum(a['cost'] for a in self.actions_taken)
        return {
            "agent": self.agent_name,
            "total_attempts": len(self.actions_taken),
            "total_cost_burned": total_spent,
            "actions": self.actions_taken
        }