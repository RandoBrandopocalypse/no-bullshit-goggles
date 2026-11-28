#!/usr/bin/env python3
"""
Closed-schema validator for nbg.handoff/1 contracts.
Enforces additionalProperties=false, required fields, capability intersection,
and null-parameter GAP detection before downstream execution.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED_TOP = {
    "contract",
    "verification_id",
    "verified_at",
    "expires_at",
    "grade",
    "rule",
    "assumptions",
    "permissions",
    "provenance",
}
ALLOWED_TOP = REQUIRED_TOP | {"advisory_rationale"}
VALID_GRADES = {"REAL", "REAL_TAXED", "CONDITIONAL"}
VALID_CAPABILITIES = {"read", "compute", "stage"}


def compute_bundle_sha256(data: dict) -> str:
    """SHA-256 over the verified content (rule + assumptions + sorted source_ids),
    serialized as canonical JSON. Any edit to what was verified changes the hash."""
    bundle = {
        "rule": data["rule"],
        "assumptions": data["assumptions"],
        "source_ids": sorted(data["provenance"]["source_ids"]),
    }
    canonical = json.dumps(bundle, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def validate_contract(data: dict, agent_tools: set[str] | None = None) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Contract root must be a JSON object.")

    extra = set(data.keys()) - ALLOWED_TOP
    if extra:
        raise ValueError(f"Closed schema violation (additionalProperties=false): unexpected keys {extra}")

    missing = REQUIRED_TOP - set(data.keys())
    if missing:
        raise ValueError(f"Missing required contract fields: {missing}")

    if data["contract"] != "nbg.handoff/1":
        raise ValueError(f"Unsupported contract version: {data['contract']}")

    if data["grade"] not in VALID_GRADES:
        raise ValueError(f"Execution blocked: grade '{data['grade']}' is not executable.")

    expires = datetime.fromisoformat(data["expires_at"].replace("Z", "+00:00"))
    if expires <= datetime.now(timezone.utc):
        raise ValueError(f"Contract expired at {data['expires_at']}. Re-verification required.")

    rule = data["rule"]
    if set(rule.keys()) != {"id", "parameters", "preconditions", "halt_on"}:
        raise ValueError("Rule block violates closed schema.")

    null_params = [k for k, v in rule["parameters"].items() if v is None]

    perms = data["permissions"]
    if set(perms.keys()) != {"capabilities", "max_notional", "max_actions", "irreversible"}:
        raise ValueError("Permissions block violates closed schema.")

    expected_hash = compute_bundle_sha256(data)
    if data["provenance"].get("bundle_sha256") != expected_hash:
        raise ValueError("Provenance hash mismatch: verified content was altered after sign-off. Re-verification required.")

    caps = set(perms["capabilities"])
    if not caps.issubset(VALID_CAPABILITIES):
        raise ValueError(f"Invalid capabilities requested: {caps - VALID_CAPABILITIES}")

    effective_caps = sorted(caps & agent_tools) if agent_tools is not None else sorted(caps)

    return {
        "valid": True,
        "verification_id": data["verification_id"],
        "rule_id": rule["id"],
        "grade": data["grade"],
        "null_parameters_requiring_gap_bind": null_params,
        "effective_capabilities": effective_caps,
        "requires_human_ack": bool(perms["irreversible"]),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/contract_validate.py [--print-hash] <path-to-contract.json>")
        sys.exit(1)
    if sys.argv[1] == "--print-hash":
        print(compute_bundle_sha256(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))))
        sys.exit(0)
    payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    report = validate_contract(payload, agent_tools={"read", "compute", "stage"})
    print(json.dumps(report, indent=2))
