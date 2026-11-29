"""F07, F08, F19, F20: goggles_lint correctness and real CLI. Test plan section E."""
import json
import tempfile
import unittest
from pathlib import Path

from _util import REPO, run
import goggles_lint as gl


class HostTests(unittest.TestCase):  # F08
    def test_regulator_spoofing_and_host_edges(self):
        cases = {
            "https://wfinra.org/x": "unknown",
            "https://wwwirs.gov.example/": "unknown",
            "https://irs.gov.evil.example/": "unknown",
            "https://www.irs.gov/publications/p550": "S0",
            "https://irs.gov:443/pub": "S0",
            "https://IRS.GOV./p550": "S0",
            "https://apps.irs.gov/x": "S0",
            "https://web.archive.org/web/2020/https://irs.gov/p550": "unknown",
        }
        for url, want in cases.items():
            with self.subTest(url):
                self.assertEqual(gl.classify_domain_signal(url)["tier_hint"], want)

    def test_www_prefix_only(self):
        self.assertEqual(gl.normalize_host("https://www.wsj.com/a"), "wsj.com")
        self.assertEqual(gl.classify_domain_signal("https://www.w.example.com", "w.example.com")["tier_hint"], "S1")
        self.assertEqual(gl.classify_domain_signal("https://shop.acme.com", "www.acme.com")["tier_hint"], "S1")


class QuoteTests(unittest.TestCase):  # F19
    def test_real_quotes_match(self):
        self.assertIs(gl.verify_quote_in_dom("the \u201cwash-sale\u201d rule", 'the "wash-sale" rule')["value"], True)
        self.assertIs(gl.verify_quote_in_dom("wash-sale rule applies", "the <b>wash-sale</b> rule applies")["value"], True)
        self.assertIs(gl.verify_quote_in_dom("wash sale", "wash&nbsp;sale")["value"], True)
        self.assertIs(gl.verify_quote_in_dom("a \u2014 b", "a - b")["value"], True)

    def test_script_text_is_not_page_text(self):
        self.assertIsNot(gl.verify_quote_in_dom("hidden claim", "<script>var x='hidden claim'</script><p>hi</p>")["value"], True)

    def test_absence_is_weak_or_unknown(self):
        r = gl.verify_quote_in_dom("not there", "<p>something else</p>")
        self.assertIs(r["value"], False)
        self.assertLess(r["confidence"], 0.9)
        self.assertEqual(gl.verify_quote_in_dom("not there", "<p>x</p>", fully_rendered=False)["value"], "unknown")


class AffiliateTests(unittest.TestCase):  # F20
    def test_docs_and_code_params_not_monetized(self):
        for u in ["https://docs.python.org/3/search.html?q=x&tag=py", "https://github.com/org/repo?ref=main"]:
            with self.subTest(u):
                self.assertIsNot(gl.scan_affiliate_signals(u)["value"], True)

    def test_shorteners_are_unknown_not_clean(self):
        self.assertEqual(gl.scan_affiliate_signals("https://blog.example.com/p", ["https://bit.ly/a"] * 10)["value"], "unknown")
        self.assertEqual(gl.scan_affiliate_signals("https://amzn.to/3xYz")["value"], "unknown")
        self.assertEqual(gl.scan_affiliate_signals("https://example.com/go/brokerX")["value"], "unknown")

    def test_real_affiliate_tags_detected(self):
        self.assertIs(gl.scan_affiliate_signals("https://www.amazon.com/dp/B0?tag=site-20")["value"], True)
        self.assertIs(gl.scan_affiliate_signals("https://shop.example.com/x?aff=12")["value"], True)
        r = gl.scan_affiliate_signals("https://blog.example.com/p", ["https://shop.example.com/x?ref=me"] * 3)
        self.assertIs(r["value"], True)
        self.assertLessEqual(r["confidence"], 0.8)


class NamingAndCliTests(unittest.TestCase):  # F07
    def test_shingle_jaccard_named_honestly(self):
        self.assertEqual(gl.shingle_jaccard("guaranteed 12% yield", "guaranteed 12% yield"), 1.0)
        src = (REPO / "scripts" / "goggles_lint.py").read_text()
        self.assertNotIn("MinHash ", src.replace("not MinHash", ""))

    def test_lint_cli_url_and_html_file(self):
        with tempfile.TemporaryDirectory() as d:
            h = Path(d) / "p.html"; h.write_text("<p>The <i>fee</i> is 2%.</p>")
            links = Path(d) / "l.txt"; links.write_text("https://bit.ly/a\n")
            p = run(REPO / "scripts" / "goggles_lint.py", "lint", "--url", "https://www.irs.gov/p", "--html-file", h,
                    "--quote", "The fee is 2%.", "--outbound-file", links)
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual(out["tier"]["tier_hint"], "S0")
            self.assertIs(out["quote"]["value"], True)
            self.assertEqual(out["affiliate"]["value"], "unknown")
            p = run(REPO / "scripts" / "goggles_lint.py", "lint", "--url", "https://x.example", "--html-file", Path(d) / "missing.html", "--quote", "q")
            self.assertEqual(p.returncode, 2)
            self.assertNotIn("Traceback", p.stderr)

    def test_self_test_both_spellings(self):
        for args in (["self-test"], ["--self-test"]):
            self.assertEqual(run(REPO / "scripts" / "goggles_lint.py", *args).returncode, 0)


if __name__ == "__main__":
    unittest.main()
