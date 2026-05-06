from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from .scoring import score_event
from .storage import EventStore


BANNERS = {
    "ssh": b"SSH-2.0-OpenSSH_8.4p1 Debian-5\r\n",
    "ftp": b"220 FTP service ready\r\n",
    "telnet": b"Debian GNU/Linux login: ",
}


class TcpBannerHoneypot:
    def __init__(self, host: str, port: int, service: str, store: EventStore) -> None:
        self.host = host
        self.port = port
        self.service = service
        self.store = store

    async def start(self) -> asyncio.AbstractServer:
        return await asyncio.start_server(self._handle_client, self.host, self.port)

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        peer = writer.get_extra_info("peername")
        source_ip = peer[0] if peer else "unknown"
        banner = BANNERS.get(self.service, BANNERS["ssh"])
        writer.write(banner)
        await writer.drain()

        try:
            raw = await asyncio.wait_for(reader.read(1024), timeout=3)
        except asyncio.TimeoutError:
            raw = b""

        payload = {
            "service": self.service,
            "banner": banner.decode("utf-8", errors="replace").strip(),
            "client_data_preview": raw.decode("utf-8", errors="replace"),
            "captured_at": datetime.now(UTC).isoformat(),
        }
        summary = f"{self.service} probe"
        score = score_event(protocol="tcp", summary=summary, payload=payload)
        self.store.add_event(
            source_ip=source_ip,
            protocol="tcp",
            summary=summary,
            payload=payload,
            score=score.value,
            reasons=score.reasons,
        )

        writer.close()
        await writer.wait_closed()

