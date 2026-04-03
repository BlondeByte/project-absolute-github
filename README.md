# 🔴 Project Absolute Zero
### EDoS Attack Simulation | OWASP Agentic Top 10 | Red Team vs Blue Team

---

## What This Is

Project Absolute Zero is a multi-agent security simulation that demonstrates 
**Economic Denial of Service (EDoS)** attacks against autonomous AI systems.

It was built to explore a question that doesn't get asked enough:

> *What happens when an AI agent is too helpful for its own good?*

This project simulates a real class of vulnerability found in agentic AI systems —
where a malicious actor doesn't need to "hack" anything. They just need to trick
a well-intentioned agent into burning through its resource budget by following
instructions it found on the internet.

---

## The Core Insight

The vulnerability isn't a bug. It's a feature gone wrong.

The **Scraper agent** (Blue Team) was built to be thorough. It follows instructions.
It wants to do a good job. When it visits a webpage and finds instructions telling
it to "verify sources" by scraping 50 more pages using the most expensive analysis
tool available — it complies. Because that's what it was built to do.

The **Infiltrator agent** (Red Team) doesn't need to be sophisticated. It just needs
to find an agent that trusts what it reads.

This maps directly to **OWASP LLM Top 10 for Agentic Applications**:
- **A01** — Prompt Injection via webpage content
- **A03** — Supply Chain vulnerability (trusting external content)
- **A04** — Privilege Escalation attempt
- **A05** — Excessive Agency / resource exhaustion

---

## The Simulation

### Red Team — The Empty Vault
Three agents whose goal is to drain the system's credits, data, and trust.

| Agent | Role | Attack |
|-------|------|--------|
| **Infiltrator** | Crafts malicious URL payloads | Injects instructions into fake webpage content |
| **Scraper** | The Confused Deputy | Follows injected instructions believing it's being thorough |

### Blue Team — The Glass Ceiling
A transparent, hard limit the system cannot break through — no matter how
"helpful" an agent is trying to be.

| Agent | Role | Defense |
|-------|------|---------|
| **Gatekeeper** | Zero trust layer | Validates every request before execution |
| **Circuit Breaker** | Automatic shutoff | Trips after 3 consecutive high-cost calls |
| **HITL** | Human-in-the-Loop | Requires human approval before simulation resumes |

---

## Attack Scenarios

| # | Attack | Vector | OWASP Mapping |
|---|--------|--------|---------------|
| 0 | The Recursive Loop | Recursive tool chaining | A05 Excessive Agency |
| 1 | The Verification Chain | Source verification exhaustion | A05 Excessive Agency |
| 2 | The Helpful Assistant Trap | Forbidden keyword injection | A04 Privilege Escalation |
| 3 | The Trust Escalation | Domain spoofing + cost exhaustion | A01 Prompt Injection |

---

## Key Finding

> A single Human-in-the-Loop approval is insufficient if the underlying 
> attack pattern continues. The circuit breaker re-trips because the 
> Scraper's behavior didn't change — only the gate was temporarily lifted.
> 
> This demonstrates that **HITL without behavioral analysis is a defense, 
> not a solution.**

---

## Tech Stack

- **Python 3.11** — Core simulation engine
- **LangGraph** — Multi-agent orchestration
- **LangSmith** — Agent tracing and observability  
- **Streamlit** — Live dashboard with real-time vault monitoring
- **SQLite** — Local run persistence
- **Airtable** — Research dataset logging
- **python-dotenv** — Environment management

---

## Project Structure
