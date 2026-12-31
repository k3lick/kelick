# Blood experiment (optional, not in any install path)

`kelick-info/` is a small experimental [Blood](https://github.com/anomalyco/blood)
program mirroring a slice of `kelick prices` / `kelick contact`.
It is **not** built, shipped or required by any kelick install route
(PyPI, apt, Termux, Homebrew, Scoop, install.sh/ps1). The Python
terminal remains the product.

## Verdict (checked 31 Dec 2026)

- Blood is real (anomalyco/blood) and the toolchain installed and ran
  here: **blood 0.0.28**, Linux x86-64, glibc 2.39, Clang 23,
  `BLOOD_CPU=generic`. Syntax was verified against `blood guide` and
  the toolchain's bundled examples, not guessed.
- Verified in a scratch copy of `kelick-info/`:
  `blood test` (1 passed), `blood run` (prints prices/contact),
  `blood check` (ok), `blood lint` (0 findings).
- Why it stays experimental: upstream's own warning says Blood is
  **early pre-alpha, will change a lot, with no backward
  compatibility before 1.0**, the ownership checker has known gaps,
  and its crypto/TLS are unaudited and not for production. Releases
  are frequent (0.0.19 → 0.0.28 within days), so syntax/commands can
  move under us. Platform needs are also narrower than Python's:
  macOS 15+ Apple Silicon, Linux x86-64/arm64 with Clang 16+ and a
  Haswell/Zen-class (or Graviton2/Pi 5) CPU, Windows experimental.
  That excludes many Termux/Android and older-PC users kelick serves.
- Revisit when Blood reaches a stable 1.0 (or at least a pinned,
  backward-compatible release) — then a native `kelick` binary could
  be offered as an extra download, still not a core dependency.

## Try it yourself (optional)

Install Blood first, then run the example. Labelled per platform:

### Linux (bash)

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
cd blood/kelick-info
blood test
blood run
```

### macOS (bash/zsh, Apple Silicon, macOS 15+)

```bash
xcode-select --install
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
cd blood/kelick-info
blood test
blood run
```

### Windows (PowerShell, experimental upstream)

Blood's Windows support is experimental; follow the Windows guide in
the upstream README (github.com/anomalyco/blood), then:

```powershell
cd blood\kelick-info
blood test
blood run
```

Prices/contact data mirror `python/kelick/data.py`. The WhatsApp
number is not in the Blood source — it shows "Chat on WhatsApp",
the same rule as the terminal.
