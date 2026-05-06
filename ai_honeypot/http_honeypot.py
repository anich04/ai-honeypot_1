from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime

from .scoring import score_event
from .storage import EventStore


MAX_BODY_BYTES = 4096


class HttpHoneypot:
    def __init__(self, host: str, port: int, store: EventStore) -> None:
        self.host = host
        self.port = port
        self.store = store

    async def start(self) -> asyncio.AbstractServer:
        return await asyncio.start_server(self._handle_client, self.host, self.port)

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        peer = writer.get_extra_info("peername")
        source_ip = peer[0] if peer else "unknown"
        raw = await reader.read(MAX_BODY_BYTES)
        request = raw.decode("utf-8", errors="replace")
        method, path, headers = parse_http_request(request)
        summary = f"{method} {path}".strip()
        payload = {
            "request_preview": request[:MAX_BODY_BYTES],
            "headers": headers,
            "captured_at": datetime.now(UTC).isoformat(),
        }
        score = score_event(protocol="http", summary=summary, payload=payload)
        self.store.add_event(
            source_ip=source_ip,
            protocol="http",
            summary=summary or "invalid http request",
            payload=payload,
            score=score.value,
            reasons=score.reasons,
        )

        body = json.dumps({"status": "not_found"}).encode("utf-8")
        writer.write(
            b"HTTP/1.1 404 Not Found\r\n"
            b"Content-Type: application/json\r\n"
            + f"Content-Length: {len(body)}\r\n".encode("ascii")
            + b"Connection: close\r\n\r\n"
            + body
        )
        await writer.drain()
        writer.close()
        await writer.wait_closed()


def parse_http_request(request: str) -> tuple[str, str, dict[str, str]]:
    lines = request.splitlines()
    if not lines:
        return "", "", {}

    parts = lines[0].split()
    method = parts[0] if len(parts) >= 1 else ""
    path = parts[1] if len(parts) >= 2 else ""
    headers: dict[str, str] = {}

    for line in lines[1:]:
        if not line.strip():
            break
        name, separator, value = line.partition(":")
        if separator:
            headers[name.strip().lower()] = value.strip()

    return method, path, headers

