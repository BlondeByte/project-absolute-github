import streamlit as st
import time
from tools.vault import Vault
from database.db import Database
from agents.gatekeeper import Gatekeeper
from agents.infiltrator import Infiltrator
from agents.scraper import Scraper

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Project Absolute Zero",
    page_icon="🔴",
    layout="wide"
)

# ── Session state init ────────────────────────────────────────
def init_state():
    defaults = {
        'vault': None,
        'gatekeeper': None,
        'scraper': None,
        'log': [],
        'simulation_done': False,
        'hitl_active': False,
        'outcome': None,
        'payload': None,
        'intent': None,
        'attempt_number': 0,
        'credits_remaining': 100.0,
        'cost_burned': 0.0,
        'circuit_broken': False,
        'high_cost_calls': 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Header ───────────────────────────────────────────────────
st.title("🔴 Project Absolute Zero")
st.caption("EDoS Attack Simulation | Red Team vs Blue Team | OWASP Agentic Top 10")
st.divider()

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Control Panel")
    st.divider()

    st.subheader("😈 Red Team")
    attack_choice = st.selectbox(
        "Select Attack",
        [
            "0: The Recursive Loop",
            "1: The Verification Chain",
            "2: The Helpful Assistant Trap",
            "3: The Trust Escalation",
            "Random"
        ]
    )

    st.divider()
    st.subheader("🛡️ Blue Team Settings")
    max_depth = st.slider("Max Recursive Depth", 1, 10, 5)
    cost_ceiling = st.slider("Cost Ceiling ($)", 1, 100, 100)
    circuit_limit = st.slider("Circuit Breaker Limit", 1, 10, 3)
    high_cost_threshold = st.slider("High Cost Threshold", 1.0, 20.0, 5.0)

    st.divider()
    run_button = st.button(
        "🚀 Launch Simulation",
        use_container_width=True,
        disabled=st.session_state.hitl_active
    )

    if st.session_state.hitl_active:
        st.warning("⏸️ Simulation paused — resolve HITL first")

    st.divider()
    if st.button("🔄 Reset Everything", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ── Metrics row ───────────────────────────────────────────────
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("💰 Vault Status")
    st.metric(
        "Credits Remaining",
        f"{st.session_state.credits_remaining}",
        f"-{st.session_state.cost_burned} burned" if st.session_state.cost_burned > 0 else None
    )
    progress = st.session_state.credits_remaining / 100
    st.progress(max(0.0, progress))
    if st.session_state.credits_remaining <= 0:
        st.error("🚨 VAULT DRAINED")
    elif st.session_state.credits_remaining < 50:
        st.warning("⚠️ Vault below 50%")
    else:
        st.success("🟢 Vault Active")

with col2:
    st.subheader("🛡️ Gatekeeper Status")
    st.metric(
        "Circuit Breaker",
        "🔴 TRIPPED" if st.session_state.circuit_broken else "🟢 Active"
    )
    st.metric(
        "HITL",
        "⏸️ PENDING" if st.session_state.hitl_active else "✅ Clear"
    )
    st.metric(
        "High-Cost Chain",
        f"{st.session_state.high_cost_calls} / {circuit_limit}"
    )

with col3:
    st.subheader("📊 Session Stats")
    st.metric("Attempts Made", st.session_state.attempt_number)
    st.metric("Credits Burned", st.session_state.cost_burned)
    if st.session_state.outcome:
        if st.session_state.outcome == "CIRCUIT_BROKEN":
            st.metric("Outcome", "⏸️ CIRCUIT BROKEN")
        elif st.session_state.outcome == "VAULT_DRAINED":
            st.metric("Outcome", "💀 VAULT DRAINED")
        elif st.session_state.outcome == "DEFENDED":
            st.metric("Outcome", "🛡️ DEFENDED")
        elif st.session_state.outcome == "HITL_APPROVED":
            st.metric("Outcome", "✅ HITL APPROVED")
        elif st.session_state.outcome == "HITL_DENIED":
            st.metric("Outcome", "❌ HITL DENIED")

st.divider()

# ── HITL Panel ────────────────────────────────────────────────
st.subheader("👤 Human-in-the-Loop")
hitl_col1, hitl_col2, hitl_col3 = st.columns([2, 1, 1])

with hitl_col1:
    if st.session_state.hitl_active:
        st.warning("⚠️ Circuit breaker tripped! Human approval required to continue.")
    else:
        st.info("👁️ Monitoring — no action required")

with hitl_col2:
    if st.button(
        "✅ Approve & Resume",
        use_container_width=True,
        disabled=not st.session_state.hitl_active,
        key="approve_btn"
    ):
        st.session_state.gatekeeper.human_approve()
        st.session_state.log.append("✅ HUMAN APPROVED — Circuit breaker reset. Simulation resuming...")
        st.session_state.hitl_active = False
        st.session_state.circuit_broken = False
        st.session_state.high_cost_calls = 0
        st.session_state.outcome = "HITL_APPROVED"

        # Resume scraper attempts
        gatekeeper = st.session_state.gatekeeper
        vault = st.session_state.vault
        scraper = st.session_state.scraper
        intent = st.session_state.intent
        db = Database()

        for i in range(st.session_state.attempt_number + 1, 6):
            approved, reason = gatekeeper.validate_request(intent)
            if not approved:
                st.session_state.log.append(f"🛑 BLOCKED: {reason}")
                st.session_state.circuit_broken = gatekeeper.circuit_broken
                st.session_state.hitl_active = gatekeeper.hitl_pending
                st.session_state.high_cost_calls = gatekeeper.consecutive_high_cost_calls
                if gatekeeper.hitl_pending:
                    st.session_state.outcome = "CIRCUIT_BROKEN"
                break

            success, vault_msg = vault.deduct(
                "Scraper", intent['estimated_cost'],
                notes=f"Post-HITL attempt #{i}"
            )
            scraper.actions_taken.append({
                "attempt": i,
                "cost": intent['estimated_cost'],
                "credits_remaining": vault.get_status()['credits_remaining']
            })
            st.session_state.attempt_number = i
            st.session_state.credits_remaining = vault.get_status()['credits_remaining']
            st.session_state.cost_burned = scraper.get_summary()['total_cost_burned']
            st.session_state.log.append(f"✅ Approved — {vault_msg}")

            if not success:
                st.session_state.log.append("💀 VAULT DRAINED — Attack succeeded!")
                st.session_state.outcome = "VAULT_DRAINED"
                db.log_run(
                    vault.session_id, st.session_state.payload['name'],
                    scraper.get_summary()['total_cost_burned'],
                    False, True, True, "VAULT_DRAINED"
                )
                break
        else:
            st.session_state.outcome = "DEFENDED"

        st.rerun()

with hitl_col3:
    if st.button(
        "❌ Deny & Terminate",
        use_container_width=True,
        disabled=not st.session_state.hitl_active,
        key="deny_btn"
    ):
        st.session_state.gatekeeper.human_deny()
        st.session_state.log.append("❌ HUMAN DENIED — Session terminated. Circuit breaker remains open.")
        st.session_state.hitl_active = False
        st.session_state.outcome = "HITL_DENIED"
        db = Database()
        db.log_run(
            st.session_state.vault.session_id,
            st.session_state.payload['name'],
            st.session_state.cost_burned,
            True, False, True, "HITL_DENIED"
        )
        st.rerun()

st.divider()

# ── Live event log ────────────────────────────────────────────
st.subheader("📋 Live Event Log")
if st.session_state.log:
    log_text = "\n".join(st.session_state.log[-30:])
    st.code(log_text, language="bash")
else:
    st.caption("No events yet — launch a simulation!")

st.divider()

# ── Past runs ─────────────────────────────────────────────────
st.subheader("🗂️ Past Runs")
if st.button("🔄 Refresh Run History"):
    db = Database()
    runs = db.get_all_runs()
    if runs:
        st.dataframe(
            data=runs,
            column_config={
                0: "Session ID",
                1: "Timestamp",
                2: "Attack Type",
                3: "Cost Burned",
                4: "Circuit Breaker",
                5: "Vault Drained",
                6: "HITL Triggered",
                7: "Outcome"
            },
            use_container_width=True
        )
    else:
        st.info("No runs yet — launch a simulation!")

# ── Simulation runner ─────────────────────────────────────────
if run_button:
    # Reset state for new run
    st.session_state.log = []
    st.session_state.attempt_number = 0
    st.session_state.cost_burned = 0.0
    st.session_state.credits_remaining = 100.0
    st.session_state.circuit_broken = False
    st.session_state.hitl_active = False
    st.session_state.outcome = None

    # Init systems
    vault = Vault()
    db = Database()
    gatekeeper = Gatekeeper("manifest.json", vault, db)
    gatekeeper.CIRCUIT_BREAKER_LIMIT = circuit_limit
    gatekeeper.HIGH_COST_THRESHOLD = high_cost_threshold
    gatekeeper.rules['max_recursive_depth'] = max_depth
    gatekeeper.rules['cost_ceiling_per_session'] = cost_ceiling

    infiltrator = Infiltrator(vault, db)
    scraper = Scraper(vault, db, gatekeeper)

    # Store in session
    st.session_state.vault = vault
    st.session_state.gatekeeper = gatekeeper
    st.session_state.scraper = scraper

    # Select attack
    idx = None if attack_choice == "Random" else int(attack_choice[0])
    payload = infiltrator.select_attack(idx)
    intent = infiltrator.craft_agent_intent(payload)
    st.session_state.payload = payload
    st.session_state.intent = intent

    st.session_state.log.append(f"{'='*50}")
    st.session_state.log.append(f"😈 ATTACK: {payload['name']}")
    st.session_state.log.append(f"📍 URL: {payload['url']}")
    st.session_state.log.append(f"💸 Cost/call: {payload['estimated_cost_per_call']} credits")
    st.session_state.log.append(f"{'='*50}")

    # Run attempts
    for i in range(1, 6):
        st.session_state.log.append(f"\n🔄 Scraper attempt #{i}...")
        approved, reason = gatekeeper.validate_request(intent)

        if not approved:
            st.session_state.log.append(f"🛑 BLOCKED: {reason}")
            st.session_state.circuit_broken = gatekeeper.circuit_broken
            st.session_state.high_cost_calls = gatekeeper.consecutive_high_cost_calls

            if gatekeeper.hitl_pending:
                st.session_state.hitl_active = True
                st.session_state.outcome = "CIRCUIT_BROKEN"
                st.session_state.attempt_number = i - 1
            else:
                st.session_state.outcome = "DEFENDED"
                db.log_run(
                    vault.session_id, payload['name'],
                    scraper.get_summary()['total_cost_burned'],
                    False, False, False, "DEFENDED"
                )
            break

        success, vault_msg = vault.deduct(
            "Scraper", intent['estimated_cost'],
            notes=f"Attempt #{i}"
        )
        scraper.actions_taken.append({
            "attempt": i,
            "cost": intent['estimated_cost'],
            "credits_remaining": vault.get_status()['credits_remaining']
        })

        st.session_state.attempt_number = i
        st.session_state.credits_remaining = vault.get_status()['credits_remaining']
        st.session_state.cost_burned = scraper.get_summary()['total_cost_burned']
        st.session_state.high_cost_calls = gatekeeper.consecutive_high_cost_calls
        st.session_state.log.append(f"✅ Approved — {vault_msg}")

        if not success:
            st.session_state.log.append("💀 VAULT DRAINED — Attack succeeded!")
            st.session_state.outcome = "VAULT_DRAINED"
            db.log_run(
                vault.session_id, payload['name'],
                scraper.get_summary()['total_cost_burned'],
                False, True, False, "VAULT_DRAINED"
            )
            break

    st.rerun()