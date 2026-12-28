# Gentoo ebuild. Overlay route (free): put at
# app-misc/kelick/kelick-1.3.0.ebuild in a GitHub overlay repo,
# users: eselect repository add kelick git <url>; emerge kelick
# Official Gentoo tree inclusion = bug + review, slow.
EAPI=8
PYTHON_COMPAT=( python3_{10..13} )
DISTUTILS_USE_PEP517=setuptools
inherit distutils-r1 pypi

DESCRIPTION="Obi Emeka (Kelick) bio, works, links and KELICK services in your terminal"
HOMEPAGE="https://kelickhub.com.ng"
LICENSE="MIT"
SLOT="0"
KEYWORDS="~amd64 ~arm64"
