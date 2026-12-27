"""kelick command line: bio, works, links, prices, cv."""
import argparse, sys
from .data import BIO, WORKS, LINKS, PRICES
from . import __version__

def main(argv=None):
    p = argparse.ArgumentParser(prog="kelick", description="Obi Emeka (Kelick) — bio, works, links and services.")
    p.add_argument("--version", action="version", version=f"kelick {__version__}")
    sub = p.add_subparsers(dest="cmd")
    for name in ("bio", "works", "links", "prices", "cv", "all"):
        sub.add_parser(name)
    args = p.parse_args(argv)
    cmd = args.cmd or "all"
    if cmd in ("bio", "all"):
        print(BIO + "\n")
    if cmd in ("works", "all"):
        print("Works:")
        for name, url, desc in WORKS:
            print(f"  {name} — {desc}\n    {url}")
        print()
    if cmd in ("links", "all"):
        print("Links:")
        for k, v in LINKS.items():
            print(f"  {k}: {v}")
        print()
    if cmd in ("prices", "all"):
        print("KELICK services (50% deposit, 50% before handover):")
        for name, price in PRICES:
            print(f"  {name}: \u20a6{price:,}")
        print("  Estimator: https://kelickhub.com.ng/services")
    if cmd == "cv":
        print("CVs: https://github.com/k3lick/kelick/tree/main/cv")
        print("  AI and Automation / Cybersecurity / Graphic Design and Video")
    return 0

if __name__ == "__main__":
    sys.exit(main())
