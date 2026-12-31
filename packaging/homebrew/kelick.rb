# Homebrew formula for kelick — tap-ready.
# Publish route: create GitHub repo k3lick/homebrew-kelick, put this file
# at Formula/kelick.rb. Users then run:
#   brew tap k3lick/kelick && brew install kelick
# Official homebrew-core inclusion is separate and stricter (notability,
# stable tagged releases, audit --strict, no self-submission shortcuts);
# a personal tap needs no approval and no fee.
class Kelick < Formula
  include Language::Python::Virtualenv

  desc "Obi Emeka (Kelick) bio, works, links and KELICK services in your terminal"
  homepage "https://kelickhub.com.ng"
  url "https://files.pythonhosted.org/packages/12/d4/439f3be16ffc7e8bfb4df68a7d22abc08af39fec4263e13f6451f91bf38c/kelick-1.4.0.tar.gz"
  sha256 "a8301911903c2fabbb2de3af756c62a461431dd4b1260ecde6230b4702e1473e"
  license "MIT"

  depends_on "python@3.12"

  def install
    virtualenv_install_with_resources
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/kelick --version")
    assert_match "KELICK", shell_output("#{bin}/kelick prices")
  end
end
