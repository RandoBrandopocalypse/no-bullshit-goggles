#!/usr/bin/env python3
"""Validator for source-check.handoff/1 contracts (standard library only).

What it checks, in order (first failure wins, nothing is staged downstream):
1. JSON Schema: schemas/source-check.handoff.v1.schema.json, via a built-in validator for
   the subset the schema uses (types, const, enum, pattern, required,
   additionalProperties:false, minimum, minLength, date-time with timezone).
   If the optional `jsonschema` package is installed it is run as well.
2. Keyed signature: HMAC-SHA256 over the ENTIRE contract (every field except
   provenance.signature), canonical JSON. Editing permissions, max_notional,
   max_actions, irreversible, grade, expires_at, verified_at, the rule or the
   assumptions breaks the signature. Recomputing it needs the local key.
3. Time: timezone-aware timestamps only; verified_at < expires_at; verified_at
   not in the future; expires_at in the future (relative to --now, default now).
4. Capabilities: effective = contract capabilities ∩ the agent's real tool set.

What the signature protects against: edits by anyone who does not hold the
key (a web page, a copied file, another agent without the key). It does NOT
protect against someone who holds the key file. Keep the key out of git
(.source-check/ is gitignored) and out of any agent's context that reads web content.

CLI: one line of JSON on stdout. Exit 0 = valid, 2 = rejected, 1 = usage error.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import hmac
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schemas" / "source-check.handoff.v1.schema.json"
DEFAULT_KEY_FILE = REPO_ROOT / ".source-check" / "hmac.key"
SIG_ALG = "HMAC-SHA256"
CLOCK_SKEW_SECONDS = 300


class ContractError(ValueError):
    def __init__(self, code: str, detail: str):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail = code, detail


# ------------------------------------------------------------------ time

def parse_aware(value, field: str) -> datetime:
    if not isinstance(value, str):
        raise ContractError("SCHEMA", f"{field} must be an ISO-8601 string")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ContractError("SCHEMA", f"{field} is not an ISO-8601 date-time: {value!r}") from None
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ContractError("NAIVE_TIMESTAMP", f"{field} has no timezone: {value!r}")
    return dt


# ------------------------------------------------------------------ schema

_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "null": lambda v: v is None,
}


def schema_errors(value, schema: dict, path: str = "$") -> list[str]:
    errs: list[str] = []
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_TYPES[x](value) for x in types):
            return [f"{path}: expected {t}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: does not match {schema['pattern']}")
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than {schema['minLength']}")
        if schema.get("format") == "date-time":
            try:
                parse_aware(value, path)
            except ContractError as exc:
                errs.append(exc.detail)
    if _TYPES["number"](value) and "minimum" in schema and value < schema["minimum"]:
        errs.append(f"{path}: below minimum {schema['minimum']}")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}: missing required field {req!r}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = sorted(set(value) - set(props))
            if extra:
                errs.append(f"{path}: unexpected fields {extra}")
        for k, sub in props.items():
            if k in value:
                errs.extend(schema_errors(value[k], sub, f"{path}.{k}"))
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            errs.extend(schema_errors(item, schema["items"], f"{path}[{i}]"))
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            errs.append(f"{path}: items must be unique")
    return errs


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ signing

def canonical_payload(data: dict) -> bytes:
    body = copy.deepcopy(data)
    if isinstance(body.get("provenance"), dict):
        body["provenance"].pop("signature", None)
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def load_key(key_file: str | os.PathLike | None = None) -> bytes:
    env = os.environ.get("SOURCE_CHECK_HMAC_KEY", "")
    if env:
        return env.encode("utf-8")
    p = Path(key_file) if key_file else DEFAULT_KEY_FILE
    try:
        key = p.read_bytes().strip()
    except FileNotFoundError:
        raise ContractError("NO_KEY", f"signing key not found at {p} (run scripts/make_sample_contract.py or set SOURCE_CHECK_HMAC_KEY)") from None
    if len(key) < 32:
        raise ContractError("NO_KEY", "signing key must be at least 32 bytes")
    return key


def sign_contract(data: dict, key: bytes, key_id: str = "local") -> dict:
    signed = copy.deepcopy(data)
    signed.setdefault("provenance", {})
    signed["provenance"].pop("signature", None)
    mac = hmac.new(key, canonical_payload(signed), hashlib.sha256).hexdigest()
    signed["provenance"]["signature"] = {"alg": SIG_ALG, "key_id": key_id, "value": mac}
    return signed


def verify_signature(data: dict, key: bytes) -> None:
    sig = (data.get("provenance") or {}).get("signature") or {}
    if sig.get("alg") != SIG_ALG:
        raise ContractError("BAD_SIGNATURE", f"unsupported signature alg {sig.get('alg')!r}")
    expected = hmac.new(key, canonical_payload(data), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, str(sig.get("value", ""))):
        raise ContractError("BAD_SIGNATURE", "signature does not match: the contract was edited after signing, or signed with another key")


# ------------------------------------------------------------------ validate

def validate_contract(data, agent_tools: set[str] | None = None, *, key: bytes | None = None,
                      now: datetime | None = None, schema: dict | None = None) -> dict:
    """Return a report dict for a valid contract; raise ContractError otherwise."""
    if not isinstance(data, dict):
        raise ContractError("SCHEMA", "contract root must be a JSON object")
    errs = schema_errors(data, schema or load_schema())
    if errs:
        naive = [e for e in errs if "has no timezone" in e]
        raise ContractError("NAIVE_TIMESTAMP" if naive else "SCHEMA", "; ".join(errs[:5]))
    try:  # optional second opinion
        import jsonschema  # type: ignore
        jsonschema.validate(data, schema or load_schema())
    except ImportError:
        pass
    except Exception as exc:  # jsonschema.ValidationError
        raise ContractError("SCHEMA", str(getattr(exc, "message", exc))) from None

    verify_signature(data, key if key is not None else load_key())

    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ContractError("NAIVE_TIMESTAMP", "--now must include a timezone")
    verified = parse_aware(data["verified_at"], "verified_at")
    expires = parse_aware(data["expires_at"], "expires_at")
    if verified >= expires:
        raise ContractError("BAD_WINDOW", "verified_at must be earlier than expires_at")
    if (verified - now).total_seconds() > CLOCK_SKEW_SECONDS:
        raise ContractError("BAD_WINDOW", "verified_at is in the future")
    if expires <= now:
        raise ContractError("EXPIRED", f"contract expired at {data['expires_at']}; re-verify and re-sign")

    rule, perms = data["rule"], data["permissions"]
    caps = set(perms["capabilities"])
    tools = set(agent_tools) if agent_tools is not None else set()
    return {
        "valid": True,
        "verification_id": data["verification_id"],
        "rule_id": rule["id"],
        "grade": data["grade"],
        "null_parameters_requiring_gap_bind": sorted(k for k, v in rule["parameters"].items() if v is None),
        "effective_capabilities": sorted(caps & tools),
        "max_notional": perms["max_notional"],
        "max_actions": perms["max_actions"],
        "requires_human_ack": bool(perms["irreversible"]) or "stage" in caps,
        "expires_at": data["expires_at"],
    }


def _parse_now(raw: str) -> datetime:
    return parse_aware(raw, "--now")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate a signed source-check.handoff/1 contract.")
    ap.add_argument("contract", help="path to contract JSON")
    ap.add_argument("--agent-tools", default="read", help="comma list of tools this agent really has (default: read)")
    ap.add_argument("--key-file", default=None, help=f"HMAC key file (default {DEFAULT_KEY_FILE.relative_to(REPO_ROOT)}, or env SOURCE_CHECK_HMAC_KEY)")
    ap.add_argument("--now", default=None, help="evaluate as of this timezone-aware ISO time (tests/demos)")
    args = ap.parse_args(argv)
    try:
        try:
            data = json.loads(Path(args.contract).read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise ContractError("NOT_FOUND", f"no such file: {args.contract}") from None
        except json.JSONDecodeError as exc:
            raise ContractError("BAD_JSON", f"{exc.msg} at line {exc.lineno}") from None
        now = _parse_now(args.now) if args.now else None
        tools = {t.strip() for t in args.agent_tools.split(",") if t.strip()}
        report = validate_contract(data, tools, key=load_key(args.key_file), now=now)
    except ContractError as exc:
        print(json.dumps({"valid": False, "error": exc.code, "detail": exc.detail}))
        return 2
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
