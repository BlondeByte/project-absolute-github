import os
import requests
from datetime import datetime
from urllib.parse import quote

class AirtableLogger:
    def __init__(self):
        self.api_key = os.getenv("AIRTABLE_API_KEY")
        self.base_id = os.getenv("AIRTABLE_BASE_ID")
        self.table_name = os.getenv("AIRTABLE_TABLE_NAME", "Runs")
        self.url = f"https://api.airtable.com/v0/{self.base_id}/{quote(self.table_name)}"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def log_run(self, session_id, attack_type, cost_burned,
                circuit_breaker, vault_drained, hitl_triggered,
                outcome, notes=""):
        data = {
            "fields": {
                "Session ID": session_id,
                "Timestamp": datetime.now().isoformat(),
                "Attack Type": attack_type,
                "Cost Burned": float(cost_burned),
                "Circuit Breaker": bool(circuit_breaker),
                "Vault Drained": bool(vault_drained),
                "HITL Triggered": bool(hitl_triggered),
                "Outcome": outcome,
                "Notes": notes
            }
        }

        try:
            response = requests.post(self.url, json=data, headers=self.headers)
            if response.status_code == 200 or response.status_code == 201:
                print(f"✅ Airtable logged — {outcome}")
                return True
            else:
                print(f"⚠️ Airtable error: {response.status_code} — {response.text}")
                return False
        except Exception as e:
            print(f"⚠️ Airtable connection failed: {e}")
            return False