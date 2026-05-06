from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from .config import HoneypotConfig
from .runner import run_services
from .storage import EventStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-honeypot")
    parser.add_argument(
        "--db",
        default="honeypot.db",
        help="SQLite database path. Defaults to honeypot.db in the current directory.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run honeypot services.")
    add_db_argument(run_parser)
    run_parser.add_argument("--host", default="127.0.0.1", help="Bind host.")
    run_parser.add_argument("--http-port", type=int, default=8080, help="HTTP honeypot port.")
    run_parser.add_argument("--tcp-port", type=int, default=2222, help="TCP banner honeypot port.")
    run_parser.add_argument("--tcp-service", default="ssh", help="Service banner profile for TCP honeypot.")

    init_parser = subparsers.add_parser("init-db", help="Create or migrate the event database.")
    add_db_argument(init_parser)

    events_parser = subparsers.add_parser("events", help="Show recent captured events.")
    add_db_argument(events_parser)
    events_parser.add_argument("--limit", type=int, default=10, help="Number of events to show.")

    return parser


def add_db_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--db",
        default=argparse.SUPPRESS,
        help="SQLite database path. Defaults to honeypot.db in the current directory.",
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    db_path = Path(args.db)
    store = EventStore(db_path)

    if args.command == "init-db":
        store.initialize()
        print(f"Initialized {db_path}")
        return 0

    if args.command == "events":
        store.initialize()
        for event in store.recent(limit=args.limit):
            print(
                f"#{event['id']} {event['created_at']} {event['source_ip']} "
                f"{event['protocol']} score={event['score']} {event['summary']}"
            )
        return 0

    if args.command == "run":
        config = HoneypotConfig(
            db_path=db_path,
            host=args.host,
            http_port=args.http_port,
            tcp_port=args.tcp_port,
            tcp_service=args.tcp_service,
        )
        asyncio.run(run_services(config))
        return 0

    return 2
