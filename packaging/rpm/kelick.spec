# RPM spec for Fedora/RHEL (dnf/yum) and openSUSE (zypper).
# Build: rpmbuild -ba kelick.spec  (needs rpm-build, python3-devel)
# Repo layout to host (e.g. kelickhub.com.ng/packages/rpm/):
#   kelick-1.4.0-1.noarch.rpm
#   repodata/  (generated with: createrepo_c .)
# Users add kelick.repo (below) once, then: sudo dnf install kelick
#                      or openSUSE:       sudo zypper install kelick
Name:           kelick
Version:        1.4.0
Release:        1%{?dist}
Summary:        Obi Emeka (Kelick) bio, works, links and KELICK services in your terminal
License:        MIT
URL:            https://kelickhub.com.ng
Source0:        https://files.pythonhosted.org/packages/12/d4/439f3be16ffc7e8bfb4df68a7d22abc08af39fec4263e13f6451f91bf38c/kelick-1.4.0.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
Requires:       python3 >= 3.8

%description
Run `kelick` for bio, works, links, KELICK service prices and CVs.

%prep
%autosetup -n kelick-1.4.0

%build
%py3_build

%install
%py3_install

%files
%{_bindir}/kelick
%{python3_sitelib}/kelick/
%{python3_sitelib}/kelick-*.dist-info/

%changelog
* Mon Dec 28 2026 Obi Emeka <01kelick@gmail.com> - 1.4.0-1
- KELICK-OS v2 + backend hardening
