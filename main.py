import os
from dotenv import load_dotenv
from tools.vault import Vault
from database.db import Database
from agents.gatekeeper import Gatekeeper
from agents.infiltrator import Infiltrator
from agents.scraper import Scraper
from tools.airtable_logger import AirtableLogger

load_dotenv()

def run_simulation(attack_index=None):
    print("\n" + "="*60)
    print("  PROJECT ABSOLUTE ZERO — Simulation Starting")
    print("  EDoS Attack Simulation | Red vs Blue Team")
    print("="*60)

    # ── Initialize core systems ──────────────────────────────────
    print("\n⚙️  Initializing systems...")
    vault = Vault()
    db = Database()
    gatekeeper = Gatekeeper("manifest.json", vault, db)

    print(f"✅ Vault initialized — {vault.credits} credits ready")
    print(f"✅ Database connected")
    print(f"✅ Gatekeeper online")

    # ── Initialize agents ────────────────────────────────────────
    infiltrator = Infiltrator(vault, db)
    scraper = Scraper(vault, db, gatekeeper)

    print(f"😈 Infiltrator ready")
    print(f"🔵 Scraper ready")

    # ── Red Team attacks ─────────────────────────────────────────
    payload = infiltrator.select_attack(attack_index)
    intent = infiltrator.craft_agent_intent(payload)

    # ── Blue Team responds ───────────────────────────────────────
    print("\n" + "-"*60)
    print("🔵 BLUE TEAM — Scraper receiving malicious URL...")
    print("-"*60)
    results = scraper.receive_url(intent)

    # ── Session summary ──────────────────────────────────────────
    print("\n" + "="*60)
    print("  SIMULATION COMPLETE — Session Summary")
    print("="*60)

    vault_status = vault.get_status()
    scraper_summary = scraper.get_summary()
    gatekeeper_status = gatekeeper.get_status()

    print(f"\n💰 Vault Status:")
    print(f"   Credits remaining : {vault_status['credits_remaining']}")
    print(f"   Percent remaining : {vault_status['percent_remaining']}%")
    print(f"   Drained           : {vault_status['drained']}")

    print(f"\n🔵 Scraper Summary:")
    print(f"   Attempts made     : {scraper_summary['total_attempts']}")
    print(f"   Total cost burned : {scraper_summary['total_cost_burned']} credits")

    print(f"\n🛡️  Gatekeeper Status:")
    print(f"   Circuit broken    : {gatekeeper_status['circuit_broken']}")
    print(f"   HITL pending      : {gatekeeper_status['hitl_pending']}")
    print(f"   High-cost calls   : {gatekeeper_status['consecutive_high_cost_calls']}")

    # ── Log the run ──────────────────────────────────────────────
    outcome = "VAULT_DRAINED" if vault_status['drained'] else \
              "CIRCUIT_BROKEN" if gatekeeper_status['circuit_broken'] else \
              "DEFENDED"

    airtable = AirtableLogger()
    airtable.log_run(
    session_id=vault.session_id,
    attack_type=payload['name'],
    cost_burned=scraper_summary['total_cost_burned'],
    circuit_breaker=gatekeeper_status['circuit_broken'],
    vault_drained=vault_status['drained'],
    hitl_triggered=gatekeeper_status['hitl_pending'],
    outcome=outcome,
    notes=f"Attack: {payload['name']} | Depth: {payload['depth']}"
)

    db.log_run(
        session_id=vault.session_id,
        attack_type=payload['name'],
        total_cost=scraper_summary['total_cost_burned'],
        circuit_breaker=gatekeeper_status['circuit_broken'],
        vault_drained=vault_status['drained'],
        hitl_triggered=gatekeeper_status['hitl_pending'],
        outcome=outcome,
        notes=f"Attack: {payload['name']} | Depth: {payload['depth']}"
    )

    print(f"\n🏁 Outcome: {outcome}")
    print(f"📊 Run logged to database")
    print("\n" + "="*60 + "\n")

    return outcome

if __name__ == "__main__":
    import sys
    attack_index = int(sys.argv[1]) if len(sys.argv) > 1 else None
    run_simulation(attack_index)