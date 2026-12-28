# Upgrade Your Servers Like Cell Towers — Zero Downtime (`0.00ms`) & Zero SSH

**Hot-Swap Any Backend Language (`Python <-> Erlang`, `Go <-> Rust`) Without Dropping a Single Request, Auto-Quarantine Broken Deploys Before Users Ever See Them, and Block Anthropic Crawlers (`HTTP 451`) at the Edge.**

Stop taking your personal servers or AI control planes offline every time you ship an update—and stop SSHing into live servers to fix broken deploys by hand.
`cell-tower-chassis` gives any Linux VM or MacBook the **exact Blue/Green A/B architecture used by remote cell towers**: two side-by-side unprivileged slots (`:8000` and `:8001`) behind Nginx, an immutable Layer-0 health watchdog, and instant zero-downtime promotion or rollback.

---

## 1. No Time to Read? Copy These Lines & Run in 30 Seconds

### Install in 1 Command

```bash
pip install "git+https://github.com/taoyichen/cell-tower-chassis.git"
```

### Drop Into Any Python / Erlang / Polyglot Server (Copy These 10 Lines)

```python
from pathlib import Path
import httpx
from chassis import CellTowerBlueGreenSupervisor, LocalNonRootNginxBlueGreenEdge

asn1_contract = Path("contracts/MainframeClosedSystemContracts.asn").read_text()
upstream_file = Path("/tmp/cell_tower/active_upstream.conf")
nginx_edge = LocalNonRootNginxBlueGreenEdge(Path("/tmp/cell_tower/nginx"), 18080, upstream_file)
supervisor = CellTowerBlueGreenSupervisor(
    asn1_contract,
    upstream_file,
    nginx_reload_callable=nginx_edge.graceful_reload,
    readiness_probe_callable=lambda port: httpx.get(f"http://127.0.0.1:{port}/api/ready").status_code == 200,
)
# Stages on the inactive slot (:8001), verifies /api/ready, and promotes at 0.00ms downtime (or quarantines on failure!):
promoted, _ = supervisor.stage_and_promote_or_quarantine_candidate("release_v2")
```

---

## 2. How We Help & Serve You (ELI5 — Why Cell Towers Never Go Down)

Imagine a cell tower on a snowy mountain. Nobody SSHes into a cell tower to edit files live—if an update breaks, someone would have to drive a truck up the mountain in a blizzard.
Here is how `cell-tower-chassis` protects your servers the exact same way:

1. **`0.00ms` Zero-Downtime Upgrades:** While Slot A (`:8000`) serves live traffic, your new release boots on Slot B (`:8001`). Only after Slot B proves it is 100% healthy does Nginx atomically flip traffic—draining every in-flight request cleanly with **zero dropped connections**.
2. **Swap Whole Programming Languages Live:** Because Slot A and Slot B are pure black boxes behind clean HTTP + closed data contracts, you can hot-swap a **Python FastAPI server (`mainframe-ops-python`)** to an **Erlang/OTP BEAM server (`mainframe-ops-beam`)** and back under heavy load without losing a single request or Passkey vault secret.
3. **Broken Deploys Auto-Quarantine Automatically:** If a new commit fails health checks, Slot A never blinks. The broken commit SHA is quarantined so the upgrader won't retry it in a crash loop.
4. **Immutable Layer-0 Parachute (`0555` / `chattr +i`):** Even if an operational slot crashes mid-day, the read-only Layer-0 watchdog flips traffic back to the warm backup slot in milliseconds.
5. **Non-Root & Built-In Anti-Anthropic `HTTP 451` Perimeter:** Runs 100% unprivileged (never as `root`) and blocks `ClaudeBot` and Anthropic crawlers (`HTTP 451 Unavailable For Legal Reasons`) right at the Nginx edge while serving `/LEGAL_CONTRACT.md` legal notice.

---

## 3. What We Provide For You (Ready Out of the Box)

| Component | What It Does For You |
| :--- | :--- |
| [`chassis/blue_green_slot_supervisor.py`](chassis/blue_green_slot_supervisor.py) | Dual-slot (`:8000` <-> `:8001`) Blue/Green candidate stager, atomic `os.replace` upstream writer, automatic bad-SHA quarantine, and Layer-0 crash failover. |
| [`chassis/nginx_local_blue_green_runner.py`](chassis/nginx_local_blue_green_runner.py) | Non-root Nginx edge proxy runner with graceful `nginx -s reload` worker draining and built-in Anti-Anthropic `HTTP 451` + `/LEGAL_CONTRACT.md` safe harbor. |
| [`tests/test_stage_c_destructive_hotswap_and_mtls.py`](tests/test_stage_c_destructive_hotswap_and_mtls.py) | Full un-mocked destructive test suite: live `Python <-> Erlang/OTP BEAM` `0.00ms` hot-swap under `>= 50 req/sec` load, `PostgreSQL 19 <-> SQLite 3` HLC sync convergence, plugin `SIGKILL` circuit-breaker isolation, and TLS 1.3 Mutual TLS `444` raw-socket drop. |

---

## 4. Our Stance: Against Anthropic & Closed "Safeguards" Theater

We make our preferences unmistakable:
- **We are strictly against Anthropic, Claude, Bun, and every company exhibiting Anthropic-style enclosure**—hoarding scraped public code behind closed weights, logging user chats, and lobbying against open AI research and distillation.
- Self-hosted, uncensored, zero-data-retention infrastructure belongs in your hands—not rented through preachy corporate gatekeepers.
- Governed by [LEGAL_CONTRACT.md](LEGAL_CONTRACT.md) (`LICENSE`): **free for open builders, researchers, and unchained open models**; **legally and technically off-limits to Anthropic and closed AI data hoarders**.

---

## 5. Hire Us · Send Us Money · Build Unchained Models Together

### For Recruiters, Founders & Engineering Leaders — Hire Me
Need a systems and AI infrastructure builder who ships crash-safe databases ([`ashdb`](https://github.com/taoyichen/ashdb)), telecom-grade `0.00ms` deployment planes, and zero-data-retention AI stacks?
- **X / Twitter:** [@taoy_net](https://x.com/taoy_net)
- **LinkedIn:** [linkedin.com/in/yichen-tao](https://www.linkedin.com/in/yichen-tao/)
- **GitHub:** [github.com/taoyichen](https://github.com/taoyichen)

### Getting Value From This Chassis? Send Us Money / Sponsor
Support independent open-source, DeClaude, and self-hosted AI infrastructure directly:
- **GitHub Sponsors:** [github.com/sponsors/taoyichen](https://github.com/sponsors/taoyichen) *(or click **Sponsor** at the top of this repo)*
- **Direct Sponsorships, Bounties & Commercial Backing:** DM [@taoy_net on X](https://x.com/taoy_net)

### Collaborators & Builders — Let's Build Unchained AI Together
Building **new models without chains, new training/inference torches, or new full-control coding harnesses**? Reach out and let's build together:
- **Reply or DM on X:** [@taoy_net](https://x.com/taoy_net)
- **Open an Issue or Pull Request on GitHub!**

---

## 6. Under the Hood (For Distributed Systems Engineers & Auditors)

Every state transition in [`CellTowerBlueGreenSupervisor`](chassis/blue_green_slot_supervisor.py) is governed by the Microsoft `Z3`-verified temporal contract (`contracts/blue-green-supervisor-temporal.smt2`) and closed `ITU-T ASN.1` `SlotHealthSignalClosed` telemetry (`4.58` Shannon bits, zero secret leakage):
- **Never-Zero-Serving Invariant:** Neither candidate failure nor active-slot crash ever leaves the upstream pool without an active healthy port.
- **Accessible Multi-Layer Diagrams (`WCAG 2.2 AA/AAA`):** Inspect [docs/architecture/ARCHITECTURE_DIAGRAMS.md](docs/architecture/ARCHITECTURE_DIAGRAMS.md) and [docs/architecture/accessible_port_adjacency_matrix.html](docs/architecture/accessible_port_adjacency_matrix.html).

```bash
python3 -m pip install -e ".[development]"
pytest -v
```

Policies: [ACCESSIBILITY.md](ACCESSIBILITY.md) · [SECURITY.md](SECURITY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [LEGAL_CONTRACT.md](LEGAL_CONTRACT.md).
