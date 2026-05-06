from __future__ import annotations

import asyncio

from .config import HoneypotConfig
from .http_honeypot import HttpHoneypot
from .storage import EventStore
from .tcp_honeypot import TcpBannerHoneypot


async def run_services(config: HoneypotConfig) -> None:
    store = EventStore(config.db_path)
    store.initialize()

    http_server = await HttpHoneypot(config.host, config.http_port, store).start()
    tcp_server = await TcpBannerHoneypot(
        config.host, config.tcp_port, config.tcp_service, store
    ).start()

    print(f"HTTP honeypot listening on {config.host}:{config.http_port}")
    print(f"TCP honeypot listening on {config.host}:{config.tcp_port} ({config.tcp_service})")
    print("Press Ctrl+C to stop.")

    try:
        async with http_server, tcp_server:
            await asyncio.gather(http_server.serve_forever(), tcp_server.serve_forever())
    except KeyboardInterrupt:
        print("Stopping honeypot services.")

