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
  url "https://files.pythonhosted.org/packages/56/35/c2fe2a8e97af6b9f0faa14e4fd2c1845b5ecff565dac8d19fa6cdb5cabd4/kelick-1.3.0.tar.gz"
  sha256 "51af91db6e47a1651dda5a87aebd95221bdb7c9ccb6487e1f4e8da19f8e46e06"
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
