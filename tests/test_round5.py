"""Round-5 tweak tests: refresh gating helpers, clock/date header,
cursor wrap, page indicators, narrow/wide layouts, env config,
metrics failure modes, expanded check, exit codes, Blood sync.
Run: python3 -m unittest discover -s tests"""
import io
import os
import re
import shutil
import sys
import unittest
from collections import namedtuple
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from kelick import cli, data  # noqa: E402

Size = namedtuple("Size", ["columns", "lines"])
ROOT = os.path.join(os.path.dirname(__file__), "..")


def frame(cols, rows):
    old = shutil.get_terminal_size
    shutil.get_terminal_size = lambda fallback=(64, 24): Size(cols, rows)
    try:
        lines, _ = cli._dashboard_frame(None, 0.0, "  prompt › ")
    finally:
        shutil.get_terminal_size = old
    return [cli.strip_ansi(line) for line in lines]


class CursorAndPagingTests(unittest.TestCase):
    def test_cursor_wraps_both_ways(self):
        cli._SELECTED = 0
        self.assertEqual(cli._move_selection(-1), len(cli.MENU) - 1)
        self.assertEqual(cli._move_selection(1), 0)
        cli._SELECTED = 2

    def test_page_indicators_and_prompts(self):
        self.assertEqual(cli._page_count(0, 10), 1)
        self.assertEqual(cli._page_count(25, 10), 3)
        self.assertEqual(cli._page_note(1, 3), "page 2/3")
        self.assertIn("next", cli._page_prompt(0, 3))
        self.assertIn("prev", cli._page_prompt(1, 3))
        self.assertIn("back", cli._page_prompt(2, 3))
        self.assertNotIn("next", cli._page_prompt(2, 3))
        self.assertEqual(cli._page_prompt(0, 1), "  Enter/q › back  ")


class LayoutTests(unittest.TestCase):
    def test_narrow_32_cols_no_overflow(self):
        for line in frame(32, 40):
            self.assertLessEqual(cli.visible_len(line), 32, line)

    def test_wide_160_cols_capped_and_centred(self):
        lines = frame(160, 40)
        for line in lines:
            self.assertLessEqual(cli.visible_len(line), 160, line)
        # Laptop panels capped at 140 wide, centred: nothing panel-like
        # in the outer 10 columns of the panel rows.
        for line in lines[1:30]:
            self.assertEqual(line[:9].strip(), "", line)
            self.assertEqual(line[151:].strip(), "", line)

    def test_header_clock_date_wide_time_only_phone(self):
        self.assertRegex(cli._header_clock(120),
                         r"^\w{3} \d{2} \w{3} \d{4}  \d{2}:\d{2}:\d{2}$")
        self.assertRegex(cli._header_clock(44), r"^\d{2}:\d{2}:\d{2}$")
        wide = frame(120, 40)[0]
        self.assertRegex(wide, r"\d{4}  \d{2}:\d{2}:\d{2}")


class MetricsFailureTests(unittest.TestCase):
    def test_permission_errors_are_honest_na(self):
        with mock.patch.object(cli, "_read_text",
                               side_effect=PermissionError("denied")):
            self.assertIsNone(cli._cpu_percent())
            self.assertEqual(cli._mem_percent(), (None, None))

    def test_missing_files_are_honest_na(self):
        with mock.patch.object(cli, "_read_text",
                               side_effect=FileNotFoundError):
            self.assertIsNone(cli._cpu_percent())
            self.assertEqual(cli._mem_percent(), (None, None))
        with mock.patch("glob.glob", return_value=[]):
            up, rate = cli._net_status()
            self.assertEqual(up, [])
            self.assertIsNone(rate)


class ValidateDataTests(unittest.TestCase):
    def test_current_data_valid(self):
        self.assertEqual(cli.validate_data(), [])

    def test_expanded_checks_catch_problems(self):
        bad_links = dict(data.LINKS)
        bad_links["Email"] = "mailto:not-an-email"
        bad_links["Website"] = "https://user:pass@kelickhub.com.ng"
        with mock.patch.object(cli, "LINKS", bad_links):
            problems = cli.validate_data()
        self.assertTrue(any("email format" in p for p in problems))
        self.assertTrue(any("link host" in p for p in problems))
        shuffled = list(data.PRICES)
        shuffled[0], shuffled[1] = shuffled[1], shuffled[0]
        with mock.patch.object(cli, "PRICES", shuffled):
            self.assertTrue(any("out of order" in p
                                for p in cli.validate_data()))


class EnvAndExitCodeTests(unittest.TestCase):
    def test_env_vars_documented_in_help(self):
        text = "\n".join(cli.strip_ansi(l) for l in cli.help_lines())
        for var in ("NO_COLOR", "KELICK_NO_SPLASH",
                    "KELICK_REDUCED_MOTION", "KELICK_NO_ANIMATION"):
            self.assertIn(var, text)
        with open(os.path.join(ROOT, "README.md")) as fh:
            readme = fh.read()
        for var in ("KELICK_NO_SPLASH", "KELICK_REDUCED_MOTION",
                    "Exit codes"):
            self.assertIn(var, readme)

    def test_no_splash_env_flag_exists(self):
        self.assertTrue(hasattr(cli, "NO_SPLASH"))

    def test_exit_codes(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["check", "-q"]), 0)
            self.assertEqual(cli.main(["search", "zzznomatch"]), 1)
        with self.assertRaises(SystemExit) as ctx:
            with redirect_stdout(io.StringIO()):
                cli.main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        with self.assertRaises(SystemExit) as ctx:
            with redirect_stdout(io.StringIO()), \
                    mock.patch("sys.stderr", io.StringIO()):
                cli.main(["nosuchcommand"])
        self.assertEqual(ctx.exception.code, 2)

    def test_lazy_imports_not_loaded_at_import_time(self):
        # argparse/textwrap must not be top-level imports in cli.py.
        with open(os.path.join(ROOT, "python/kelick/cli.py")) as fh:
            head = fh.read().split("TTY =")[0]
        self.assertNotIn("\nimport argparse", head)
        self.assertNotIn("\nimport textwrap", head)
        self.assertNotIn("\nimport unicodedata", head)


class BloodSyncTests(unittest.TestCase):
    def test_blood_module_matches_data(self):
        with open(os.path.join(ROOT, "blood/kelick-info/main.blood")) as fh:
            blood = fh.read()
        self.assertIn("hello@kelickhub.com.ng", blood)
        self.assertIn("Chat on WhatsApp", blood)
        self.assertNotRegex(blood, r"\d{7,}")  # no phone number
        for name in ("Starter website", "E-commerce", "Linux support"):
            price = dict(data.PRICES)[name]
            self.assertIn(f"NGN {price:,}", blood)

    def test_java_csharp_help_parity(self):
        for path in ("java/Kelick.java", "csharp/Kelick.cs"):
            with open(os.path.join(ROOT, path)) as fh:
                text = fh.read()
            self.assertIn("hello@kelickhub.com.ng", text)
            self.assertIn("search <term>", text)
            self.assertIn("Exit codes", text)
            self.assertNotRegex(text, r"wa\.me/\d")


if __name__ == "__main__":
    unittest.main()


class InstantKeyTests(unittest.TestCase):
    def test_dashboard_digits_instant_letters_not(self):
        self.assertEqual(cli._instant_key("3", "", None, True), "3")
        self.assertEqual(cli._instant_key("?", "", None, True), "?")
        self.assertIsNone(cli._instant_key("h", "", None, True))
        self.assertIsNone(cli._instant_key("3", "/se", None, True))

    def test_card_and_exit_keys(self):
        card = ("[3] SERVICE PRICES", [], "page 1/1")
        self.assertEqual(cli._instant_key("q", "", card, False), "q")
        self.assertIsNone(cli._instant_key("y", "", card, False))
        exit_view = ("[0] EXIT", [], "")
        self.assertEqual(cli._instant_key("y", "", exit_view, False), "y")
        self.assertEqual(cli._instant_key("n", "", exit_view, False), "n")
