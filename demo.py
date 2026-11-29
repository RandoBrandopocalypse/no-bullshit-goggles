#!/usr/bin/env python3
"""source-check demo: runs the real helpers offline in a temp folder (about 3 seconds, stdlib only).

Shows the loop on one made-up claim: write the expectation, check it against a primary
source, record the miss in the private local ledger, and stop for a human. Nothing is
fetched, posted, filed or sent. A fresh throwaway key is made in the temp folder.

  python3 demo.py
"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable


KEEP = ("valid", "error", "ok", "rows", "id", "grade", "verification_id", "expires_at")


def run(*args):
    p = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)
    out = (p.stdout.strip().splitlines() or [p.stderr.strip()])[-1]
    try:
        d = json.loads(out)
    except ValueError:
        return p.returncode, out
    if "tier" in d:  # lint output: keep the signals that matter
        brief = {"tier_hint": d["tier"]["tier_hint"]}
        if "quote" in d:
            brief["quote_found"] = d["quote"]["value"]
        return p.returncode, json.dumps(brief)
    return p.returncode, json.dumps({k: d[k] for k in KEEP if k in d})


def show(step, rc, out, expect_rc):
    ok = "ok " if rc == expect_rc else "BAD"
    print(f"[{ok}] {step:<46} exit={rc}  {out[:110]}")
    return rc == expect_rc


def main() -> int:
    t0 = time.time()
    good = True
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        print("EXPECTATION: a page claims a 'guaranteed 12% yield'; the fund's own prospectus should say otherwise.")
        page = t / "page.html"
        page.write_text("<p>This fund pays a <b>guaranteed&nbsp;12% yield</b>!</p>", encoding="utf-8")
        good &= show("1 quote is really on the page", *run("scripts/source_lint.py", "lint", "--url",
                     "https://example.com/offer", "--html-file", str(page), "--quote", "guaranteed 12% yield"), 0)
        good &= show("2 primary source gets an S0 hint", *run("scripts/source_lint.py", "lint", "--url",
                     "https://www.sec.gov/edgar/search"), 0)
        good &= show("3 look-alike domain stays 'unknown'", *run("scripts/source_lint.py", "lint", "--url",
                     "https://wfinra.org/x"), 0)
        key, c = t / "k", t / "c.json"
        good &= show("4 sign a fresh 7-day hand-off contract", *run("scripts/make_sample_contract.py", "--ttl", "7d",
                     "--out", str(c), "--key-file", str(key)), 0)
        good &= show("5 validate it (read,compute)", *run("scripts/contract_validate.py", str(c), "--key-file",
                     str(key), "--agent-tools", "read,compute"), 0)
        bad = json.loads(c.read_text(encoding="utf-8"))
        bad["grade"] = "REAL"  # one field edited after signing
        (t / "tampered.json").write_text(json.dumps(bad), encoding="utf-8")
        good &= show("6 tampered contract is refused", *run("scripts/contract_validate.py", str(t / "tampered.json"),
                     "--key-file", str(key)), 2)
        good &= show("7 same contract in 2099 is EXPIRED", *run("scripts/contract_validate.py", str(c), "--key-file",
                     str(key), "--now", "2099-01-01T00:00:00Z"), 2)
        ledger = t / "ledger.tsv"
        event = {"id": "BURN-DEMO-1", "event": "BURN", "grade": "B2", "chorus_delta": 1}
        good &= show("8 MISS: log it to the private local ledger", *run("scripts/ledger_append.py", "--ledger",
                     str(ledger), "append", "--json", json.dumps(event)), 0)
        good &= show("9 ledger validates", *run("scripts/ledger_append.py", "--ledger", str(ledger), "--validate"), 0)
    print("NEXT: draft a rule for the miss in drafts/; it stays inactive until a human approves it.")
    print(f"demo: {'PASS' if good else 'FAIL'} in {time.time() - t0:.1f}s (offline, temp files only)")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
