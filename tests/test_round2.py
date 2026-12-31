"""Round-2 tweak tests: search, --json, --quiet, check, arrow cursor,
logo cache, metric guards. Run: python3 -m unittest discover -s tests"""
import io
import json
import os
import shutil
import sys
import unittest
from collections import namedtuple
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from kelick import cli, data  # noqa: E402

Size = namedtuple("Size", ["columns", "lines"])
ROOT = os.path.join(os.path.dirname(__file__), "..")


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        rc = cli.main(argv)
    return rc, out.getvalue()


class SearchTests(unittest.TestCase):
    def test_search_price_and_alias(self):
        hits = cli.search_results("e-commerce")
        self.assertTrue(any("300,000" in t for _k, t in hits))
        self.assertEqual(cli.search_results("shop"),
                         cli.search_results("e-commerce"))
        self.assertTrue(cli.search_results("linux"))

    def test_search_empty_state_and_exit_code(self):
        self.assertEqual(cli.search_results("zzzqq"), [])
        rc, out = run(["--quiet", "search", "zzzqq"])
        self.assertEqual(rc, 1)
        self.assertIn("No matches", out)
        rc, out = run(["--quiet", "search", "shop"])
        self.assertEqual(rc, 0)
        self.assertIn("E-commerce", out)

    def test_search_never_shows_number(self):
        for term in ("whatsapp", "chat", "234", "contact"):
            for _k, text in cli.search_results(term):
                self.assertNotIn("2348066048530", text)


class JsonTests(unittest.TestCase):
    def test_prices_json(self):
        rc, out = run(["prices", "--json"])
        self.assertEqual(rc, 0)
        payload = json.loads(out)
        self.assertEqual(len(payload["prices"]), len(data.PRICES))
        self.assertEqual(payload["prices"][0],
                         {"service": "Starter website", "price": 75000})

    def test_all_json_no_number(self):
        rc, out = run(["--json"])
        self.assertEqual(rc, 0)
        self.assertNotIn("2348066048530", out)
        payload = json.loads(out)
        self.assertEqual(payload["contact"]["whatsapp"],
                         {"label": "Chat on WhatsApp"})
        self.assertIn("url", payload["contact"]["website"])

    def test_search_json(self):
        rc, out = run(["search", "github", "--json"])
        self.assertEqual(rc, 0)
        self.assertTrue(json.loads(out))


class QuietCheckTests(unittest.TestCase):
    def test_quiet_open_prints_nothing_on_success(self):
        old = cli.open_action
        cli.open_action = lambda name: True
        try:
            rc, out = run(["--quiet", "whatsapp"])
        finally:
            cli.open_action = old
        self.assertEqual((rc, out), (0, ""))

    def test_check_ok(self):
        self.assertEqual(cli.validate_data(), [])
        rc, out = run(["check"])
        self.assertEqual(rc, 0)
        self.assertIn("data OK", out)
        rc, out = run(["check", "--json"])
        self.assertTrue(json.loads(out)["ok"])


class FrontendRound2Tests(unittest.TestCase):
    def test_selected_menu_highlight_fits_phone(self):
        old = shutil.get_terminal_size
        shutil.get_terminal_size = lambda fallback=(64, 24): Size(40, 24)
        cli._SELECTED = 2
        try:
            lines, _ = cli._dashboard_frame(None, 0.0, "  prompt › ")
        finally:
            shutil.get_terminal_size = old
            cli._SELECTED = 0
        plain = "\n".join(cli.strip_ansi(ln) for ln in lines)
        self.assertIn("▸[3] PRICES", plain)
        for line in lines[:-1]:
            self.assertLessEqual(cli.visible_len(line), 40)

    def test_logo_scale_cached_and_identical(self):
        a = cli._scale_braille(cli.SPLASH_EMBLEM, 24)
        b = cli._scale_braille(cli.SPLASH_EMBLEM, 24)
        self.assertIs(a, b)

    def test_net_counter_reset_is_none(self):
        cli._METRIC_STATE["net"] = (0.0, 10**12, 10**12)
        _up, rate = cli._net_status()
        self.assertIsNone(rate)

    def test_java_csharp_parity_new_commands(self):
        for path in (("java", "Kelick.java"), ("csharp", "Kelick.cs")):
            with open(os.path.join(ROOT, *path), encoding="utf-8") as fh:
                text = fh.read()
            for token in ("search", "check", "--json", "Chat on WhatsApp"):
                self.assertIn(token, text, f"{path} missing {token}")
            self.assertNotIn("2348066048530", text)


if __name__ == "__main__":
    unittest.main()
