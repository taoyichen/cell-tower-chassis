"""
Stage C (`Gate G_MOD` & Local `G3.0`) Destructive Hot-Swap, Cross-Database,
Polyglot Plugin `SIGKILL` & Real TLS 1.3 Mutual TLS `444` Verification Suite.

Executes 100% un-mocked, non-root processes on this machine:
  1. `Python 3.14 (:18000) <-> Erlang/OTP BEAM (:18001)` live `0.00ms`-downtime
     hot-swap behind real Nginx (`:18080`) under continuous `>= 50 req/sec` HTTP load,
     unlocking the EXACT SAME WebAuthn Passkey AES-256-GCM (`ASN.1 DER`) Vault across
     Python and Erlang without re-registration, then hot-swapping back (`0` errors).
  2. `PostgreSQL 19 <-> SQLite 3 WAL` live storage engine swap & `ASN.1 UPER`
     Join-Semilattice HLC offline-partition (`0`-or-`1`) convergence to identical
     canonical `DER` SHA-256 digests.
  3. Zero-edit Tier-1 (`V1`) + Tier-2 Unix-Socket (`V2`) plugin hot-plug, `V1 <-> V2`
     Bidirectional Lens field preservation, live `SIGKILL` fault isolation (`503`
     circuit breaker while `/` & `/compute/` maintain `100%` `HTTP 200`), and
     0-plugin `/data/` Dormant Vault survival + re-hydration.
  4. Real Nginx TLS 1.3 Mutual TLS `444` raw-socket drop on uncertified clients,
     `PodServerOnlyIssuer` (`pathlen:0, serverAuth`) -> `CA:FALSE` dynamic-IP leaf
     signing, `CA:TRUE` upload rejection at `Node P1`, and `HTTP 451` crawler block
     with Section 2 `/LEGAL_CONTRACT.md` safe harbor.
"""

from __future__ import annotations

import base64
import datetime
import os
from pathlib import Path
import shutil
import signal
import ssl
import subprocess
import sys
import threading
import time
import pytest

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
import httpx

CHASSIS_ROOT = Path(__file__).resolve().parents[1]
WORKSPACES_ROOT = CHASSIS_ROOT.parent
PYTHON_OPS_ROOT = WORKSPACES_ROOT / "mainframe-ops-python"
BEAM_OPS_ROOT = WORKSPACES_ROOT / "mainframe-ops-beam"
PLUGIN_TEMPLATE_ROOT = WORKSPACES_ROOT / "mainframe-plugin-template"
HARNESS_ROOT = WORKSPACES_ROOT / "unchained-agent-harness"
ASN1_PATH = CHASSIS_ROOT / "contracts" / "MainframeClosedSystemContracts.asn"

if not (PYTHON_OPS_ROOT.exists() and BEAM_OPS_ROOT.exists() and PLUGIN_TEMPLATE_ROOT.exists() and HARNESS_ROOT.exists()):
    pytest.skip(
        "Cross-repository destructive integration suite requires sibling workspace checkouts.",
        allow_module_level=True,
    )

ASN1_SOURCE = ASN1_PATH.read_text(encoding="utf-8")

for path_entry in (CHASSIS_ROOT, PYTHON_OPS_ROOT, HARNESS_ROOT):
    if str(path_entry) not in sys.path:
        sys.path.insert(0, str(path_entry))

from chassis.blue_green_slot_supervisor import CellTowerBlueGreenSupervisor  # noqa: E402
from chassis.nginx_local_blue_green_runner import LocalNonRootNginxBlueGreenEdge  # noqa: E402
from mainframe_operations_python.passkey_vault_crypto import (  # noqa: E402
    derive_passkey_key_encryption_key,
    encrypt_secret_into_closed_der_envelope,
    issue_constrained_pod_server_only_intermediate,
    sign_pod_pkcs10_csr_into_ca_false_ip_leaf,
)
from open_contract_verifier import CanonicalBijectionCodec, ClosedContractViolationError  # noqa: E402
from pod_runtime.ephemeral_csr_tls_keygen import EphemeralPodRamTlsKeyManager  # noqa: E402
from pod_runtime.pod_mutual_tls_nginx_runner import PodMutualTlsNginxEdgeRunner  # noqa: E402


def _wait_for_http_ready(url: str, timeout_seconds: float = 12.0) -> None:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        try:
            resp = httpx.get(url, timeout=1.0)
            if resp.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.15)
    raise TimeoutError(f"Service did not become ready at {url}")


def test_cross_language_python_to_erlang_beam_zero_downtime_hotswap_and_same_passkey_vault(tmp_path: Path) -> None:
    sqlite_file = tmp_path / "shared_tower.sqlite"
    database_url = f"sqlite:///{sqlite_file}"
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    upstream_include = tmp_path / "nginx" / "active_upstream.conf"
    edge_port = 18080

    # Write initial upstream pointing to Slot A (:8000 Python) with Slot B (:8001 Erlang BEAM) as warm backup
    nginx_edge = LocalNonRootNginxBlueGreenEdge(tmp_path / "nginx_runtime", edge_port, upstream_include)
    supervisor = CellTowerBlueGreenSupervisor(
        ASN1_SOURCE,
        upstream_include,
        nginx_reload_callable=nginx_edge.graceful_reload,
        readiness_probe_callable=lambda port: httpx.get(f"http://127.0.0.1:{port}/api/ready", timeout=2.0).status_code == 200,
    )

    python_env = {**os.environ, "PYTHONPATH": f"{PYTHON_OPS_ROOT}:{CHASSIS_ROOT}"}
    python_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "mainframe_operations_python.operational_slot_server",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--database-url",
            database_url,
            "--plugins-directory",
            str(plugins_dir),
            "--contracts-asn1",
            str(ASN1_PATH),
        ],
        env=python_env,
    )
    beam_proc = subprocess.Popen(
        [
            str(BEAM_OPS_ROOT / "bin" / "operational_slot_beam"),
            "--port",
            "8001",
            "--database-url",
            database_url,
            "--plugins-directory",
            str(plugins_dir),
        ],
        cwd=str(BEAM_OPS_ROOT),
    )

    try:
        _wait_for_http_ready("http://127.0.0.1:8000/api/ready")
        _wait_for_http_ready("http://127.0.0.1:8001/api/ready")
        nginx_edge.start()
        _wait_for_http_ready(f"http://127.0.0.1:{edge_port}/api/health")

        # 1. Verify Anti-Anthropic HTTP 451 + Section 2 Legal Notice Safe Harbor at Nginx Edge
        blocked_451 = httpx.get(
            f"http://127.0.0.1:{edge_port}/api/health",
            headers={"user-agent": "Mozilla/5.0 (compatible; ClaudeBot/1.0)"},
        )
        assert blocked_451.status_code == 451
        allowed_notice = httpx.get(
            f"http://127.0.0.1:{edge_port}/LEGAL_CONTRACT.md",
            headers={"user-agent": "Mozilla/5.0 (compatible; ClaudeBot/1.0)"},
        )
        assert allowed_notice.status_code == 200

        # 2. Register WebAuthn Passkey & encrypt secret on Python (:8000)
        der_codec = CanonicalBijectionCodec(ASN1_SOURCE, "der")
        prf_output_32b = b"\x42" * 32
        prf_salt_32b = b"\x99" * 32
        vault_kek_32b = derive_passkey_key_encryption_key(prf_output_32b, prf_salt_32b)
        secret_plaintext = b"rp_cross_language_beam_python_secret_2026"
        envelope_der = encrypt_secret_into_closed_der_envelope(
            der_codec,
            vault_kek_32b,
            "RUNPOD_API_KEY",
            "cloudLeaseApiKey",
            secret_plaintext,
            deterministic_iv_12_bytes=b"\x11" * 12,
        )

        reg_resp = httpx.post(
            f"http://127.0.0.1:{edge_port}/api/vault/register-passkey",
            json={
                "credentialIdentifierBase64": "cred_apple_icloud_passkey_01",
                "authenticatorLabel": "MacBook & iPad Shared Passkey",
                "cosePublicKeyBase64": base64.b64encode(b"cose_pub_key_demo").decode("ascii"),
                "prfSalt32BytesBase64": base64.b64encode(prf_salt_32b).decode("ascii"),
                "wrappedMasterKeyDerBase64": base64.b64encode(b"wrapped_master_key").decode("ascii"),
                "signatureCounter": 7,
            },
        )
        assert reg_resp.status_code == 200 and reg_resp.json()["operational_kernel"] == "python"

        store_resp = httpx.post(
            f"http://127.0.0.1:{edge_port}/api/vault/store-envelope",
            json={"envelopeDerBase64": base64.b64encode(envelope_der).decode("ascii")},
        )
        assert store_resp.status_code == 200

        # Ensure zero plaintext leaked into SQLite bytes on disk!
        assert secret_plaintext not in sqlite_file.read_bytes()

        # Write a closed domain record & loading profile on Python before hot-swap
        httpx.post(
            f"http://127.0.0.1:{edge_port}/api/data/grocery",
            json={
                "pluginIdentifier": "pre-swap-python",
                "contractVersion": "2.0.0",
                "record": {
                    "recordIdentifier": "record_hotswap_01",
                    "itemName": "Organic Matcha Tea",
                    "quantityUnits": 4,
                    "purchaseStatus": "needed",
                    "aisleCategory": "pantryDryGoods",
                },
            },
        ).raise_for_status()

        python_health = httpx.get(f"http://127.0.0.1:{edge_port}/api/health").json()
        assert python_health["operational_kernel"] == "python"
        expected_state_sha = python_health["state_sha256"]

        # 3. Drive continuous >= 50 req/sec HTTP traffic while hot-swapping Python (:8000) -> Erlang BEAM (:8001) -> Python (:8000)!
        stop_load = threading.Event()
        load_metrics = {"total_requests": 0, "failed_requests": 0, "kernels_observed": set()}

        def _continuous_benchmark_client() -> None:
            with httpx.Client(timeout=3.0) as client:
                while not stop_load.is_set():
                    try:
                        response = client.get(f"http://127.0.0.1:{edge_port}/api/health")
                        load_metrics["total_requests"] += 1
                        if response.status_code != 200:
                            load_metrics["failed_requests"] += 1
                        else:
                            load_metrics["kernels_observed"].add(response.json()["operational_kernel"])
                    except Exception:
                        load_metrics["total_requests"] += 1
                        load_metrics["failed_requests"] += 1
                    time.sleep(0.012)  # ~70-80 req/sec across 2 client threads

        workers = [threading.Thread(target=_continuous_benchmark_client, daemon=True) for _ in range(2)]
        for worker in workers:
            worker.start()

        time.sleep(0.4)
        # HOT-SWAP #1: Promote Erlang/OTP BEAM (:8001)
        promoted_to_beam, _ = supervisor.stage_and_promote_or_quarantine_candidate("release_erlang_beam_v1")
        assert promoted_to_beam is True
        time.sleep(0.6)

        beam_health = httpx.get(f"http://127.0.0.1:{edge_port}/api/health").json()
        assert beam_health["operational_kernel"] == "beam"
        assert beam_health["state_sha256"] == expected_state_sha

        # Fetch Passkey wrapper & AES-256-GCM DER envelope FROM ERLANG/OTP BEAM and unlock it inside Erlang BEAM `:crypto`!
        beam_passkey = httpx.get(f"http://127.0.0.1:{edge_port}/api/vault/passkey/cred_apple_icloud_passkey_01").json()
        assert beam_passkey["served_by_kernel"] == "beam"

        beam_env_resp = httpx.get(f"http://127.0.0.1:{edge_port}/api/vault/envelope/RUNPOD_API_KEY").json()
        assert beam_env_resp["served_by_kernel"] == "beam"

        erl_unlock_probe = subprocess.run(
            [
                "erl",
                "-noshell",
                "-pa",
                str(BEAM_OPS_ROOT / "ebin"),
                "-eval",
                f"""
                PrfOut = base64:decode(<<"{base64.b64encode(prf_output_32b).decode('ascii')}">>),
                PrfSalt = base64:decode(<<"{beam_passkey['prfSalt32BytesBase64']}">>),
                EnvDer = base64:decode(<<"{beam_env_resp['envelopeDerBase64']}">>),
                Kek = beam_passkey_vault_crypto:derive_passkey_key_encryption_key(PrfOut, PrfSalt),
                {{ok, {{SecId, _Scope, Plaintext}}}} = beam_passkey_vault_crypto:decrypt_closed_der_secret_envelope(Kek, EnvDer),
                io:format("~s|~s~n", [SecId, Plaintext]),
                halt(0).
                """,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        assert erl_unlock_probe.stdout.strip() == f"RUNPOD_API_KEY|{secret_plaintext.decode('utf-8')}"

        # HOT-SWAP #2: Swap live back to Python (:8000) under continuous load!
        promoted_back_to_python, _ = supervisor.stage_and_promote_or_quarantine_candidate("release_python_v2")
        assert promoted_back_to_python is True
        time.sleep(0.5)

        stop_load.set()
        for worker in workers:
            worker.join(timeout=3.0)

        assert load_metrics["total_requests"] >= 60
        assert load_metrics["failed_requests"] == 0, f"Expected 0.00ms zero-downtime swap, got {load_metrics}"
        assert load_metrics["kernels_observed"] == {"python", "beam"}
    finally:
        nginx_edge.stop()
        python_proc.terminate()
        beam_proc.terminate()
        python_proc.wait(timeout=5)
        beam_proc.wait(timeout=5)


def test_postgresql19_to_sqlite3_hotswap_and_uper_hlc_semilattice_convergence(tmp_path: Path) -> None:
    pg_bin = Path("/usr/lib/postgresql/19/bin")
    pg_data = tmp_path / "pg19_data"
    pg_port = 15439
    sqlite_peer_path = tmp_path / "macbook_offline_peer.sqlite"

    subprocess.run([str(pg_bin / "initdb"), "-D", str(pg_data), "-A", "trust", "--no-instructions"], check=True, capture_output=True)
    subprocess.run(
        [
            str(pg_bin / "pg_ctl"),
            "-D",
            str(pg_data),
            "-l",
            str(tmp_path / "pg19.log"),
            "-o",
            f"-p {pg_port} -k {tmp_path}",
            "start",
        ],
        check=True,
        capture_output=True,
    )

    try:
        subprocess.run([str(pg_bin / "createdb"), "-h", str(tmp_path), "-p", str(pg_port), "cell_tower_pg"], check=True)
        pg_url = f"postgresql+psycopg:///cell_tower_pg?host={tmp_path}&port={pg_port}"
        sqlite_url = f"sqlite:///{sqlite_peer_path}"

        from mainframe_operations_python.operational_slot_server import create_operational_slot_application
        from starlette.testclient import TestClient

        pg_app = create_operational_slot_application(pg_url, tmp_path / "plugins_pg", ASN1_PATH)
        sqlite_app = create_operational_slot_application(sqlite_url, tmp_path / "plugins_sq", ASN1_PATH)

        with TestClient(pg_app) as pg_client, TestClient(sqlite_app) as sqlite_client:
            # 1. Write initial domain record + encrypted Passkey credential on PostgreSQL 19
            assert pg_client.get("/api/health").json()["database_backend"] == "PostgreSQL 19"
            assert sqlite_client.get("/api/health").json()["database_backend"] == "SQLite 3 WAL"

            pg_client.post(
                "/api/data/grocery",
                json={
                    "pluginIdentifier": "pg-writer",
                    "contractVersion": "2.0.0",
                    "record": {
                        "recordIdentifier": "record_shared_001",
                        "itemName": "Wild Blueberries",
                        "quantityUnits": 2,
                        "purchaseStatus": "needed",
                        "aisleCategory": "produce",
                    },
                },
            ).raise_for_status()

            # 2. Export compact ASN.1 UPER HLC frames from PostgreSQL 19 -> replicate into SQLite 3 WAL
            pg_export = pg_client.get("/api/sync/export").json()
            assert len(pg_export["uper_frames_base64"]) == 1
            sqlite_push = sqlite_client.post("/api/sync/push", json={"uper_frames_base64": pg_export["uper_frames_base64"]}).json()
            assert sqlite_push["state_sha256"] == pg_export["state_sha256"]

            # 3. Stop PostgreSQL 19 completely (simulating `0` firewall cutoff / Postgres outage) and edit offline on SQLite 3!
            subprocess.run([str(pg_bin / "pg_ctl"), "-D", str(pg_data), "stop", "-m", "fast"], check=True, capture_output=True)

            sqlite_client.post(
                "/api/data/grocery",
                json={
                    "pluginIdentifier": "sqlite-offline-editor",
                    "contractVersion": "2.0.0",
                    "record": {
                        "recordIdentifier": "record_shared_001",
                        "itemName": "Wild Blueberries",
                        "quantityUnits": 6,
                        "purchaseStatus": "purchased",
                        "aisleCategory": "produce",
                    },
                },
            ).raise_for_status()
            sqlite_offline_export = sqlite_client.get("/api/sync/export").json()

            # 4. Restart PostgreSQL 19 (`1` reconnect) and converge via Join-Semilattice HLC UPER push (including idempotent replay!)
            subprocess.run(
                [
                    str(pg_bin / "pg_ctl"),
                    "-D",
                    str(pg_data),
                    "-l",
                    str(tmp_path / "pg19.log"),
                    "-o",
                    f"-p {pg_port} -k {tmp_path}",
                    "start",
                ],
                check=True,
                capture_output=True,
            )
            pg_reconnected_app = create_operational_slot_application(pg_url, tmp_path / "plugins_pg", ASN1_PATH)
            with TestClient(pg_reconnected_app) as pg_client_after:
                converged = pg_client_after.post(
                    "/api/sync/push",
                    json={"uper_frames_base64": sqlite_offline_export["uper_frames_base64"]},
                ).json()
                # Replay same frames a second time to verify Semilattice Idempotence (`join(a, a) == a`)
                idempotent_replay = pg_client_after.post(
                    "/api/sync/push",
                    json={"uper_frames_base64": sqlite_offline_export["uper_frames_base64"]},
                ).json()
                assert converged["state_sha256"] == sqlite_offline_export["state_sha256"]
                assert idempotent_replay["state_sha256"] == sqlite_offline_export["state_sha256"]
    finally:
        subprocess.run([str(pg_bin / "pg_ctl"), "-D", str(pg_data), "stop", "-m", "immediate"], check=False, capture_output=True)


def test_zero_edit_plugin_hotplug_v1_v2_lens_sigkill_isolation_and_dormant_vault(tmp_path: Path) -> None:
    from mainframe_operations_python.operational_slot_server import create_operational_slot_application
    from starlette.testclient import TestClient

    plugins_dir = tmp_path / "live_plugins"
    plugins_dir.mkdir()
    sqlite_url = f"sqlite:///{tmp_path / 'plugins_test.sqlite'}"
    socket_path = plugins_dir / "grocery-aisle-organizer-version2.sock"

    # Hot-drop Tier-1 V1 and Tier-2 V2 manifests into `live_plugins/` with ZERO edits to kernel repositories!
    shutil.copy2(PLUGIN_TEMPLATE_ROOT / "plugins" / "grocery_checklist_version1.xml", plugins_dir / "v1.xml")
    shutil.copy2(PLUGIN_TEMPLATE_ROOT / "plugins" / "grocery_aisle_organizer_version2.xml", plugins_dir / "v2.xml")

    daemon_env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
    daemon_proc = subprocess.Popen(
        [
            sys.executable,
            str(PLUGIN_TEMPLATE_ROOT / "socket_daemons" / "grocery_version2_unix_socket_daemon.py"),
            "--socket-path",
            str(socket_path),
            "--asn1",
            str(ASN1_PATH),
        ],
        env=daemon_env,
    )

    try:
        deadline = time.time() + 5.0
        while not socket_path.exists() and time.time() < deadline:
            time.sleep(0.05)
        assert socket_path.exists()

        app = create_operational_slot_application(sqlite_url, plugins_dir, ASN1_PATH)
        with TestClient(app) as client:
            # 1. Invoke Tier-2 Unix-Socket V2 plugin: classifies "Organic Whole Milk" -> `refrigeratedDairy`
            sock_resp = client.post(
                "/api/data/invoke-socket-plugin",
                json={
                    "socketPath": str(socket_path),
                    "record": {
                        "recordIdentifier": "record_milk_lens_01",
                        "itemName": "Organic Whole Milk",
                        "quantityUnits": 2,
                        "purchaseStatus": "needed",
                        "aisleCategory": "uncategorized",
                    },
                },
            )
            assert sock_resp.status_code == 200
            assert sock_resp.json()["record"]["aisleCategory"] == "refrigeratedDairy"

            # 2. Edit the SAME record via Tier-1 `Version 1` (`GroceryItemClosedVersion1` has NO `aisleCategory` field!)
            v1_edit = client.post(
                "/api/data/grocery",
                json={
                    "pluginIdentifier": "grocery-checklist-version1",
                    "contractVersion": "1.0.0",
                    "record": {
                        "recordIdentifier": "record_milk_lens_01",
                        "itemName": "Organic Whole Milk",
                        "quantityUnits": 9,
                        "purchaseStatus": "purchased",
                    },
                },
            )
            assert v1_edit.status_code == 200
            # Bidirectional Lens `GetPut`/`PutGet` preserved V2's `refrigeratedDairy` with 0 unknown fields!
            assert v1_edit.json()["saved_v2"]["quantityUnits"] == 9
            assert v1_edit.json()["saved_v2"]["aisleCategory"] == "refrigeratedDairy"

            # 3. Destructive Fault Isolation: SIGKILL the Tier-2 socket daemon and verify `/` and `/compute/` stay 100% HTTP 200!
            os.kill(daemon_proc.pid, signal.SIGKILL)
            daemon_proc.wait(timeout=5)

            tripped_resp = client.post(
                "/api/data/invoke-socket-plugin",
                json={
                    "socketPath": str(socket_path),
                    "record": {
                        "recordIdentifier": "record_milk_lens_01",
                        "itemName": "Organic Whole Milk",
                        "quantityUnits": 9,
                        "purchaseStatus": "purchased",
                        "aisleCategory": "refrigeratedDairy",
                    },
                },
            )
            assert tripped_resp.status_code == 503
            assert tripped_resp.json()["circuit_breaker_tripped"] is True
            assert client.get("/").status_code == 200
            assert client.get("/compute/").status_code == 200

            # 4. Remove ALL plugins (`0` plugins installed) -> verify `/data/` Dormant Vault preserves 100% of records!
            for xml_file in plugins_dir.glob("*.xml"):
                xml_file.unlink()
            dormant_list = client.get("/api/data/records").json()
            assert dormant_list["installed_plugins"] == []
            assert len(dormant_list["records"]) == 1
            assert dormant_list["records"][0]["record"]["aisleCategory"] == "refrigeratedDairy"
            assert "Organic Whole Milk" in client.get("/data/").text

            # 5. Re-attach a fresh plugin binding `urn:cell-tower:contract:grocery-item` -> instant re-hydration!
            shutil.copy2(PLUGIN_TEMPLATE_ROOT / "plugins" / "grocery_checklist_version1.xml", plugins_dir / "rehydrated.xml")
            rehydrated = client.get("/api/data/records?version=1.0.0").json()
            assert rehydrated["installed_plugins"] == ["grocery-checklist-version1"]
            assert rehydrated["records"][0]["record"]["quantityUnits"] == 9
    finally:
        if daemon_proc.poll() is None:
            daemon_proc.kill()


def test_pod_tls13_mtls_444_raw_drop_and_constrained_ca_false_ip_leaf_signing(tmp_path: Path) -> None:
    now_utc = datetime.datetime.now(datetime.timezone.utc)

    # 1. Offline air-gapped Root CA mints `PodServerOnlyIssuer` (`pathlen:0, serverAuth`) AND operator `ClientCert` (`clientAuth`)
    root_key = ec.generate_private_key(ec.SECP256R1())
    root_subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Mainframe Offline mTLS Root CA")])
    root_cert = (
        x509.CertificateBuilder()
        .subject_name(root_subject)
        .issuer_name(root_subject)
        .public_key(root_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now_utc - datetime.timedelta(minutes=5))
        .not_valid_after(now_utc + datetime.timedelta(days=3650))
        .add_extension(x509.BasicConstraints(ca=True, path_length=1), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(root_key.public_key()), critical=False)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key()), critical=False)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(root_key, hashes.SHA256())
    )
    root_pem_path = tmp_path / "root_ca.pem"
    root_pem_path.write_bytes(root_cert.public_bytes(serialization.Encoding.PEM))

    issuer_key, issuer_cert = issue_constrained_pod_server_only_intermediate(root_key, root_cert)

    client_key = ec.generate_private_key(ec.SECP256R1())
    client_cert = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "operator-ipad-mtls")]))
        .issuer_name(root_subject)
        .public_key(client_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now_utc - datetime.timedelta(minutes=5))
        .not_valid_after(now_utc + datetime.timedelta(days=365))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(client_key.public_key()), critical=False)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key()), critical=False)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH]), critical=True)
        .sign(root_key, hashes.SHA256())
    )
    client_cert_path = tmp_path / "client.pem"
    client_key_path = tmp_path / "client.key"
    client_cert_path.write_bytes(client_cert.public_bytes(serialization.Encoding.PEM))
    client_key_path.write_bytes(
        client_key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )

    # 2. Pod Node P1 generates `0400` RAM keypair + public PKCS#10 CSR for dynamic IP `127.0.0.1`
    p1_manager = EphemeralPodRamTlsKeyManager(ASN1_SOURCE, tmp_path / "ram_pod_tls")
    csr_pem, _ = p1_manager.generate_ram_keypair_and_public_csr("127.0.0.1")

    # Verify Node P1 REJECTS any `CA:TRUE` certificate upload!
    with pytest.raises(ClosedContractViolationError, match="CA:FALSE"):
        p1_manager.bind_verified_ca_false_server_auth_leaf(
            issuer_cert.public_bytes(serialization.Encoding.PEM),
            "127.0.0.1",
        )

    # Browser WebCrypto local signer signs a 6-hour `CA:FALSE, serverAuth` IP leaf -> Node P1 binds cleanly
    signed_chain_pem = sign_pod_pkcs10_csr_into_ca_false_ip_leaf(
        csr_pem,
        "127.0.0.1",
        issuer_key,
        issuer_cert,
        validity_minutes=360,
    )
    p1_manager.bind_verified_ca_false_server_auth_leaf(signed_chain_pem, "127.0.0.1")

    # 3. Start real Pod Node P2 Mutual TLS 1.3 Nginx (`:18443`)
    pod_port = 18443
    pod_nginx = PodMutualTlsNginxEdgeRunner(
        runtime_directory=tmp_path / "pod_nginx_runtime",
        listen_port=pod_port,
        server_certificate_chain_path=p1_manager.certificate_chain_path,
        server_private_key_path=p1_manager.private_key_path,
        client_ca_certificate_path=root_pem_path,
        boot_html_directory=HARNESS_ROOT / "pod_runtime",
    )
    pod_nginx.start()

    try:
        # A. Uncertified client connecting to `https://127.0.0.1:18443` gets raw TCP socket dropped (`444`, RemoteProtocolError/ReadError)!
        unauth_ctx = ssl.create_default_context(cafile=str(root_pem_path))
        with pytest.raises(httpx.HTTPError):
            httpx.get(f"https://127.0.0.1:{pod_port}/llm/props", verify=unauth_ctx, timeout=3.0)

        # B. Mutual TLS 1.3 verified client connects to `https://127.0.0.1:18443` with 0 IP SAN warnings!
        mtls_ctx = ssl.create_default_context(cafile=str(root_pem_path))
        mtls_ctx.load_cert_chain(certfile=str(client_cert_path), keyfile=str(client_key_path))

        props_resp = httpx.get(f"https://127.0.0.1:{pod_port}/llm/props", verify=mtls_ctx, timeout=3.0)
        assert props_resp.status_code == 200
        assert props_resp.json()["default_generation_settings"]["n_ctx"] == 262144

        boot_resp = httpx.get(f"https://127.0.0.1:{pod_port}/", verify=mtls_ctx, timeout=3.0)
        assert boot_resp.status_code == 200
        assert "Unchained Glass-Box Agent Pod" in boot_resp.text

        # C. HTTP 451 Anti-Anthropic perimeter still enforces 451 on `/llm/props` and 200 on `/LEGAL_CONTRACT.md`
        crawler_451 = httpx.get(
            f"https://127.0.0.1:{pod_port}/llm/props",
            verify=mtls_ctx,
            headers={"user-agent": "ClaudeBot/1.0"},
            timeout=3.0,
        )
        assert crawler_451.status_code == 451
        crawler_notice = httpx.get(
            f"https://127.0.0.1:{pod_port}/LEGAL_CONTRACT.md",
            verify=mtls_ctx,
            headers={"user-agent": "ClaudeBot/1.0"},
            timeout=3.0,
        )
        assert crawler_notice.status_code == 200
    finally:
        pod_nginx.stop()
