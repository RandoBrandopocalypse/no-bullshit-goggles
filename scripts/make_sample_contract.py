#!/usr/bin/env python3
"""Generate a fresh, signed sample contract so the quickstart works any day.

  python3 scripts/make_sample_contract.py --ttl 7d                # writes contracts/sample.handoff.json
  python3 scripts/make_sample_contract.py --ttl 2h --now 2030-01-01T00:00:00Z --out /tmp/c.json

Creates a local HMAC key at .source-check/hmac.key (gitignored, mode 0600) if none
exists and SOURCE_CHECK_HMAC_KEY is not set. Never commit the key.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contract_validate import DEFAULT_KEY_FILE, REPO_ROOT, ContractError, load_key, parse_aware, sign_contract  # noqa: E402

TEMPLATE = REPO_ROOT / "contracts" / "sample-quote-approval.template.json"
DEFAULT_OUT = REPO_ROOT / "contracts" / "sample.handoff.json"


def parse_ttl(raw: str) -> timedelta:
    m = re.fullmatch(r"(\d+)([dhm])", raw.strip())
    if not m or int(m.group(1)) == 0:
        raise ValueError(f"--ttl must look like 7d, 12h or 30m, got {raw!r}")
    n, unit = int(m.group(1)), m.group(2)
    return {"d": timedelta(days=n), "h": timedelta(hours=n), "m": timedelta(minutes=n)}[unit]


def ensure_key(key_file: Path) -> bytes:
    if os.environ.get("SOURCE_CHECK_HMAC_KEY") or key_file.exists():
        return load_key(key_file)
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(secrets.token_hex(32) + "\n", encoding="utf-8")
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return load_key(key_file)


def build(template: dict, now: datetime, ttl: timedelta, key: bytes) -> dict:
    c = dict(template)
    c["verification_id"] = str(uuid.uuid4())
    c["verified_at"] = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    c["expires_at"] = (now + ttl).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    order = ["contract", "verification_id", "verified_at", "expires_at", "grade", "rule", "assumptions",
             "permissions", "provenance", "advisory_rationale"]
    c = {k: c[k] for k in order if k in c}
    return sign_contract(c, key)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ttl", default="7d")
    ap.add_argument("--now", default=None, help="timezone-aware ISO time to sign as of (default: now)")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--template", default=str(TEMPLATE))
    ap.add_argument("--key-file", default=str(DEFAULT_KEY_FILE))
    args = ap.parse_args(argv)
    try:
        ttl = parse_ttl(args.ttl)
        now = parse_aware(args.now, "--now") if args.now else datetime.now(timezone.utc)
        key = ensure_key(Path(args.key_file))
        contract = build(json.loads(Path(args.template).read_text(encoding="utf-8")), now, ttl, key)
    except (ValueError, OSError, ContractError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "out": args.out, "verified_at": contract["verified_at"], "expires_at": contract["expires_at"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
