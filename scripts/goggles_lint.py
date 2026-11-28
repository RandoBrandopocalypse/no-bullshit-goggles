#!/usr/bin/env python3
"""
Deterministic pre-context linter for No Bullshit Goggles (v1.0).
Design rule: Measure with three-state confidence (true | false | unknown);
never treat absence of signal as signal of absence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

AFFILIATE_PARAMS = {
    "ref",
    "aff",
    "affiliate",
    "tag",
    "utm_campaign",
    "subid",
    "clickid",
    "irclickid",
    "partner",
}

PRIMARY_THIRD_PARTY_MARKERS = (
    "irs.gov",
    "sec.gov",
    "finra.org",
    "law.cornell.edu",
    "govinfo.gov",
    "federalregister.gov",
)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def verify_quote_in_dom(quote: str, raw_dom_text: str) -> dict:
    """Mechanically prevents quote hallucination via normalized substring match."""
    if not raw_dom_text or not quote:
        return {"value": "unknown", "confidence": 0.0, "method": "dom_substring"}
    found = normalize_text(quote) in normalize_text(raw_dom_text)
    return {"value": found, "confidence": 1.0, "method": "dom_substring"}


def scan_affiliate_signals(url: str, outbound_links: list[str] | None = None) -> dict:
    """Three-state affiliate scanner: returns true, false, or unknown."""
    try:
        parsed = urlparse(url)
        query_keys = {k.lower() for k in parse_qs(parsed.query).keys()}
        url_hit = bool(query_keys & AFFILIATE_PARAMS)

        if not outbound_links:
            return {
                "value": True if url_hit else "unknown",
                "confidence": 0.95 if url_hit else 0.25,
                "method": "url_query_scan_only",
                "monetized_ratio": None,
            }

        tagged = 0
        for link in outbound_links:
            l_keys = {k.lower() for k in parse_qs(urlparse(link).query).keys()}
            if l_keys & AFFILIATE_PARAMS:
                tagged += 1

        ratio = tagged / len(outbound_links)
        is_monetized = url_hit or ratio >= 0.15
        return {
            "value": is_monetized,
            "confidence": 0.9,
            "method": "url_and_outbound_link_scan",
            "monetized_ratio": round(ratio, 3),
        }
    except Exception as exc:
        return {
            "value": "unknown",
            "confidence": 0.0,
            "method": f"error:{type(exc).__name__}",
            "monetized_ratio": None,
        }


def shingle_fingerprint(text: str, k: int = 5) -> set[str]:
    """Generates word k-shingles for deterministic syndication / chorus detection."""
    tokens = re.findall(r"[a-z0-9]+", normalize_text(text))
    if len(tokens) < k:
        return {" ".join(tokens)} if tokens else set()
    return {" ".join(tokens[i : i + k]) for i in range(len(tokens) - k + 1)}


def jaccard_similarity(text_a: str, text_b: str, k: int = 5) -> float:
    sa = shingle_fingerprint(text_a, k=k)
    sb = shingle_fingerprint(text_b, k=k)
    if not sa or not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 4)


def classify_domain_signal(url: str, entity_domain: str = "") -> dict:
    """Emits preliminary tier signals separating T0-third-party from T0-self."""
    host = urlparse(url).netloc.lower().lstrip("www.")
    if any(host == m or host.endswith("." + m) for m in PRIMARY_THIRD_PARTY_MARKERS):
        return {"tier_hint": "T0-third-party", "confidence": 0.95, "method": "regulator_allowlist"}
    if entity_domain and (host == entity_domain.lower() or host.endswith("." + entity_domain.lower())):
        return {"tier_hint": "T0-self", "confidence": 0.9, "method": "entity_self_match"}
    return {"tier_hint": "unknown", "confidence": 0.2, "method": "requires_doc_signal_audit"}


def save_local_snapshot(domain: str, date_str: str, raw_bytes: bytes, archive_dir: Path) -> dict:
    """Saves deterministic local HTML snapshot when public archive services block fetch."""
    digest = hashlib.sha256(raw_bytes).hexdigest()
    archive_dir.mkdir(parents=True, exist_ok=True)
    safe_domain = re.sub(r"[^a-zA-Z0-9.-]", "_", domain)
    filename = f"{date_str}-{safe_domain}-{digest[:8]}.html"
    out_path = archive_dir / filename
    out_path.write_bytes(raw_bytes)
    return {
        "capture_method": "local",
        "sha256": digest,
        "path": str(out_path),
    }


def run_self_test() -> None:
    q = verify_quote_in_dom(
        "wash-sale rule applies",
        "Under IRS rules, the wash-sale rule applies to substantially identical securities.",
    )
    assert q["value"] is True and q["confidence"] == 1.0

    aff = scan_affiliate_signals("https://example.com/review?ref=partner123", [])
    assert aff["value"] is True

    unk = scan_affiliate_signals("https://example.com/clean-looking-page", [])
    assert unk["value"] == "unknown"

    sim = jaccard_similarity(
        "this revolutionary ai trading bot guarantees twelve percent monthly yield",
        "this revolutionary ai trading bot guarantees twelve percent monthly yield today",
    )
    assert sim > 0.6

    tier = classify_domain_signal("https://www.irs.gov/publications/p550")
    assert tier["tier_hint"] == "T0-third-party"

    print(json.dumps({"self_test": "PASSED", "checks": 5}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deterministic pre-processor for No Bullshit Goggles.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification assertions.")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
