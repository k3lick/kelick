"""Frontend/robustness tests added with the 1.4.0.dev0 candidate.
Run: python3 -m unittest discover -s tests -v   (from repo root)
"""
import io
import os
import shutil
import sys
import unittest
from collections import namedtuple
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from kelick import cli, data  # noqa: E402

Size = namedtuple("Size", ["columns", "lines"])


def at_size(cols, rows, fn):
    old = shutil.get_terminal_size
    shutil.get_terminal_size = lambda fallback=(64, 24): Size(cols, rows)
    try:
        return fn()
    finally:
        shutil.get_terminal_size = old


class WidthTests(unittest.TestCase):
    def test_card_never_wider_than_terminal(self):
        for cols in (24, 30, 34, 40, 50, 64, 100):
            out = io.StringIO()
            with redirect_stdout(out):
                at_size(cols, 24, lambda: (cli.banner(),
                                           [cli.show(c) for c in
                                            ("bio", "works", "prices",
                                             "links", "contact", "help")]))
            for line in out.getvalue().splitlines():
                self.assertLessEqual(cli.visible_len(line), cols,
                                     f"{cols} cols: {line!r}")

    def test_visible_len_wide_and_combining(self):
        self.assertEqual(cli.visible_len("abc"), 3)
        self.assertEqual(cli.visible_len("中文"), 4)
        self.assertEqual(cli.visible_len("é"), 1)
        self.assertEqual(cli.visible_len("\033[31mred\033[0m"), 3)

    def test_dashboard_frame_fits_and_shows_menu(self):
        for cols, rows in ((40, 24), (44, 52), (80, 24), (80, 40),
                           (120, 24), (120, 40), (36, 22)):
            lines, n = at_size(
                cols, rows,
                lambda: cli._dashboard_frame(None, 0.0, "  prompt › "))
            self.assertEqual(n, rows)
            plain = "\n".join(cli.strip_ansi(ln) for ln in lines)
            for label in ("ABOUT", "PRICES", "CONTACT", "EXIT"):
                self.assertIn(label, plain, f"{cols}x{rows} missing {label}")
            for line in lines[:-1]:  # last line is the prompt
                self.assertLessEqual(cli.visible_len(line), cols,
                                     f"{cols}x{rows}: {line!r}")

    def test_card_matches_dashboard_design(self):
        # Kel 31 Dec 2026: cards use the dashboard panel language —
        # angular thin border, title in top border, near-black body;
        # no double gold border / maroon fill / blocky banner logo.
        old = cli.COLOUR
        cli.COLOUR = True
        out = io.StringIO()
        try:
            with redirect_stdout(out):
                at_size(40, 40, lambda: (cli.banner(), cli.show("contact"),
                                         cli.show("prices")))
        finally:
            cli.COLOUR = old
        text = out.getvalue()
        plain = cli.strip_ansi(text)
        self.assertIn("╱─ KELICK // MAIN ", plain)
        self.assertIn("╱─ [6] HIRE / CONTACT ", plain)
        self.assertIn("╱─ [3] SERVICE PRICES ", plain)
        self.assertIn("48;2;18;7;7", text)       # dashboard panel body
        self.assertNotIn("48;5;52", text)        # old maroon fill
        self.assertNotIn("╔", plain)             # old double border
        self.assertNotIn("██", plain)            # old blocky logo
        self.assertNotIn("2348066048530", plain)

    def test_no_colour_render_has_no_escapes(self):
        old = cli.COLOUR
        cli.COLOUR = False
        try:
            lines = cli._render_lines(cli._grid(20, 3), "prompt")
        finally:
            cli.COLOUR = old
        self.assertNotIn("\033", "\n".join(lines))


class SafetyTests(unittest.TestCase):
    def test_whatsapp_number_never_printed(self):
        old = cli.open_action
        cli.open_action = lambda name: True
        out = io.StringIO()
        try:
            with redirect_stdout(out):
                rc = cli.main(["whatsapp"])
        finally:
            cli.open_action = old
        self.assertEqual(rc, 0)
        self.assertNotIn("2348066048530", out.getvalue())
        self.assertIn("Chat on WhatsApp", out.getvalue())

    def test_open_action_allowlist(self):
        for bad in ("file:///etc/passwd", "https://evil.example/x",
                    "http://kelickhub.com.ng", "javascript:alert(1)",
                    "https://kelickhub.com.ng/\x1b[31m",
                    "mailto:someone-else@example.com"):
            with self.assertRaises(ValueError, msg=bad):
                cli._validate_action_url(bad)
        for _name, (url, _label) in data.CONTACT_ACTIONS.items():
            self.assertEqual(cli._validate_action_url(url), url)
        with self.assertRaises(ValueError):
            cli.open_action("nope")

    def test_battery_text_no_stray_quotes(self):
        self.assertEqual(cli._battery_text(85, ""), "85%")
        self.assertEqual(cli._battery_text(85, "Charging"), "85% Char")

    def test_cpu_malformed_proc_stat(self):
        old = cli._read_text
        cli._read_text = lambda path: "cpu 1 2\n"
        try:
            self.assertIsNone(cli._cpu_percent())
        finally:
            cli._read_text = old

    def test_help_command(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["help"])
        self.assertEqual(rc, 0)
        self.assertIn("whatsapp", out.getvalue())

    def test_terminal_panel_prices_from_data(self):
        grid = cli._grid(60, 8)
        cli._terminal_put(grid, 0, 0, 60, 0.0)
        plain = "\n".join("".join(cell[0] for cell in row) for row in grid)
        self.assertIn("₦75,000", plain)
        self.assertIn("₦300,000", plain)


if __name__ == "__main__":
    unittest.main()
