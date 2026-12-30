# KELICK terminal contact actions — preview (not published)

Built locally 30 Dec 2026. Version stays 1.3.0 until Kel approves publishing.

## What a visitor can tap/type
- Dashboard menu: [6] HIRE / CONTACT
- W = website https://kelickhub.com.ng
- S = services https://kelickhub.com.ng/services
- H = WhatsApp (number hidden in display text) with "Hello Kelick, I need a website for my business." prefilled
- E = email obie22221@gmail.com with subject/body prefilled
- G = GitHub https://github.com/k3lick
- Y = YouTube https://www.youtube.com/@Kel_ick
- I = Instagram https://www.instagram.com/k3lick
- T = TikTok https://www.tiktok.com/@kelickhub
- X = https://x.com/obie22221
- Direct commands: kelick website | services | whatsapp | email | github | youtube | contact

## Clickable links (OSC 8 in Termux/modern terminals)
Website, services, WhatsApp and email are clickable in the banner/contact,
bio, links and prices screens. README, web page, Java and C# editions carry
the same WhatsApp/email links.

## Verification
- 15/15 unit tests pass (contact actions, mailto OSC 8, open commands mocked,
  menu consistency, cross-language parity).
- Phone (46x52), tablet (80x40) and laptop (120x42) dashboard frames rendered
  with no width overflow; previews in contact-actions-*.txt.
- Not yet published: no version bump, no PyPI/apt/GitHub release.

## Release status 30 Dec 2026 ~14:33 WAT (partial)
- Version bumped 1.3.1; tests 15/15; both .debs built.
- Signed APT + Termux repos regenerated and DEPLOYED live:
  https://kelickhub.com.ng/packages (200), apt + termux Packages show 1.3.1.
- GitHub upload BLOCKED: MCP push_files 403 "Resource not accessible by
  integration"; mirror-push credential 401 (expired). Needs live-browser
  upload as k3lick (bundle: preview/kelick-1.3.1-upload.zip, 14 files),
  then run publish.yml workflow_dispatch for PyPI, then Homebrew/Scoop hashes.
- Phone SSH unreachable ("Connection closed by UNKNOWN port 65535");
  Kel command: apt update && apt install kelick
