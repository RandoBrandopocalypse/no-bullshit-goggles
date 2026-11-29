"""F07, F18, F13 (private ledger): ledger CLI, --validate, concurrency. Test plan section F."""
import json
import multiprocessing as mp
import os
import tempfile
import unittest
from pathlib import Path

from _util import REPO, run
import ledger_append as la
import source_check_config


def _burn(path, q):
    try:
        la.validate_and_append(Path(path), {"id": "BURN-1", "event": "BURN", "grade": "B2", "chorus_delta": "1"})
        q.put("ok")
    except ValueError:
        q.put("dup")


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.p = Path(self.d.name) / "l.tsv"

    def tearDown(self):
        self.d.cleanup()

    def cli(self, *a):
        return run(REPO / "scripts" / "ledger_append.py", "--ledger", self.p, *a)

    def test_append_cli_and_materialize(self):
        p = self.cli("append", "--json", json.dumps({"id": "BURN-1", "event": "BURN", "grade": "B1", "chorus_delta": 1}))
        self.assertEqual(p.returncode, 0, p.stdout)
        p = self.cli("append", "--validate", "--json", json.dumps({"id": "BURN-1", "event": "CHORUS_INC", "chorus_delta": 1, "url": "https://r.example"}))
        self.assertEqual(p.returncode, 0, p.stdout)
        p = self.cli("--materialize")
        self.assertEqual(json.loads(p.stdout)["BURN-1"]["chorus_count"], 2)

    def test_validate_fails_nonzero_on_bad_rows(self):
        la.ensure_ledger(self.p)
        with self.p.open("a") as f:
            f.write("BURN-9\t\tBURN\tB9\t\t\t\tnone\t\t\t\tabc\t\topen\t\n")
            f.write("GHOST\t\tCHORUS_INC\t\t\t\t\tnone\t\t\t\t1\t\topen\t\n")
        p = self.cli("--validate")
        self.assertEqual(p.returncode, 1)
        self.assertGreaterEqual(len(json.loads(p.stdout)["errors"]), 2)
        p = self.cli("--materialize")
        self.assertEqual(p.returncode, 1, "materialize must not return {} rc 0 on invalid rows")
        self.assertNotIn("Traceback", p.stderr)

    def test_non_integer_delta_is_clean_error(self):
        with self.assertRaises(ValueError):
            la.validate_and_append(self.p, {"id": "B", "event": "BURN", "grade": "B2", "chorus_delta": ""})
        p = self.cli("append", "--json", json.dumps({"id": "B", "event": "BURN", "chorus_delta": "x"}))
        self.assertEqual(p.returncode, 1)
        self.assertNotIn("Traceback", p.stderr)

    def test_concurrent_burns_exactly_one(self):
        ctx = mp.get_context("spawn")
        q = ctx.Queue()
        ps = [ctx.Process(target=_burn, args=(str(self.p), q)) for _ in range(50)]
        [x.start() for x in ps]
        [x.join(60) for x in ps]
        self.assertEqual(sum(1 for r in la.load_rows(self.p) if r["id"] == "BURN-1"), 1)

    def test_F13_ledger_private_by_default(self):
        cfg = source_check_config.load_config()["incinerator"]
        self.assertEqual(cfg["visibility"], "private")
        self.assertIs(cfg["auto_post"], False)
        self.assertIs(cfg["auto_file"], False)
        self.assertTrue(cfg["ledger_path"].startswith(".source-check/"))
        self.assertIn(".source-check/", (REPO / ".gitignore").read_text())
        self.assertEqual(la.default_ledger_path(), REPO / cfg["ledger_path"])  # F07: config is really read


if __name__ == "__main__":
    unittest.main()
