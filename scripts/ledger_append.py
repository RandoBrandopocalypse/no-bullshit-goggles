#!/usr/bin/env python3
"""
Strict append-only event writer and materialized view builder for burn-ledger.tsv.
Validates schema invariants before writing so bad events cannot poison history.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

COLUMNS = [
    "id",
    "timestamp_utc",
    "event",
    "grade",
    "pattern",
    "domain",
    "url",
    "capture_method",
    "archive_or_sha256",
    "quote",
    "gate_failed",
    "chorus_delta",
    "routed_to",
    "status",
    "notes",
]

VALID_EVENTS = {"BURN", "CHORUS_INC", "STATUS_UPDATE"}
VALID_GRADES = {"B0", "B1", "B2", "B3", "B4", ""}
VALID_CAPTURE_METHODS = {"public", "local", "none"}
VALID_STATUSES = {"open", "filed", "acknowledged", "dead", "backlog"}


def ensure_ledger(ledger_path: Path) -> None:
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    if not ledger_path.exists():
        with ledger_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(COLUMNS)


def load_rows(ledger_path: Path) -> list[dict[str, str]]:
    ensure_ledger(ledger_path)
    with ledger_path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def validate_and_append(ledger_path: Path, row: dict[str, str]) -> None:
    existing = load_rows(ledger_path)
    existing_ids = {r["id"] for r in existing}

    event = row.get("event", "")
    row_id = row.get("id", "").strip()
    if not row_id:
        raise ValueError("Row 'id' is required.")
    if event not in VALID_EVENTS:
        raise ValueError(f"Invalid event '{event}'. Must be one of {VALID_EVENTS}.")

    if event == "BURN" and row_id in existing_ids:
        raise ValueError(f"Duplicate BURN id '{row_id}'. Use CHORUS_INC or STATUS_UPDATE.")
    if event in {"CHORUS_INC", "STATUS_UPDATE"} and row_id not in existing_ids:
        raise ValueError(f"Cannot emit {event} for unknown id '{row_id}'.")

    if row.get("grade", "") not in VALID_GRADES:
        raise ValueError(f"Invalid grade '{row.get('grade')}'.")
    if row.get("capture_method", "none") not in VALID_CAPTURE_METHODS:
        raise ValueError(f"Invalid capture_method '{row.get('capture_method')}'.")
    if row.get("status", "open") not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{row.get('status')}'.")

    delta = int(row.get("chorus_delta", "0"))
    if event == "BURN" and delta != 1:
        raise ValueError("BURN event must have chorus_delta = 1.")
    if event == "CHORUS_INC" and delta != 1:
        raise ValueError("CHORUS_INC event must have chorus_delta = 1.")
    if event == "STATUS_UPDATE" and delta != 0:
        raise ValueError("STATUS_UPDATE event must have chorus_delta = 0.")

    if not row.get("timestamp_utc"):
        row["timestamp_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    ordered = [str(row.get(col, "")).replace("\t", " ").replace("\n", " ") for col in COLUMNS]
    with ledger_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(ordered)


def materialize_view(ledger_path: Path) -> dict[str, dict]:
    """Folds append-only event stream into current state per origin burn ID."""
    rows = load_rows(ledger_path)
    state: dict[str, dict] = {}
    for r in rows:
        rid = r["id"]
        ev = r["event"]
        if ev == "BURN":
            state[rid] = {
                "id": rid,
                "first_seen_utc": r["timestamp_utc"],
                "last_updated_utc": r["timestamp_utc"],
                "grade": r["grade"],
                "pattern": r["pattern"],
                "origin_domain": r["domain"],
                "origin_url": r["url"],
                "capture_method": r["capture_method"],
                "archive_or_sha256": r["archive_or_sha256"],
                "quote": r["quote"],
                "gate_failed": r["gate_failed"],
                "chorus_count": int(r["chorus_delta"]),
                "reprint_urls": [],
                "routed_to": r["routed_to"],
                "status": r["status"],
                "notes": [r["notes"]] if r["notes"] else [],
            }
        elif ev == "CHORUS_INC" and rid in state:
            state[rid]["chorus_count"] += int(r["chorus_delta"])
            state[rid]["last_updated_utc"] = r["timestamp_utc"]
            if r["url"]:
                state[rid]["reprint_urls"].append(r["url"])
        elif ev == "STATUS_UPDATE" and rid in state:
            state[rid]["status"] = r["status"]
            state[rid]["last_updated_utc"] = r["timestamp_utc"]
            if r["notes"]:
                state[rid]["notes"].append(r["notes"])
    return state


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Append-only ledger manager for The Incinerator.")
    parser.add_argument("--ledger", default="ledger/burn-ledger.tsv", help="Path to burn-ledger.tsv")
    parser.add_argument("--materialize", action="store_true", help="Print folded current state as JSON")
    args = parser.parse_args()
    path = Path(args.ledger)
    ensure_ledger(path)
    if args.materialize:
        print(json.dumps(materialize_view(path), indent=2))
