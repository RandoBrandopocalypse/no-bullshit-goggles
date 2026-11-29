#!/usr/bin/env python3
"""Append-only event ledger for The Incinerator (standard library only).

The ledger is PRIVATE by default (.source-check/private/burn-ledger.tsv, gitignored; see
source-check.config.yaml). It is strictly a private local audit log: nothing here
posts, files or sends anything to anyone.

  python3 scripts/ledger_append.py append --json '{"id":"BURN-1","event":"BURN","grade":"B1","chorus_delta":1}'
  python3 scripts/ledger_append.py append --validate --json-file row.json   # validate the whole ledger first
  python3 scripts/ledger_append.py --validate        # exit 1 if any row is invalid
  python3 scripts/ledger_append.py --materialize     # exit 1 (no output state) if any row is invalid
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import socket
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source_check_config import load_config, resolve  # noqa: E402

COLUMNS = ["id", "timestamp_utc", "event", "grade", "pattern", "domain", "url", "capture_method",
           "archive_or_sha256", "quote", "gate_failed", "chorus_delta", "routed_to", "status", "notes"]
VALID_EVENTS = {"BURN", "CHORUS_INC", "STATUS_UPDATE"}
VALID_GRADES = {"B0", "B1", "B2", "B3", "B4", ""}
VALID_CAPTURE_METHODS = {"public", "local", "none"}
VALID_STATUSES = {"open", "filed", "acknowledged", "dead", "backlog"}
REQUIRED_DELTA = {"BURN": 1, "CHORUS_INC": 1, "STATUS_UPDATE": 0}


def default_ledger_path(config: str | None = None) -> Path:
    cfg = load_config(config).get("incinerator", {})
    return resolve(cfg.get("ledger_path", ".source-check/private/burn-ledger.tsv"))


def ensure_ledger(ledger_path: Path) -> None:
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    if not ledger_path.exists():
        with ledger_path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerow(COLUMNS)


def load_rows(ledger_path: Path) -> list[dict[str, str]]:
    ensure_ledger(ledger_path)
    with ledger_path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _delta(row: dict) -> int:
    raw = row.get("chorus_delta", "")
    try:
        return int(str(raw).strip())
    except (TypeError, ValueError):
        raise ValueError(f"chorus_delta must be an integer, got {raw!r}") from None


def check_row(row: dict, known_ids: set[str]) -> None:
    """Raise ValueError if `row` is not a valid next event given `known_ids` (ids with a BURN)."""
    event, row_id = row.get("event", ""), str(row.get("id", "")).strip()
    if not row_id:
        raise ValueError("row 'id' is required")
    if event not in VALID_EVENTS:
        raise ValueError(f"invalid event {event!r}")
    if event == "BURN" and row_id in known_ids:
        raise ValueError(f"duplicate BURN id {row_id!r}; use CHORUS_INC or STATUS_UPDATE")
    if event != "BURN" and row_id not in known_ids:
        raise ValueError(f"{event} for unknown id {row_id!r}")
    if row.get("grade", "") not in VALID_GRADES:
        raise ValueError(f"invalid grade {row.get('grade')!r}")
    if (row.get("capture_method") or "none") not in VALID_CAPTURE_METHODS:
        raise ValueError(f"invalid capture_method {row.get('capture_method')!r}")
    if (row.get("status") or "open") not in VALID_STATUSES:
        raise ValueError(f"invalid status {row.get('status')!r}")
    if _delta(row) != REQUIRED_DELTA[event]:
        raise ValueError(f"{event} must have chorus_delta = {REQUIRED_DELTA[event]}")


def validate_rows(rows: list[dict]) -> list[str]:
    errors, known = [], set()
    for i, r in enumerate(rows, 2):  # line 1 is the header
        try:
            check_row(r, known)
            if r["event"] == "BURN":
                known.add(r["id"].strip())
        except ValueError as exc:
            errors.append(f"line {i}: {exc}")
    return errors


class _FileLock:
    """Cross-platform O_EXCL lock with stale recovery (same approach as claim_lock)."""

    def __init__(self, target: Path, wait: float = 10.0):
        self.path = Path(str(target) + ".lock")
        self.wait = wait

    def __enter__(self):
        deadline = time.time() + self.wait
        while True:
            try:
                fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                os.write(fd, json.dumps({"pid": os.getpid(), "host": socket.gethostname()}).encode())
                os.close(fd)
                return self
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > 30:
                        os.rename(self.path, str(self.path) + f".stale.{os.getpid()}")
                        continue
                except FileNotFoundError:
                    continue
                if time.time() > deadline:
                    raise TimeoutError(f"timed out waiting for {self.path}")
                time.sleep(0.01)

    def __exit__(self, *exc):
        try:
            os.unlink(self.path)
        except FileNotFoundError:
            pass


def validate_and_append(ledger_path: Path, row: dict) -> None:
    """Validate one event against the current ledger and append it, under a file lock."""
    row = {k: ("" if v is None else str(v)) for k, v in row.items()}
    unknown = set(row) - set(COLUMNS)
    if unknown:
        raise ValueError(f"unknown columns {sorted(unknown)}")
    ensure_ledger(ledger_path)
    with _FileLock(ledger_path):
        rows = load_rows(ledger_path)
        known = {r["id"].strip() for r in rows if r.get("event") == "BURN"}
        check_row(row, known)
        if not row.get("timestamp_utc"):
            row["timestamp_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ordered = [str(row.get(c, "")).replace("\t", " ").replace("\n", " ") for c in COLUMNS]
        with ledger_path.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerow(ordered)
            f.flush()
            os.fsync(f.fileno())


def materialize_view(ledger_path: Path) -> dict[str, dict]:
    """Fold the event stream into current state per BURN id. Raises on any invalid row."""
    rows = load_rows(ledger_path)
    errors = validate_rows(rows)
    if errors:
        raise ValueError("; ".join(errors[:10]))
    state: dict[str, dict] = {}
    for r in rows:
        rid, ev = r["id"].strip(), r["event"]
        if ev == "BURN":
            state[rid] = {"id": rid, "first_seen_utc": r["timestamp_utc"], "last_updated_utc": r["timestamp_utc"],
                          "grade": r["grade"], "pattern": r["pattern"], "origin_domain": r["domain"],
                          "origin_url": r["url"], "capture_method": r["capture_method"],
                          "archive_or_sha256": r["archive_or_sha256"], "quote": r["quote"],
                          "gate_failed": r["gate_failed"], "chorus_count": 1, "reprint_urls": [],
                          "routed_to": r["routed_to"], "status": r["status"],
                          "notes": [r["notes"]] if r["notes"] else []}
        elif ev == "CHORUS_INC":
            state[rid]["chorus_count"] += 1
            state[rid]["last_updated_utc"] = r["timestamp_utc"]
            if r["url"]:
                state[rid]["reprint_urls"].append(r["url"])
        elif ev == "STATUS_UPDATE":
            state[rid]["status"] = r["status"]
            state[rid]["last_updated_utc"] = r["timestamp_utc"]
            if r["notes"]:
                state[rid]["notes"].append(r["notes"])
    return state


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Append-only ledger for The Incinerator (private by default).")
    ap.add_argument("--ledger", default=None, help="ledger path (default: incinerator.ledger_path in source-check.config.yaml)")
    ap.add_argument("--config", default=None)
    ap.add_argument("--validate", action="store_true", help="validate every row; exit 1 on any invalid row")
    ap.add_argument("--materialize", action="store_true", help="print folded state; exit 1 on any invalid row")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("append", help="validate and append one event")
    p.add_argument("--json", default=None, help="the event as a JSON object")
    p.add_argument("--json-file", default=None)
    p.add_argument("--validate", dest="validate_first", action="store_true", help="refuse to append if the ledger already has invalid rows")
    sub.add_parser("validate")
    sub.add_parser("materialize")
    args = ap.parse_args(argv)
    path = Path(args.ledger) if args.ledger else default_ledger_path(args.config)
    try:
        if args.validate or args.cmd == "validate":
            errors = validate_rows(load_rows(path))
            print(json.dumps({"valid": not errors, "rows": len(load_rows(path)), "errors": errors}))
            return 1 if errors else 0
        if args.materialize or args.cmd == "materialize":
            print(json.dumps(materialize_view(path), indent=2))
            return 0
        if args.cmd == "append":
            if bool(args.json) == bool(args.json_file):
                raise ValueError("give exactly one of --json or --json-file")
            row = json.loads(args.json if args.json else Path(args.json_file).read_text(encoding="utf-8"))
            if not isinstance(row, dict):
                raise ValueError("event must be a JSON object")
            if args.validate_first:
                errors = validate_rows(load_rows(path))
                if errors:
                    raise ValueError("ledger already invalid: " + "; ".join(errors[:5]))
            validate_and_append(path, row)
            print(json.dumps({"ok": True, "id": row.get("id"), "event": row.get("event"), "ledger": str(path)}))
            return 0
    except (ValueError, OSError, TimeoutError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
