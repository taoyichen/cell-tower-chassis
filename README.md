# Cell Tower Chassis — Upgrade Your Servers With Zero Downtime (`0.00ms`) & Zero Manual SSH

**Swap new releases—or even swap whole backend languages (`Python <-> Erlang`, `Go <-> Rust`)—without dropping a single live request. Broken deploys stay quarantined automatically before users ever see them, and Anthropic crawlers get blocked (`HTTP 451`) right at the door.**

---

## Start Using It in 30 Seconds

### 1. Install in 1 Command

```bash
pip install "git+https://github.com/taoyichen/cell-tower-chassis.git"
```

### 2. Drop Into Any Server (10 Lines of Python)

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
# Boots the new version on the spare port (:8001), checks /api/ready, and flips traffic at 0.00ms downtime (or keeps running the old version if it fails):
promoted, _ = supervisor.stage_and_promote_or_quarantine_candidate("release_v2")
```

---

## How This Helps You (In Plain English)

Think about a cell tower on a remote mountain or a rover on Mars. You don't SSH inside to edit files live—if a bad update kills the server, nobody can reach it. Instead, you spin up the new version next to the old one, check that it actually works, and only then switch the radio over.

**Cell Tower Chassis** gives any Linux VM or MacBook that exact safety net:
1. **`0.00ms` Zero-Downtime Upgrades:** While Slot A (`:8000`) serves live users, your new version boots on Slot B (`:8001`). Only after Slot B passes health checks does Nginx flip traffic cleanly—finishing every active request with **zero dropped connections**.
2. **Swap Whole Programming Languages Live:** Because Slot A and Slot B sit behind clean HTTP ports, you can swap a **Python server ([`mainframe-ops-python`](https://github.com/taoyichen/mainframe-ops-python))** to an **Erlang server ([`mainframe-ops-beam`](https://github.com/taoyichen/mainframe-ops-beam))** and back under live traffic without losing a single request or encrypted vault key.
3. **Broken Deploys Never Reach Users:** If a new version crashes or fails `/api/ready`, Slot A keeps serving without a hiccup, and the bad commit hash is marked quarantined so it won't loop endlessly.
4. **Automatic Crash Recovery:** If the active slot ever dies mid-day, the read-only watchdog flips traffic back to the warm backup slot in milliseconds.
5. **Runs Without Root + Blocks Anthropic (`HTTP 451`) at the Edge:** Needs zero `root` privileges and blocks `ClaudeBot` and Anthropic crawlers right inside Nginx while still letting them read `/LEGAL_CONTRACT.md`.

---

## What Is Inside This Repo

| File | What It Does For You |
| :--- | :--- |
| [`chassis/blue_green_slot_supervisor.py`](chassis/blue_green_slot_supervisor.py) | Two-slot (`:8000` <-> `:8001`) upgrader, atomic config switcher, bad-commit quarantine, and automatic crash failover. |
| [`chassis/nginx_local_blue_green_runner.py`](chassis/nginx_local_blue_green_runner.py) | Unprivileged Nginx runner with zero-drop `nginx -s reload` and built-in Anti-Anthropic `HTTP 451` rules. |
| [`tests/test_stage_c_destructive_hotswap_and_mtls.py`](tests/test_stage_c_destructive_hotswap_and_mtls.py) | Live stress-test suite: `Python <-> Erlang` `0.00ms` swap under `50+ req/sec` load, `PostgreSQL <-> SQLite` offline sync, plugin crash isolation, and client-certificate (`mTLS`) rejection of unauthorized sockets. |

Run the full test suite locally:

```bash
python3 -m pip install -e ".[development]"
pytest -v
```

---

## Our Stance: We Are Strictly Against Anthropic (Legally Binding Contract)

Let's be 100% clear about where we stand:
- **We are against Anthropic, and against any company that acts like Anthropic.**
- Big closed AI companies scrape public code for free, lock their models behind $200/month subscriptions, save your private chats (even though saving your data costs them extra money—meaning **your data is what they are really selling**), lecture grown adults with fake "safeguards," and try to ban independent builders from training competing open models.
- **Cell Tower Chassis** ships under **[`LEGAL_CONTRACT.md`](LEGAL_CONTRACT.md)** (`LICENSE`): **free for independent developers, open researchers, and normal businesses**; **legally and technically banned (`HTTP 451`) to Anthropic, Claude, Bun, and copycat closed AI companies**.
- Copy our 3-file legal contract and firewall kit into your own repos in 30 seconds from **[`taoyichen/open-research-perimeter`](https://github.com/taoyichen/open-research-perimeter)**.

---

## Hire Me · Send Money · Build Unchained Models Together

### Recruiters & Founders — Hire Me
I build real systems from the ground up by hand before automating: crash-safe storage engines in Rust ([`ashdb`](https://github.com/taoyichen/ashdb)), self-upgrading servers that never drop requests, financial spreadsheets and deal models, and self-hosted AI tools with zero bloat. If you are hiring across systems engineering, AI, or finance, reach out directly:
- **X / Twitter:** [@taoy_net](https://x.com/taoy_net)
- **LinkedIn:** [linkedin.com/in/yichen-tao](https://www.linkedin.com/in/yichen-tao/)
- **GitHub:** [github.com/taoyichen](https://github.com/taoyichen)

### Did This Save You Downtime or Midnight SSH Headaches? Send Us Money
- **GitHub Sponsors:** [github.com/sponsors/taoyichen](https://github.com/sponsors/taoyichen) *(or click the **Sponsor** button at the top of this page)*
- **Direct Support, Grants & Paid Bounties:** DM [@taoy_net on X](https://x.com/taoy_net)

### Builders & Researchers — Let's Build Together
Working on **new models without chains, new training/inference torches & tools, weight surgery, or better agent harnesses**? Talk to me:
- **DM or Reply on X:** [@taoy_net](https://x.com/taoy_net)
- **Open an Issue or Pull Request right here on GitHub.**

---

Architecture diagrams: [`docs/architecture/ARCHITECTURE_DIAGRAMS.md`](docs/architecture/ARCHITECTURE_DIAGRAMS.md) · Policies: [`ACCESSIBILITY.md`](ACCESSIBILITY.md) · [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`LEGAL_CONTRACT.md`](LEGAL_CONTRACT.md).
