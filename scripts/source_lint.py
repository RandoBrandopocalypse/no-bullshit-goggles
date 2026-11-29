#!/usr/bin/env python3
"""Deterministic helpers for Source Check (standard library only).

These are helpers an agent calls, not a full pipeline. Every signal is
three-state (true | false | "unknown"); absence of a signal is never proof of
cleanliness.

  python3 scripts/source_lint.py self-test
  python3 scripts/source_lint.py lint --url URL [--entity-domain D] [--html-file F --quote Q] [--outbound-file LINKS.txt]
  python3 scripts/source_lint.py similarity --a-file A.txt --b-file B.txt
  python3 scripts/source_lint.py snapshot --url URL --html-file F      # private local SHA-256 snapshot
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source_check_config import load_config, resolve  # noqa: E402

# Parameters that indicate affiliate/monetized links on any domain.
AFFILIATE_PARAMS = {"aff", "affiliate", "aff_id", "affid", "subid", "clickid", "irclickid", "partner", "partnerid"}
# Ambiguous parameters: only count on domains where they are known affiliate keys.
DOMAIN_PARAMS = {
    "amazon.": {"tag"},
    "ebay.": {"campid", "customid"},
}
# `ref` is affiliate on many shops but routine on code/docs hosts.
REF_IGNORE_HOSTS = ("github.com", "gitlab.com", "bitbucket.org", "python.org", "readthedocs.io",
                    "readthedocs.org", "pypi.org", "npmjs.com", "wikipedia.org", "mozilla.org")
SHORTENERS = {"bit.ly", "amzn.to", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "buff.ly", "rebrand.ly",
              "shorturl.at", "geni.us", "cutt.ly", "is.gd", "lnkd.in"}
REDIRECT_PATH = re.compile(r"/(go|out|recommends|refer|visit|link)/", re.I)

PRIMARY_THIRD_PARTY_MARKERS = (
    "irs.gov", "sec.gov", "finra.org", "law.cornell.edu", "govinfo.gov", "federalregister.gov",
    "ftc.gov", "consumerfinance.gov",
)
_QUOTE_FOLD = str.maketrans({"\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2033": '"', "\u2018": "'",
                             "\u2019": "'", "\u201a": "'", "\u2032": "'", "\u2013": "-", "\u2014": "-",
                             "\u2212": "-", "\u00a0": " "})


def normalize_host(url_or_host: str) -> str:
    """Hostname only (no port, no trailing dot, no leading www.), lowercase."""
    raw = url_or_host if "//" in url_or_host else "//" + url_or_host
    host = (urlparse(raw).hostname or "").rstrip(".").lower()
    return host.removeprefix("www.")


def _host_matches(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", html.unescape(text)).translate(_QUOTE_FOLD)
    return re.sub(r"\s+", " ", text).strip().lower()


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "template"}:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript", "template"} and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def dom_text(raw: str) -> str:
    if "<" not in raw:
        return raw
    p = _TextExtractor()
    p.feed(raw)
    p.close()
    return " ".join(p.parts)


def verify_quote_in_dom(quote: str, raw_dom_text: str, *, fully_rendered: bool = True) -> dict:
    """Check that a quote appears in the page text (tags stripped, entities
    unescaped, Unicode quotes/dashes folded). Not finding it is weak evidence,
    and is "unknown" if the page may not be fully rendered."""
    if not raw_dom_text or not quote:
        return {"value": "unknown", "confidence": 0.0, "method": "dom_text_match"}
    found = normalize_text(quote) in normalize_text(dom_text(raw_dom_text))
    if found:
        return {"value": True, "confidence": 0.95, "method": "dom_text_match"}
    if not fully_rendered:
        return {"value": "unknown", "confidence": 0.2, "method": "dom_text_match:not_fully_rendered"}
    return {"value": False, "confidence": 0.6, "method": "dom_text_match"}


def _link_signal(link: str) -> str:
    """'tagged' | 'unknown' | 'plain' for one URL."""
    parsed = urlparse(link)
    host = normalize_host(link)
    keys = {k.lower() for k in parse_qs(parsed.query).keys()}
    if keys & AFFILIATE_PARAMS:
        return "tagged"
    for dom, params in DOMAIN_PARAMS.items():
        if (host.startswith(dom) or ("." + dom) in host) and keys & params:
            return "tagged"
    if "ref" in keys and not any(_host_matches(host, h) for h in REF_IGNORE_HOSTS) and not host.startswith("docs."):
        return "tagged"
    if host in SHORTENERS or REDIRECT_PATH.search(parsed.path or ""):
        return "unknown"
    return "plain"


def scan_affiliate_signals(url: str, outbound_links: list[str] | None = None) -> dict:
    """Three-state affiliate scanner. Shorteners and /go/ redirects are unknown, never clean."""
    try:
        own = _link_signal(url)
        if not outbound_links:
            if own == "tagged":
                return {"value": True, "confidence": 0.8, "method": "url_query_scan_only", "monetized_ratio": None}
            return {"value": "unknown", "confidence": 0.25, "method": "url_query_scan_only", "monetized_ratio": None}
        sig = [_link_signal(l) for l in outbound_links]
        tagged, unknown = sig.count("tagged"), sig.count("unknown")
        ratio = tagged / len(sig)
        if own == "tagged" or ratio >= 0.15:
            return {"value": True, "confidence": 0.8, "method": "url_and_outbound_link_scan",
                    "monetized_ratio": round(ratio, 3), "unresolved_links": unknown}
        if unknown:
            return {"value": "unknown", "confidence": 0.3, "method": "url_and_outbound_link_scan",
                    "monetized_ratio": round(ratio, 3), "unresolved_links": unknown}
        return {"value": False, "confidence": 0.5, "method": "url_and_outbound_link_scan",
                "monetized_ratio": round(ratio, 3), "unresolved_links": 0}
    except Exception as exc:  # malformed input must never look clean
        return {"value": "unknown", "confidence": 0.0, "method": f"error:{type(exc).__name__}", "monetized_ratio": None}


def shingle_fingerprint(text: str, k: int = 5) -> set[str]:
    """Word k-shingles for syndication / chorus detection."""
    tokens = re.findall(r"[a-z0-9]+", normalize_text(text))
    if len(tokens) < k:
        return {" ".join(tokens)} if tokens else set()
    return {" ".join(tokens[i: i + k]) for i in range(len(tokens) - k + 1)}


def shingle_jaccard(text_a: str, text_b: str, k: int = 5) -> float:
    """Exact Jaccard similarity of word shingles (not MinHash; fine for page-sized text)."""
    sa, sb = shingle_fingerprint(text_a, k=k), shingle_fingerprint(text_b, k=k)
    if not sa or not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 4)


jaccard_similarity = shingle_jaccard  # backward-compatible name


def classify_domain_signal(url: str, entity_domain: str = "") -> dict:
    """Preliminary source-tier hint: S0 (neutral primary) vs S1 (the entity's own site)."""
    host = normalize_host(url)
    if host and any(_host_matches(host, m) for m in PRIMARY_THIRD_PARTY_MARKERS):
        return {"tier_hint": "S0", "confidence": 0.9, "method": "regulator_allowlist", "host": host}
    ent = normalize_host(entity_domain) if entity_domain else ""
    if ent and _host_matches(host, ent):
        return {"tier_hint": "S1", "confidence": 0.9, "method": "entity_self_match", "host": host}
    return {"tier_hint": "unknown", "confidence": 0.2, "method": "requires_doc_signal_audit", "host": host}


def save_local_snapshot(domain: str, date_str: str, raw_bytes: bytes, archive_dir: Path) -> dict:
    """Private local SHA-256 snapshot. Self-attested evidence: never present it as a public archive."""
    digest = hashlib.sha256(raw_bytes).hexdigest()
    archive_dir.mkdir(parents=True, exist_ok=True)
    safe_domain = re.sub(r"[^a-zA-Z0-9.-]", "_", domain)
    out_path = archive_dir / f"{date_str}-{safe_domain}-{digest[:8]}.html"
    out_path.write_bytes(raw_bytes)
    return {"capture_method": "local", "evidence_class": "self-attested", "sha256": digest, "path": str(out_path)}


def lint(url: str, entity_domain: str = "", html_text: str | None = None, quote: str | None = None,
         outbound: list[str] | None = None) -> dict:
    out = {"url": url, "tier": classify_domain_signal(url, entity_domain),
           "affiliate": scan_affiliate_signals(url, outbound)}
    if quote is not None:
        out["quote"] = verify_quote_in_dom(quote, html_text or "")
    return out


def run_self_test() -> int:
    assert verify_quote_in_dom("wash-sale rule applies", "the <b>wash-sale</b> rule applies")["value"] is True
    assert verify_quote_in_dom("the \u201cx\u201d rule", 'the "x" rule')["value"] is True
    assert scan_affiliate_signals("https://example.com/review?aff=partner123")["value"] is True
    assert scan_affiliate_signals("https://example.com/clean-looking-page")["value"] == "unknown"
    assert scan_affiliate_signals("https://github.com/o/r?ref=main", ["https://github.com/o/r?ref=main"])["value"] is False
    assert shingle_jaccard("a b c d e f g h", "a b c d e f g h i") > 0.6
    assert classify_domain_signal("https://www.irs.gov/publications/p550")["tier_hint"] == "S0"
    assert classify_domain_signal("https://wfinra.org/x")["tier_hint"] == "unknown"
    print(json.dumps({"self_test": "PASSED", "checks": 8}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Deterministic helpers for Source Check.")
    ap.add_argument("--self-test", action="store_true", help="same as the self-test command")
    ap.add_argument("--config", default=None)
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("self-test")
    p = sub.add_parser("lint", help="tier hint + affiliate scan (+ quote check) for one URL")
    p.add_argument("--url", required=True)
    p.add_argument("--entity-domain", default="")
    p.add_argument("--html-file", default=None)
    p.add_argument("--quote", default=None)
    p.add_argument("--outbound-file", default=None, help="text file, one outbound link per line")
    p.add_argument("--outbound", action="append", default=[], help="outbound link (repeatable)")
    p = sub.add_parser("similarity")
    p.add_argument("--a-file", required=True)
    p.add_argument("--b-file", required=True)
    p.add_argument("--k", type=int, default=5)
    p = sub.add_parser("snapshot")
    p.add_argument("--url", required=True)
    p.add_argument("--html-file", required=True)
    args = ap.parse_args(argv)
    try:
        if args.self_test or args.cmd == "self-test":
            return run_self_test()
        if args.cmd == "lint":
            html_text = Path(args.html_file).read_text(encoding="utf-8", errors="replace") if args.html_file else None
            outbound = list(args.outbound)
            if args.outbound_file:
                outbound += [l.strip() for l in Path(args.outbound_file).read_text().splitlines() if l.strip()]
            print(json.dumps(lint(args.url, args.entity_domain, html_text, args.quote, outbound or None)))
            return 0
        if args.cmd == "similarity":
            a, b = Path(args.a_file).read_text(), Path(args.b_file).read_text()
            print(json.dumps({"method": "shingle_jaccard", "k": args.k, "similarity": shingle_jaccard(a, b, args.k)}))
            return 0
        if args.cmd == "snapshot":
            cfg = load_config(args.config).get("incinerator", {})
            archive = resolve(cfg.get("local_archive_dir", ".source-check/private/archives"))
            date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            print(json.dumps(save_local_snapshot(normalize_host(args.url), date, Path(args.html_file).read_bytes(), archive)))
            return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": type(exc).__name__, "detail": str(exc)}))
        return 2
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
