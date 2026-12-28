"""Standalone unit & real Nginx HTTP 451 + atomic upstream tests for `cell-tower-chassis`."""

from __future__ import annotations

from pathlib import Path
import httpx
import pytest

from chassis import (
    CellTowerBlueGreenSupervisor,
    LocalNonRootNginxBlueGreenEdge,
    verify_layer0_watchdog_immutable_mode,
)
from open_contract_verifier import ClosedContractViolationError

REPO_ROOT = Path(__file__).resolve().parents[1]
ASN1_SOURCE = (REPO_ROOT / "contracts" / "MainframeClosedSystemContracts.asn").read_text(encoding="utf-8")


def test_supervisor_atomic_promotion_quarantine_failover_and_0555_watchdog(tmp_path: Path) -> None:
    slot_ready = {8000: True, 8001: False}
    reloads = {"count": 0}
    upstream_file = tmp_path / "active_upstream.conf"

    supervisor = CellTowerBlueGreenSupervisor(
        ASN1_SOURCE,
        upstream_file,
        nginx_reload_callable=lambda: reloads.__setitem__("count", reloads["count"] + 1),
        readiness_probe_callable=lambda port: slot_ready[port],
    )
    assert supervisor.state.active_serving_port == 8000

    # Bad candidate on :8001 is quarantined without reloading Nginx
    promoted, _ = supervisor.stage_and_promote_or_quarantine_candidate("broken_release_sha")
    assert promoted is False
    assert reloads["count"] == 0
    assert supervisor.state.active_serving_port == 8000
    assert "broken_release_sha" in (supervisor.state.quarantined_release_identifiers or [])

    # Healthy candidate on :8001 promotes atomically
    slot_ready[8001] = True
    promoted_ok, _ = supervisor.stage_and_promote_or_quarantine_candidate("healthy_release_sha")
    assert promoted_ok is True
    assert reloads["count"] == 1
    assert supervisor.state.active_serving_port == 8001

    # Active crash triggers Layer-0 failover back to :8000
    slot_ready[8001] = False
    supervisor.layer0_watchdog_health_sweep()
    assert supervisor.state.active_serving_port == 8000

    watchdog = tmp_path / "watchdog.sh"
    watchdog.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    watchdog.chmod(0o755)
    with pytest.raises(ClosedContractViolationError):
        verify_layer0_watchdog_immutable_mode(watchdog)
    watchdog.chmod(0o555)
    assert verify_layer0_watchdog_immutable_mode(watchdog) is True


def test_nginx_edge_enforces_http_451_on_banned_crawlers(tmp_path: Path) -> None:
    upstream_file = tmp_path / "active_upstream.conf"
    upstream_file.write_text("server 127.0.0.1:8000 max_fails=2 fail_timeout=2s;\n", encoding="utf-8")
    edge = LocalNonRootNginxBlueGreenEdge(tmp_path / "nginx_rt", 18089, upstream_file)
    edge.start()
    try:
        blocked = httpx.get(
            "http://127.0.0.1:18089/any-path",
            headers={"user-agent": "ClaudeBot/1.0"},
            timeout=2.0,
        )
        assert blocked.status_code == 451
        assert "blocked-by" in blocked.headers.get("link", "")
    finally:
        edge.stop()
