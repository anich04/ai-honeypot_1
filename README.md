# AI Honeypot

Defensive honeypot prototype for lab use. It starts local deception services, records connection attempts, and assigns a risk score to each event so suspicious behavior can be reviewed later.

The default bind address is `127.0.0.1` to keep first runs safe. Change it only inside an isolated lab network.

## Features

- HTTP catch-all honeypot that logs method, path, headers, body preview, and source IP.
- TCP banner honeypot for services such as SSH, FTP, or Telnet.
- SQLite event storage.
- Heuristic "AI-ready" scoring pipeline with clear reasons for each score.
- CLI for running services and inspecting recent events.

## Quick Start

```powershell
cd "C:\Users\chenn\OneDrive\Documents\New project\ai-honeypot"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m ai_honeypot run
```

In another terminal:

```powershell
curl http://127.0.0.1:8080/admin.php
python -m ai_honeypot events
```

## Commands

```powershell
python -m ai_honeypot run --http-port 8080 --tcp-port 2222
python -m ai_honeypot events --limit 20
python -m ai_honeypot init-db
```

## Lab Safety

- Keep the bind host as `127.0.0.1` until the VM/network isolation is confirmed.
- Do not expose this directly to the public internet.
- Use a NAT-only or host-only VirtualBox network for early testing.
- Treat captured payloads as untrusted data.

