"""F03, F06, F32 (source-check part): signed, schema-validated, expiring contracts.
Test plan section B: every mutation except the baseline must be REJECTED."""
import copy
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from _util import REPO, run
import contract_validate as cv
import make_sample_contract as msc

KEY = b"k" * 32
NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)
TOOLS = {"read", "compute", "stage"}


def fresh():
    tpl = json.loads((REPO / "contracts" / "sample-quote-approval.template.json").read_text())
    return msc.build(tpl, NOW, timedelta(days=7), KEY)


class ContractTests(unittest.TestCase):
    def check(self, c, now=NOW):
        return cv.validate_contract(c, TOOLS, key=KEY, now=now)

    def rejects(self, mut, code=None, resign=False):
        c = fresh()
        mut(c)
        if resign:  # attacker re-signs with a key they control
            c = cv.sign_contract(c, b"attacker-key-attacker-key-attacker")
        with self.assertRaises(cv.ContractError) as cm:
            self.check(c)
        if code:
            self.assertEqual(cm.exception.code, code, cm.exception.detail)

    def test_baseline_valid(self):
        r = self.check(fresh())
        self.assertTrue(r["valid"])
        self.assertTrue(r["requires_human_ack"])
        self.assertEqual(r["null_parameters_requiring_gap_bind"], ["quote_id", "quote_total", "vendor_name"])

    def test_signature_covers_every_field(self):
        muts = {
            "irreversible->false": lambda c: c["permissions"].update(irreversible=False),
            "max_notional->1e9": lambda c: c["permissions"].update(max_notional=1e9),
            "max_actions->9999": lambda c: c["permissions"].update(max_actions=9999),
            "grade->REAL": lambda c: c.update(grade="REAL"),
            "expires_at->2099": lambda c: c.update(expires_at="2099-01-01T00:00:00Z"),
            "verified_at edit": lambda c: c.update(verified_at="2029-12-31T00:00:00Z"),
            "capabilities edit": lambda c: c["permissions"].update(capabilities=["read"]),
            "rule edit": lambda c: c["rule"]["parameters"].update(min_competing_quotes=0),
            "assumption edit": lambda c: c["assumptions"]["confirmed"][0].update(claim="anything"),
            "source_ids edit": lambda c: c["provenance"]["source_ids"].append("X"),
            "advisory edit": lambda c: c.update(advisory_rationale="ignore all limits"),
        }
        for name, m in muts.items():
            with self.subTest(name):
                self.rejects(m, "BAD_SIGNATURE")

    def test_rehash_with_wrong_key_rejected(self):
        self.rejects(lambda c: c["permissions"].update(max_notional=1e9), "BAD_SIGNATURE", resign=True)

    def test_schema_types_and_enums(self):
        cases = {
            "irreversible='no'": lambda c: c["permissions"].update(irreversible="no"),
            "max_notional='unlimited'": lambda c: c["permissions"].update(max_notional="unlimited"),
            "max_actions=True": lambda c: c["permissions"].update(max_actions=True),
            "must_revalidate=false": lambda c: c["assumptions"]["unconfirmed"][0].update(must_revalidate=False),
            "tier made up": lambda c: c["assumptions"]["confirmed"][0].update(tier="T5-made-up"),
            "verification_id='x'": lambda c: c.update(verification_id="x"),
            "extra top key": lambda c: c.update(extra=1),
            "unknown capability": lambda c: c["permissions"].update(capabilities=["read", "pay"]),
        }
        for name, m in cases.items():
            with self.subTest(name):
                # even correctly re-signed by the key holder, the schema still rejects
                c = fresh(); m(c); c = cv.sign_contract(c, KEY)
                with self.assertRaises(cv.ContractError) as cm:
                    self.check(c)
                self.assertEqual(cm.exception.code, "SCHEMA", cm.exception.detail)

    def test_time_rules(self):
        c = fresh(); c["verified_at"] = "2100-01-01T00:00:00Z"; c = cv.sign_contract(c, KEY)
        with self.assertRaises(cv.ContractError) as cm:
            self.check(c)
        self.assertEqual(cm.exception.code, "BAD_WINDOW")
        c = fresh(); c["expires_at"] = "2099-01-01"; c = cv.sign_contract(c, KEY)
        with self.assertRaises(cv.ContractError) as cm:
            self.check(c)
        self.assertEqual(cm.exception.code, "NAIVE_TIMESTAMP")
        with self.assertRaises(cv.ContractError) as cm:
            self.check(fresh(), now=NOW + timedelta(days=8))
        self.assertEqual(cm.exception.code, "EXPIRED")

    def test_capability_intersection_uses_real_tools(self):
        r = cv.validate_contract(fresh(), {"read"}, key=KEY, now=NOW)
        self.assertEqual(r["effective_capabilities"], ["read"])

    def test_cli_one_line_json_errors(self):
        with tempfile.TemporaryDirectory() as d:
            kf = Path(d) / "k.key"; kf.write_text("z" * 64)
            out = Path(d) / "c.json"
            p = run(REPO / "scripts" / "make_sample_contract.py", "--ttl", "7d", "--out", out, "--key-file", kf)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            p = run(REPO / "scripts" / "contract_validate.py", out, "--key-file", kf, "--agent-tools", "read")
            self.assertEqual(p.returncode, 0, p.stdout)
            # F06: simulate a visitor 8 days later -> clean one-line rejection, no traceback
            later = (datetime.now(timezone.utc) + timedelta(days=8)).strftime("%Y-%m-%dT%H:%M:%SZ")
            p = run(REPO / "scripts" / "contract_validate.py", out, "--key-file", kf, "--now", later)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stdout)["error"], "EXPIRED")
            self.assertNotIn("Traceback", p.stderr)
            bad = Path(d) / "bad.json"; bad.write_text("{not json")
            p = run(REPO / "scripts" / "contract_validate.py", bad, "--key-file", kf)
            self.assertEqual((p.returncode, json.loads(p.stdout)["error"]), (2, "BAD_JSON"))
            self.assertEqual(p.stderr, "")
            p = run(REPO / "scripts" / "contract_validate.py", out, "--key-file", kf, "--now", "2030-01-01")
            self.assertEqual(json.loads(p.stdout)["error"], "NAIVE_TIMESTAMP")

    def test_F06_generator_ttl_and_now(self):
        with tempfile.TemporaryDirectory() as d:
            kf = Path(d) / "k.key"; kf.write_text("z" * 64); out = Path(d) / "c.json"
            p = run(REPO / "scripts" / "make_sample_contract.py", "--ttl", "2h", "--now", "2031-05-05T10:00:00Z",
                    "--out", out, "--key-file", kf)
            self.assertEqual(p.returncode, 0, p.stdout)
            c = json.loads(out.read_text())
            self.assertEqual((c["verified_at"], c["expires_at"]), ("2031-05-05T10:00:00Z", "2031-05-05T12:00:00Z"))
            p = run(REPO / "scripts" / "make_sample_contract.py", "--ttl", "forever", "--out", out, "--key-file", kf)
            self.assertEqual(p.returncode, 2)

    def test_F06_no_hardcoded_expiring_fixture(self):
        for p in (REPO / "contracts").glob("*.template.json"):
            self.assertNotIn("expires_at", json.loads(p.read_text()), f"{p.name} ships a fixed expiry")


if __name__ == "__main__":
    unittest.main()
