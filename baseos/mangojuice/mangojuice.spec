Name:           mangojuice
Version:        1.0.1
Release:        1%{?dist}
Summary:        Graphical UI to manage Mangohud settings
Group:          Graphics/Utilities
License:        GPL-3.0-or-later
URL:            https://github.com/radiolamp/mangojuice
Source0:        %{URL}/archive/refs/tags/%{version}.tar.gz

ExcludeArch:    %{ix86}

BuildRequires:  meson
BuildRequires:  cmake
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(libadwaita-1)
BuildRequires:  pkgconfig(gee-0.8)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(vapigen)

Requires:  mangohud
Requires:  vulkan-tools
Requires:  gtk4

%description
This program will be a convenient alternative to Goverlay for setting up Mangohud.

%prep
%autosetup -n %{name}-%{version}

%conf
%meson

%build
%meson_build

%install
%meson_install

%find_lang %{name}

%files -f %{name}.lang
%doc README.md
%lang(ru) %doc README.ru.md
%license LICENSE
%{_bindir}/mangojuice
%{_datadir}/applications/io.github.radiolamp.mangojuice.desktop
%{_iconsdir}/hicolor/scalable/apps/io.github.radiolamp.mangojuice*
%{_metainfodir}/io.github.radiolamp.mangojuice.metainfo.xml

%changelog
* Wed Dec 30 2026 LionHeartP <LionHeartP@proton.me> - 1.0.1-1
- Update to 1.0.1

* Thu Sep 17 2026 Owen Zimmerman <owen@fyralabs.com> - 1.0.0-2
- Install license and READMEs
- use %%conf and %%find_lang
- update path macros
- update license identifier

* Mon Sep 14 2026 LionHeartP <LionHeartP@proton.me> - 1.0.0-1
- Update to 1.0.0

* Sun Apr 05 2026 LionHeartP <LionHeartP@proton.me> - 0.9.0-1
- Update to 0.9.0

* Sun Dec 21 2025 LionHeartP <LionHeartP@proton.me> - 0.8.9-1
- Update to 0.8.9

* Thu Sep 25 2025 LionHeartP <LionHeartP@proton.me> - 0.8.8-1
- Update to 0.8.8

* Sun Aug 31 2025 LionHeartP <LionHeartP@proton.me> - 0.8.7-1
- Update to 0.8.7

* Thu Jul 24 2025 LionHeartP <LionHeartP@proton.me> - 0.8.6-1
- Update to 0.8.6

* Tue May 27 2025 LionHeartP <LionHeartP@proton.me> - 0.8.5-1
- Update to 0.8.5
- Add new files for pt_BR
