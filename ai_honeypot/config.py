from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class HoneypotConfig:
    db_path: Path
    host: str = "127.0.0.1"
    http_port: int = 8080
    tcp_port: int = 2222
    tcp_service: str = "ssh"

