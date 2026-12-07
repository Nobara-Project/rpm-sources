%global 	SHA256SUM0 cbc7ab2235d60ccc32aa17680aeb98ebba27a59519eb464b78b3237931a1be0f
%define         appid com.vysp3r.ProtonPlus

Name:           protonplus
Version:        0.6.10
Release:        1%{?dist}
Summary:        Simple and powerful manager for Wine, Proton, DXVK and VKD3D

ExclusiveArch:  x86_64 aarch64
License:        GPL-3.0-or-later
URL:            https://github.com/vysp3r/ProtonPlus
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  desktop-file-utils
BuildRequires:  fdupes
BuildRequires:  gcc
BuildRequires:  gettext
BuildRequires:  git-core
BuildRequires:  libappstream-glib
BuildRequires:  meson >= 1.0.0
BuildRequires:  ninja-build
BuildRequires:  vala
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5.0
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(sdl3) >= 3.2.0
BuildRequires:  pkgconfig(sqlite3)
BuildRequires:  pkgconfig(yaml-0.1)

# Need for TLS support
Requires:       glib-networking

Obsoletes:  	protonup-qt
Obsoletes:	protonplus-next

%description
ProtonPlus is a simple and powerful manager for:
 - Wine
 - Proton
 - DXVK
 - VKD3D
 - Several other runners

Supports Steam, Lutris, Heroic and Bottles.

%prep
echo "%SHA256SUM0 %{SOURCE0}" | sha256sum -c -
%autosetup -n ProtonPlus-%{version}

%build
%meson
%meson_build

%install
%meson_install
%find_lang %{appid}
# create symlinks for icons
# fix rpmlint W: files-duplicate
%fdupes -s %{buildroot}%{_datadir}/icons/hicolor

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{appid}.desktop
appstream-util validate-relax --nonet \
    %{buildroot}%{_datadir}/metainfo/%{appid}.metainfo.xml

%files -f %{appid}.lang
%license LICENSE.md
%doc README.md CONTRIBUTING.md CODE_OF_CONDUCT.md SECURITY.md
%{_bindir}/protonplus
%{_datadir}/metainfo/%{appid}.metainfo.xml
%{_datadir}/applications/%{appid}.desktop
%{_datadir}/glib-2.0/schemas/%{appid}.gschema.xml
%{_datadir}/icons/hicolor/*/apps/%{appid}.*


%changelog
* Sun Dec 06 2026 LionHeartP <LionHeartP@proton.me> - 0.6.10-1
- new upstream version v0.6.10

* Sat Nov 28 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.9-1
- new upstream version v0.6.9

* Wed Jun 24 2026 LionHeartP <LionHeartP@proton.me> - 0.5.21-1
- new upstream version v0.5.21

* Sat Apr 18 2026 LionHeartP <LionHeartP@proton.me> - 0.5.20-1
- new upstream version v0.5.20

* Mon Mar 09 2026 Radical <radical@radical.fun> - 0.5.17-2
- Change ExclusiveArch to allow building for aarch64

* Sun Feb 22 2026 LionHeartP <LionHeartP@proton.me> - 0.5.17-1
- new upstream version v0.5.17

* Fri Jan 02 2026 LionHeartP <LionHeartP@proton.me> - 0.5.15-1
- new upstream version v0.5.15

* Thu Dec 11 2025 LionHeartP <LionHeartP@proton.me> - 0.5.14-1
- new upstream version v0.5.14

* Wed Oct 08 2025 LionHeartP <LionHeartP@proton.me> - 0.5.13-1
- new upstream version v0.5.13

* Sat Jul 26 2025 LionHeartP <LionHeartP@proton.me> - 0.5.12-1
- new upstream version v0.5.12

* Thu Jul 24 2025 LionHeartP <LionHeartP@proton.me> - 0.5.11-1
- new upstream version v0.5.11

* Wed Jul 16 2025 LionHeartP <LionHeartP@proton.me> - 0.5.10-1
- new upstream version v0.5.10

* Fri Jul 04 2025 LionHeartP <LionHeartP@proton.me> - 0.5.8-1
- new upstream version v0.5.8
- rename to protonplus and obsolete protonplus-next to match upstream

* Sat Jun 28 2025 LionHeartP <LionHeartP@proton.me> - 0.5.6-1
- new upstream version v0.5.6

* Wed Jun 11 2025 LionHeartP <LionHeartP@proton.me> - 0.5.2-1
- new upstream version v0.5.2
- refactor .spec file

* Mon Apr 14 2025 LionHeartP <LionHeartP@proton.me> - 0.4.27-1
- new upstream version v0.4.27

* Mon May 27 2024 Wesley Gimenes <wehagy@proton.me> - 0.4.10-1
- new upstream version v0.4.10

* Wed Apr 10 2024 Wesley Gimenes <wehagy@proton.me> - 0.4.9-2
- build: rebuild for fedora 40 release

* Sun Dec 17 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.9-1
- new upstream version v0.4.9

* Sun Dec 17 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.8-1
- new upstream version v0.4.8

* Sun Dec 17 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.7.2-1
- style: fixed indentation
- new upstream version v0.4.7-2

* Sun Dec 17 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.7.1-1
- fix: change upstream version dash to dot
- fix: %%autosetup use upstream versioning
- new upstream version v0.4.7-1

* Sat Dec 16 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.7-1
- tighten dependencies
- removed unused files to accomodate new version
- new upstream version v0.4.7

* Sat Dec 16 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.6-3
- fix: incorrect day of week in changelog

* Thu Nov 09 2023 Wesley Gimenes <wehagy+github@gmail.com> - 0.4.6-3
- rebuild for fedora 39 release
- rename global variable project to owner
- add license to source of the specfile
- add SPDX license header

* Tue Sep 05 2023 Wesley H. Gimenes <wehagy+github@gmail.com> - 0.4.6-2
- rebuild v0.4.6-2 because of the file below
- fix: rename prontonplus-next.rpmlintrc to protonplus.rpmlintrc
- fix: change %%define to %%global
- fix: macros in changelog
- changed legacy license format to SPDX
- fix: W: dangerous-command-in-%%postun rm
- fix: W: dangerous-command-in-%%post ln
- fix: general improvements
- fix: E: standard-dir-owned-by-package
- fix: W: file-not-in-%%lang
- fix: W: no-manual-page-for-binary 
- fix: W: files-duplicate

* Mon Sep 04 2023 Wesley H. Gimenes <wehagy+github@gmail.com> - 0.4.6-2
- fix: use-of-RPM_SOURCE_DIR 

* Mon Sep 04 2023 Wesley H. Gimenes <wehagy+github@gmail.com> - 0.4.6-1
- First Release
