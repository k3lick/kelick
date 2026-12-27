# Packaging

`kelick` is one small Python program packaged four ways, plus Java, C# and CSS editions of the same profile.

## Install today

```bash
pip install kelick        # once published to PyPI
kelick
```

One-line installer (Linux and Termux, no git clone):

```bash
curl -fsSL https://raw.githubusercontent.com/k3lick/kelick/main/install.sh | sh
```

## Debian / Ubuntu (.deb)

Build:

```bash
packaging/build-deb.sh
sudo apt install ./kelick_1.0.0_all.deb
kelick
```

For a plain `sudo apt install kelick` with no file, the .deb must be hosted in an
APT repository that the user adds once, or accepted into Debian/Ubuntu. This repo
ships the package; hosting the APT repo is the next step.

## Termux (.deb)

```bash
packaging/build-termux-deb.sh
pkg install ./kelick_1.0.0_all.deb
kelick
```

For a plain `pkg install kelick`, the package must be in a Termux repository the
user adds once, or accepted into termux-packages.

## Editions

- `python/` — the installable `kelick` command (PyPI + .deb source)
- `java/Kelick.java` — `javac Kelick.java && java Kelick`
- `csharp/Kelick.cs` — .NET console edition
- `web/` — HTML + CSS profile card
