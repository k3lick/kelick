"""Backend tests: data integrity, commands, metrics, cross-language parity.
Run: python3 -m unittest discover -s tests -v   (from repo root)
"""
import io
import os
import re
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from kelick import __version__, cli, data  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


class DataTests(unittest.TestCase):
    def test_prices_positive_unique(self):
        names = [n for n, _ in data.PRICES]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(isinstance(p, int) and p > 0 for _, p in data.PRICES))

    def test_links_https_or_contact(self):
        for key, value in data.LINKS.items():
            self.assertTrue(value.startswith(("https://", "mailto:")), key)
            self.assertNotIn(" ", value)

    def test_contact_actions(self):
        self.assertEqual(data.CONTACT_ACTIONS["website"][0],
                         "https://kelickhub.com.ng")
        self.assertTrue(data.CONTACT_ACTIONS["whatsapp"][0].startswith(
            "https://wa.me/2348066048530?text="))
        self.assertTrue(data.CONTACT_ACTIONS["email"][0].startswith(
            "mailto:hello@kelickhub.com.ng?subject="))

    def test_works_https(self):
        for _name, url, _desc in data.WORKS:
            self.assertTrue(url.startswith("https://"))

    def test_version_matches_control(self):
        control = read("packaging", "debian", "control")
        self.assertIn(f"Version: {__version__}", control)


class CommandTests(unittest.TestCase):
    def run_main(self, argv):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(argv)
        return rc, out.getvalue()

    def test_each_command(self):
        for cmd in ("bio", "works", "links", "prices", "cv", "contact", "all"):
            rc, out = self.run_main([cmd])
            self.assertEqual(rc, 0, cmd)
            self.assertTrue(out.strip(), cmd)

    def test_prices_output_matches_data(self):
        _rc, out = self.run_main(["prices"])
        for name, price in data.PRICES:
            self.assertIn(name, out)
            self.assertIn(f"{price:,}", out)

    def test_open_commands(self):
        opened = []
        old = cli.open_action
        cli.open_action = lambda name: opened.append(name) or True
        try:
            for cmd in ("website", "services", "whatsapp", "email", "github", "youtube", "instagram", "tiktok", "x"):
                rc, _out = self.run_main([cmd])
                self.assertEqual(rc, 0, cmd)
        finally:
            cli.open_action = old
        self.assertEqual(opened, ["website", "services", "whatsapp", "email", "github", "youtube", "instagram", "tiktok", "x"])

    def test_invalid_command_exit_2(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                cli.main(["nope"])
        self.assertEqual(ctx.exception.code, 2)

    def test_menu_consistency(self):
        nums = [n for n, _c, _l in cli.MENU]
        self.assertEqual(nums, ["1", "2", "3", "4", "5", "6", "0"])
        for _n, cmd, _l in cli.MENU:
            if cmd != "exit":
                self.assertIn(cmd, cli.SECTIONS)


class SafetyTests(unittest.TestCase):
    def test_link_rejects_non_https_and_controls(self):
        old = cli.COLOUR
        cli.COLOUR = True
        try:
            self.assertEqual(cli.link("http://x.example", "x"), "x")
            self.assertIn("\x1b]8;;mailto:hello@kelickhub.com.ng",
                          cli.link(data.EMAIL_URL, "email"))
            self.assertEqual(cli.link("https://x.example/\x1b[31m", "x"), "x")
            self.assertIn("\x1b]8;;https://kelickhub.com.ng", cli.link("https://kelickhub.com.ng"))
        finally:
            cli.COLOUR = old

    def test_metrics_never_fabricated(self):
        cpu = cli._cpu_percent()
        self.assertTrue(cpu is None or 0.0 <= cpu <= 1.0)
        mem, _text = cli._mem_percent()
        self.assertTrue(mem is None or 0.0 <= mem <= 1.0)
        batt, _t = cli._battery()
        self.assertTrue(batt is None or 0.0 <= batt <= 1.0)
        up, rate = cli._net_status()
        self.assertIsInstance(up, list)
        self.assertTrue(rate is None or rate >= 0)


class ParityTests(unittest.TestCase):
    """Java/C#/web/README must not drift from data.py."""

    def test_prices_everywhere(self):
        for path in (("java", "Kelick.java"), ("csharp", "Kelick.cs"), ("README.md",)):
            text = read(*path)
            for _name, price in data.PRICES:
                self.assertIn(f"{price:,}", text, f"{path} missing {price:,}")

    def test_core_links_everywhere(self):
        for path in (("java", "Kelick.java"), ("csharp", "Kelick.cs"), ("web", "index.html")):
            text = read(*path)
            for url in ("https://kelickhub.com.ng", "https://github.com/k3lick",
                        "hello@kelickhub.com.ng", "Chat on WhatsApp"):
                self.assertIn(url, text, f"{path} missing {url}")
        # The WhatsApp number is never displayed in terminal editions.
        for path in (("java", "Kelick.java"), ("csharp", "Kelick.cs")):
            self.assertNotIn("2348066048530", read(*path), path)

    def test_java_csharp_exit_codes(self):
        self.assertIn("System.exit(2)", read("java", "Kelick.java"))
        self.assertIn("return 2", read("csharp", "Kelick.cs"))


if __name__ == "__main__":
    unittest.main()
