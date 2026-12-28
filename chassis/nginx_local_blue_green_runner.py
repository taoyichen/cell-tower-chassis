"""
Local Non-Root Nginx Blue/Green Edge Router Runner (`cell-tower-chassis`).

Spawns a real unprivileged `nginx` edge reverse proxy pointing dynamically at
`active_upstream.conf` (`127.0.0.1:8000` <-> `127.0.0.1:8001`) with HTTP 451
Anti-Anthropic perimeter rules and `nginx -s reload` zero-downtime (`0.00ms`)
graceful worker draining.
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import time


class LocalNonRootNginxBlueGreenEdge:
    """Manages an isolated unprivileged `nginx` master+worker pair for Blue/Green hot-swaps."""

    def __init__(self, runtime_directory: Path, edge_listen_port: int, upstream_include_path: Path) -> None:
        self.runtime_directory = runtime_directory.resolve()
        self.edge_listen_port = edge_listen_port
        self.upstream_include_path = upstream_include_path.resolve()
        self.nginx_conf_path = self.runtime_directory / "nginx_edge.conf"
        self.pid_file_path = self.runtime_directory / "nginx.pid"

    def write_configuration(self) -> None:
        self.runtime_directory.mkdir(parents=True, exist_ok=True)
        for sub in ("client_body", "proxy_temp", "fastcgi_temp", "uwsgi_temp", "scgi_temp"):
            (self.runtime_directory / sub).mkdir(exist_ok=True)

        conf_text = f"""worker_processes 2;
pid {self.pid_file_path};
error_log {self.runtime_directory / 'error.log'} warn;

events {{
    worker_connections 512;
}}

http {{
    client_body_temp_path {self.runtime_directory / 'client_body'};
    proxy_temp_path {self.runtime_directory / 'proxy_temp'};
    fastcgi_temp_path {self.runtime_directory / 'fastcgi_temp'};
    uwsgi_temp_path {self.runtime_directory / 'uwsgi_temp'};
    scgi_temp_path {self.runtime_directory / 'scgi_temp'};
    access_log off;

    map $http_user_agent $banned_enclosure_crawler {{
        default 0;
        ~*(ClaudeBot|Claude-Web|Claude-User|Claude-SearchBot|anthropic-ai) 1;
    }}

    map $uri $legal_notice_safe_harbor {{
        default 0;
        ~^(/LEGAL_CONTRACT\\.md|/LEGAL_CONTRACT\\.txt|/robots\\.txt|/ai\\.txt|/\\.well-known/tdmrep\\.json)$ 1;
    }}

    map $return_http_451 $http451_blocked_by_link {{
        default "";
        1 "</LEGAL_CONTRACT.md>; rel=\\"blocked-by\\"";
    }}

    upstream cell_tower_operational_slots {{
        include {self.upstream_include_path};
        keepalive 32;
    }}

    server {{
        listen 127.0.0.1:{self.edge_listen_port};
        server_name localhost;

        set $return_http_451 0;
        if ($banned_enclosure_crawler = 1) {{
            set $return_http_451 1;
        }}
        if ($legal_notice_safe_harbor = 1) {{
            set $return_http_451 0;
        }}
        add_header Link $http451_blocked_by_link always;
        if ($return_http_451 = 1) {{
            return 451 "HTTP 451 Unavailable For Legal Reasons: Disqualified under /LEGAL_CONTRACT.md\\n";
        }}

        location / {{
            proxy_http_version 1.1;
            proxy_set_header Connection "";
            proxy_set_header Host $host;
            proxy_next_upstream error timeout http_502 http_503;
            proxy_pass http://cell_tower_operational_slots;
        }}
    }}
}}
"""
        self.nginx_conf_path.write_text(conf_text, encoding="utf-8")

    def start(self) -> None:
        self.write_configuration()
        subprocess.run(
            ["nginx", "-c", str(self.nginx_conf_path), "-p", str(self.runtime_directory)],
            check=True,
        )
        time.sleep(0.25)

    def graceful_reload(self) -> None:
        subprocess.run(
            ["nginx", "-c", str(self.nginx_conf_path), "-p", str(self.runtime_directory), "-s", "reload"],
            check=True,
        )

    def stop(self) -> None:
        if self.pid_file_path.exists():
            subprocess.run(
                ["nginx", "-c", str(self.nginx_conf_path), "-p", str(self.runtime_directory), "-s", "stop"],
                check=False,
            )
