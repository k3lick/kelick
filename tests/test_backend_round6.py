"""Backend-deep round: actions/metrics/backend modules, doctor, env."""
import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))

from kelick import actions, backend, cli, data, metrics  # noqa: E402


class TestUrlFuzz(unittest.TestCase):
    BAD = [
        "https://user:pass@github.com/k3lick",      # embedded creds
        "https://github.com@evil.example/",          # host confusion
        "https://github.com:99999/x",                # port out of range
        "https://github.com:8443/x",                 # non-443 port
        "https://github.com./k3lick",                # trailing dot
        "https://sub.github.com/k3lick",             # subdomain
        "https://xn--gthub-3ya.com/",                # punycode lookalike
        "https://gіthub.com/",                       # IDN lookalike
        "http://github.com/k3lick",                  # plain http
        "file:///etc/passwd", "javascript:alert(1)",
        "data:text/html,x", "ftp://github.com/",
        "https://github.com\\@evil.example/",        # backslash
        "https://github.com/\x1b[31m",               # escape injection
        "https://github.com/\x7f",                   # DEL
        "https://github.com/a b",                    # space
        " https://github.com/",                      # leading space
        "", None, 42,
        "mailto:evil@example.com",
        "mailto:hello@kelickhub.com.ng?cc=evil@example.com",
        "mailto:hello@kelickhub.com.ng?bcc=evil@example.com",
        "mailto:hello@kelickhub.com.ng?to=evil@example.com",
        "mailto:hello@kelickhub.com.ng?subject=a&subject=b",
        "mailto:hello@kelickhub.com.ng#frag",
        "mailto:hello@kelickhub.com.ng,evil@example.com",
    ]

    def test_bad_urls_rejected(self):
        for url in self.BAD:
            with self.assertRaises(ValueError, msg=repr(url)):
                actions.validate_action_url(url)

    def test_good_urls_pass(self):
        for _name, (url, _label) in data.CONTACT_ACTIONS.items():
            self.assertEqual(actions.validate_action_url(url), url)
        self.assertEqual(
            actions.validate_action_url("https://github.com:443/k3lick"),
            "https://github.com:443/k3lick")


class TestOpenAction(unittest.TestCase):
    def test_unknown_action(self):
        with self.assertRaises(ValueError):
            actions.open_action("nope")

    def test_termux_opener_no_shell(self):
        seen = []
        ok = actions.open_action(
            "website", _spawn_fn=lambda argv: seen.append(argv) or True,
            _which=lambda n: "/usr/bin/" + n, _platform="linux",
            _environ={"TERMUX_VERSION": "1"})
        self.assertTrue(ok)
        self.assertEqual(seen, [["/usr/bin/termux-open-url",
                                 "https://kelickhub.com.ng"]])

    def test_windows_startfile(self):
        seen = []
        ok = actions.open_action(
            "github", _which=lambda n: None, _platform="win32",
            _environ={}, _startfile=seen.append)
        self.assertTrue(ok)
        self.assertEqual(seen, ["https://github.com/k3lick"])

    def test_windows_startfile_failure(self):
        def boom(_url):
            raise OSError("no handler")
        self.assertFalse(actions.open_action(
            "github", _which=lambda n: None, _platform="win32",
            _environ={}, _startfile=boom))

    def test_xdg_failure_propagates_false(self):
        self.assertFalse(actions.open_action(
            "x", _spawn_fn=lambda argv: False,
            _which=lambda n: "/usr/bin/xdg-open", _platform="linux",
            _environ={}))

    def test_webbrowser_fallback(self):
        seen = []
        ok = actions.open_action(
            "x", _which=lambda n: None, _platform="linux", _environ={},
            _webbrowser_open=lambda u: seen.append(u) or True)
        self.assertTrue(ok)
        self.assertEqual(seen, ["https://x.com/obie22221"])


class TestEnvFlag(unittest.TestCase):
    def test_falsey_values(self):
        for val in ("", "0", "false", "FALSE", "no", "off", " 0 "):
            self.assertFalse(backend.env_flag("X", {"X": val}), val)
        self.assertFalse(backend.env_flag("X", {}))

    def test_truthy_values(self):
        for val in ("1", "true", "yes", "on", "anything"):
            self.assertTrue(backend.env_flag("X", {"X": val}), val)


class TestSearchRanking(unittest.TestCase):
    def test_exact_beats_substring(self):
        hits = backend.search_results("prices")
        self.assertEqual(hits[0], ("command", "kelick prices"))

    def test_aliases(self):
        self.assertTrue(any("E-commerce" in t
                            for _k, t in backend.search_results("shop")))
        self.assertTrue(any("whatsapp" in t
                            for _k, t in backend.search_results("chat")))

    def test_no_number_leak(self):
        for term in ("whatsapp", "chat", "234", "806"):
            for _k, text in backend.search_results(term):
                self.assertNotRegex(text, r"\d{7,}")

    def test_empty_and_blank(self):
        self.assertEqual(backend.search_results(""), [])
        self.assertEqual(backend.search_results("   "), [])


class TestInfoJson(unittest.TestCase):
    def test_schema_and_sections(self):
        full = backend.info_dict()
        self.assertEqual(full["schema_version"], 1)
        self.assertNotIn("url", full["contact"]["whatsapp"])
        self.assertEqual(backend.info_dict("cv")["cv"]["tracks"][0],
                         "AI and Automation")
        self.assertIn("prices", backend.info_dict("prices"))  # back-compat key

    def test_unknown_section_raises(self):
        with self.assertRaises(ValueError):
            backend.info_dict("nope")


class TestValidate(unittest.TestCase):
    def test_bool_price_rejected(self):
        problems = backend.validate_data(
            prices=[data.Price("X", True)] + list(data.PRICES[1:]))
        self.assertTrue(any("bad price" in p for p in problems))

    def test_credential_link_rejected(self):
        links = dict(data.LINKS)
        links["GitHub"] = "https://user:pass@github.com/k3lick"
        problems = backend.validate_data(links=links)
        self.assertTrue(any("bad link host" in p for p in problems))


class TestMetrics(unittest.TestCase):
    def test_cpu_delta_and_reset(self):
        state = {}
        seq = iter(["cpu 100 0 100 800 0\n", "cpu 200 0 200 1600 0\n",
                    "cpu 10 0 10 80 0\n"])
        reader = lambda _p: next(seq)  # noqa: E731
        self.assertIsNone(metrics.cpu_percent(reader, state))
        self.assertAlmostEqual(metrics.cpu_percent(reader, state), 0.2)
        self.assertIsNone(metrics.cpu_percent(reader, state))  # reset

    def test_mem_malformed(self):
        self.assertEqual(metrics.mem_percent(lambda _p: "junk\n"),
                         (None, None))
        val, _t = metrics.mem_percent(
            lambda _p: "MemTotal: 1000 kB\nMemAvailable: 250 kB\n")
        self.assertAlmostEqual(val, 0.75)

    def test_net_counter_reset(self):
        state = {"net": (0.0, 10 ** 9, 10 ** 9)}
        up, rate = metrics.net_status(
            lambda p: "up" if p.endswith("operstate") else "100",
            state, glob_fn=lambda _p: ["/sys/class/net/wlan0"], now=10.0)
        self.assertEqual(up, ["wlan0"])
        self.assertIsNone(rate)

    def test_disk_and_uptime(self):
        frac, text = metrics.disk_percent(ROOT)
        self.assertTrue(0 <= frac <= 1)
        self.assertIn("/", text)
        self.assertEqual(metrics.uptime_seconds(lambda _p: "123.5 9\n"),
                         123.5)
        self.assertIsNone(metrics.uptime_seconds(
            mock.Mock(side_effect=OSError)))

    def test_battery_termux_cache(self):
        state = {}
        out = mock.Mock(stdout='{"percentage": 55, "status": "DISCHARGING"}')
        val, text = metrics.battery(
            mock.Mock(side_effect=OSError), state, glob_fn=lambda _p: [],
            which=lambda _n: "/bin/termux-battery-status",
            run=lambda *a, **k: out, now=100.0)
        self.assertEqual((val, text), (0.55, "55% DISC"))
        # cached within TTL: run must not be called again
        val2, _ = metrics.battery(
            mock.Mock(side_effect=OSError), state, glob_fn=lambda _p: [],
            which=lambda _n: "/bin/x",
            run=mock.Mock(side_effect=AssertionError), now=110.0)
        self.assertEqual(val2, 0.55)


class TestDoctorAndCli(unittest.TestCase):
    def run_cli(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(argv)
        return rc, buf.getvalue()

    def test_doctor_json(self):
        rc, out = self.run_cli(["doctor", "--json"])
        payload = json.loads(out)
        self.assertEqual(rc, 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["schema_version"], 1)
        self.assertIn("metrics", payload)
        self.assertNotRegex(out, r"wa\.me/\d")

    def test_doctor_text_and_quiet(self):
        rc, out = self.run_cli(["doctor"])
        self.assertEqual(rc, 0)
        self.assertIn("doctor", out)
        rc, out = self.run_cli(["doctor", "-q"])
        self.assertEqual((rc, out), (0, ""))

    def test_search_json_exit_codes(self):
        rc, out = self.run_cli(["search", "shop", "--json"])
        self.assertEqual(rc, 0)
        self.assertTrue(json.loads(out))
        rc, out = self.run_cli(["search", "zzzqq", "--json"])
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(out), [])

    def test_check_json_schema(self):
        rc, out = self.run_cli(["check", "--json"])
        self.assertEqual(json.loads(out)["schema_version"], 1)
        self.assertEqual(rc, 0)

    def test_cv_json(self):
        rc, out = self.run_cli(["cv", "--json"])
        self.assertEqual(rc, 0)
        self.assertIn("cv", json.loads(out))

    def test_entrypoint_broken_pipe(self):
        with mock.patch.object(cli, "main", side_effect=BrokenPipeError):
            self.assertEqual(cli.entrypoint(), 0)

    def test_entrypoint_keyboard_interrupt(self):
        with mock.patch.object(cli, "main", side_effect=KeyboardInterrupt):
            self.assertEqual(cli.entrypoint(), 130)


class TestPackagingParity(unittest.TestCase):
    def read(self, rel):
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            return fh.read()

    def test_entry_point_is_entrypoint(self):
        self.assertIn('kelick = "kelick.cli:entrypoint"',
                      self.read("python/pyproject.toml"))

    def test_java_csharp_doctor(self):
        self.assertIn("doctor", self.read("java/Kelick.java"))
        self.assertIn("doctor", self.read("csharp/Kelick.cs"))

    def test_deb_builds_copy_all_modules(self):
        for rel in ("packaging/build-deb.sh",
                    "packaging/build-termux-deb.sh"):
            self.assertIn("cp python/kelick/*.py", self.read(rel), rel)

    def test_typed_data(self):
        self.assertEqual(data.PRICES[0].service, "Starter website")
        self.assertEqual(data.WORKS[0].name, "Kelick Tech Hub")
        self.assertEqual(data.CONTACT_ACTIONS["email"].label,
                         "hello@kelickhub.com.ng")


if __name__ == "__main__":
    unittest.main()
