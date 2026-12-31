# Obi Emeka — Kelick

![Obi Emeka](assets/profile.jpg)

**AI/LLM agent specialist · Cybersecurity · Graphic design · Teacher**

I'm **Obi Emeka**, known online as **Kelick** (Kel). I'm based in Mushin, Lagos, Nigeria, and I build AI agents, secure systems, websites and teaching content. I run **KELICK**, my company, and **Kelick Tech Hub** ([kelickhub.com.ng](https://kelickhub.com.ng)), a free learning platform teaching C++, Linux and programming to beginners, with daily verified tech news.

## About me

- Computer Science graduate, Yaba College of Technology (YABATECH), Lagos
- AI/LLM agent specialist (2025–present) — I design, build and harden AI agents and automations
- Bug bounty hunter and freelance graphic designer since 2017
- Stock auditor (2024–present)
- Content creator teaching C++ and Linux in short daily videos
- Author of web novels, published on Selar and NovelSnack
- Musician releasing as Kelick

Full biography: [BIO.md](BIO.md) · My work: [WORKS.md](WORKS.md) · CVs: [cv/](cv/)

## Install `kelick` — no git clone

### Linux (bash) — Debian/Ubuntu

One-time source setup, then install by name:

```bash
curl -fsSL https://kelickhub.com.ng/packages/apt/kelick-archive-keyring.gpg | sudo tee /usr/share/keyrings/kelick-archive-keyring.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/kelick-archive-keyring.gpg] https://kelickhub.com.ng/packages/apt stable main" | sudo tee /etc/apt/sources.list.d/kelick.list
sudo apt update && sudo apt install kelick
```

### Linux (bash) — Fedora/RHEL (dnf) and openSUSE (zypper)

Package definition ready in [packaging/rpm/](packaging/rpm/); hosted RPM repo coming. Until then:

```bash
pip install kelick
kelick
```

### Linux (bash) — Arch (pacman/AUR)

Package definition ready in [packaging/arch/](packaging/arch/). Until the AUR package is published:

```bash
pip install kelick
kelick
```

### Linux (bash) — Alpine, Gentoo, Nix, Flatpak, Snap

Definitions ready in [packaging/](packaging/) (`alpine/`, `gentoo/`, `nix/`, `flatpak/`, `snap/`). Nix users can run it straight from GitHub once pushed:

```bash
nix run github:k3lick/kelick?dir=packaging/nix
```

Everywhere else with Python:

```bash
pip install kelick
kelick            # bio, works, links, prices
kelick prices     # KELICK service prices
kelick search shop  # search services/links/commands (also /term in menu)
kelick prices --json  # structured output for scripting
kelick check      # self-check data integrity
kelick doctor     # check + environment/metrics report (--json too)
```

Terminal options (environment variables):

- `NO_COLOR=1` — plain output, no colour (also honoured automatically
  when output is piped or `TERM=dumb`)
- `KELICK_NO_SPLASH=1` — skip the opening splash (pressing any key
  during the splash also skips it)
- `KELICK_REDUCED_MOTION=1` — no splash or animation
- `KELICK_NO_ANIMATION=1` — static dashboard

Exit codes: `0` ok · `1` no search match, data problem or a contact
link could not be opened · `2` bad command line. The `KELICK_*`
switches accept `0`/`false`/`no`/`off` as off (`NO_COLOR` follows
no-color.org: any value, even empty, disables colour).

JSON output (`--json`, schema_version 1): `kelick --json` /
`kelick info --json` returns `{schema_version, name, brand, version,
bio, prices_ngn: [{service, price}], payment_terms, works: [{name,
url, description}], links, contact: {<action>: {label, url?}}, cv}`.
WhatsApp has a label only — its URL/number is never printed.
Section commands (`kelick prices --json`) return
`{schema_version, <section>: ...}`; `kelick search <term> --json`
returns `[{kind, text}]` ranked best-first and exits 1 on no match;
`kelick check --json` returns `{schema_version, ok, version,
problems}`; `kelick doctor --json` adds python/platform/tty/env and
measured metrics (null = not available on this platform, never
fabricated).

### macOS

```bash
pip install kelick
kelick
```

Or with Homebrew:

```bash
brew tap k3lick/kelick
brew install kelick
```

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/k3lick/kelick/main/install.ps1 | iex
kelick
```

Or simply:

```powershell
pip install kelick
kelick
```

Or with Scoop:

```powershell
scoop bucket add kelick https://github.com/k3lick/scoop-kelick
scoop install kelick
```

Chocolatey and winget definitions are in [packaging/](packaging/) (`chocolatey/`, `winget/`), publishing pending.

### iOS

There is no system package install on iOS. Honest options:

- **Web (works now):** open [kelickhub.com.ng](https://kelickhub.com.ng) in Safari, Share → Add to Home Screen.
- **a-Shell / Pythonista (App Store):** inside the app run `pip install kelick`, then `kelick`.
- **Native app:** needs an Apple Developer account and App Store review — not published yet.

### Termux

One-time source setup, then install by name:

```bash
mkdir -p $PREFIX/etc/apt/sources.list.d
curl -fsSL https://kelickhub.com.ng/packages/termux/kelick-archive-keyring.gpg -o $PREFIX/etc/apt/trusted.gpg.d/kelick.gpg
echo "deb https://kelickhub.com.ng/packages/termux stable main" > $PREFIX/etc/apt/sources.list.d/kelick.list
pkg update && pkg install kelick
```

The same signed repositories are mirrored at [k3lick.github.io/kelick](https://k3lick.github.io/kelick/) as a fallback. Package sources and build scripts: [packaging/](packaging/).

Editions: [Python](python/) · [Java](java/Kelick.java) · [C#](csharp/Kelick.cs) · [Web + CSS](web/)

In the terminal, tap **[6] HIRE / CONTACT**, or type `W` (website), `S` (services), `H` (WhatsApp), `E` (email), `G` (GitHub), `Y` (YouTube), `I` (Instagram), `T` (TikTok) or `X`. Direct commands also work: `kelick website`, `kelick services`, `kelick whatsapp`, `kelick email`, `kelick github`, `kelick youtube`, `kelick instagram`, `kelick tiktok`, `kelick x`.

## What I do

**KELICK client services** — websites and automation for businesses, priced by type with a free estimator at [kelickhub.com.ng/services](https://kelickhub.com.ng/services):

| Service | From |
| --- | --- |
| Starter website | ₦75,000 |
| Business website | ₦150,000 |
| Catalogue / blog | ₦180,000 |
| School / clinic | ₦200,000 |
| Booking site | ₦250,000 |
| E-commerce | ₦300,000 |
| Custom build | ₦500,000 |
| Automation | ₦50,000 |
| Linux setup and support | ₦25,000 |

50% deposit, 50% before handover. [Chat on WhatsApp](https://wa.me/2348066048530?text=Hello%20Kelick%2C%20I%20need%20a%20website%20for%20my%20business.) · [Email KELICK](mailto:hello@kelickhub.com.ng?subject=Website%20for%20my%20business&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business.)

## Selected work

- **Kelick Tech Hub** — [kelickhub.com.ng](https://kelickhub.com.ng): free C++/Linux courses, 60 C++ project ideas, daily tech news, repo guides
- **PR Guardian** — an AI agent that reviews pull requests for security and safety issues
- **SentinAI Guardian** — a security guardrail tool for AI agents
- **Okavango** — contributor to the open-source six-country African KYC and payments toolkit (Nigeria team)
- **Agensi skill packs** — agent skills listed on [agensi.io/creators/k3lick](https://agensi.io/creators/k3lick)
- **Kelingua** — a translator app covering 305 languages
- **Forensic ML projects** — five honest baseline projects (image manipulation, bloodstain age, person re-identification, audio splicing, document tampering)
- **Play builds** — HussHuss Dab Tracker, Kelick Sign Interpreter (ASL fingerspelling), Kelick X-Ray Mirror

More detail in [WORKS.md](WORKS.md).

## Videos

- [KELICK services ad](videos/kelick-services-ad.mp4)
- [Linux `diff` teaching Reel](videos/linux-diff-teaching-reel.mp4)
- Daily teaching Shorts on YouTube: [@Kel_ick](https://www.youtube.com/@Kel_ick)

## Find me

- Website: [kelickhub.com.ng](https://kelickhub.com.ng)
- GitHub: [github.com/k3lick](https://github.com/k3lick)
- YouTube: [@Kel_ick](https://www.youtube.com/@Kel_ick)
- TikTok: [@kelickhub](https://www.tiktok.com/@kelickhub)
- Instagram: [@k3lick](https://www.instagram.com/k3lick)
- LinkedIn: [Obi Emeka](https://www.linkedin.com/in/obi-emeka-1031b12b0)
- X: [@obie22221](https://x.com/obie22221)
- Selar store: [selar.com/m/kelick](https://selar.com/m/kelick)
- Email: [hello@kelickhub.com.ng](mailto:hello@kelickhub.com.ng?subject=Website%20for%20my%20business&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business.)
- WhatsApp: [Chat on WhatsApp](https://wa.me/2348066048530?text=Hello%20Kelick%2C%20I%20need%20a%20website%20for%20my%20business.)

## CVs

- [AI and Automation](cv/Obi%20Emeka%20CV%20-%20AI%20and%20Automation.docx)
- [Cybersecurity](cv/Obi%20Emeka%20CV%20-%20Cybersecurity.docx)
- [Graphic Design and Video](cv/Obi%20Emeka%20CV%20-%20Graphic%20Design%20and%20Video.docx)
