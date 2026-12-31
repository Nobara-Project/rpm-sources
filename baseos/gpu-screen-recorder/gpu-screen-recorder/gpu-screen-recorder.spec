Name:           gpu-screen-recorder
Version:        6.2.5
Release:        1%{dist}
Summary:        A shadowplay-like screen recorder for Linux. The fastest screen recorder for Linux.

License:        GPL-3.0-or-later

URL:            https://git.dec05eba.com/%{name}/about

Source:         https://dec05eba.com/snapshot/%{name}.git.%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  (gcc-g++ or gcc-c++)
BuildRequires:  pkgconfig(libva)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libva-drm)
BuildRequires:  vulkan-headers
BuildRequires:  pkgconfig(libcap)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  (ffmpeg-free-devel or ffmpeg-devel) 
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  meson
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(libspa-0.2)
BuildRequires:  pkgconfig(libglvnd)
BuildRequires:  pkgconfig(vulkan)
Requires(post): libcap


%description
Shadowplay like screen recorder for Linux. It is the fastest screen recorder for Linux.


%prep
%autosetup -c -p1

%build
%meson -Dcapabilities=false
%meson_build


%install
%meson_install

%check
%meson_test

%post
setcap cap_sys_admin+ep %{_bindir}/gsr-kms-server

%files
%license LICENSE
%license %{_datadir}/licenses/%{name}/LICENSE-*
%doc README.md
%{_bindir}/%{name}
%{_bindir}/gsr-cli
%{_bindir}/gsr-kms-server
%{_datadir}/%{name}/scripts/*.sh
%{_includedir}/gsr/plugin.h
%{_prefix}/lib/systemd/user/%{name}.service
%{_prefix}/lib/modprobe.d/gsr-nvidia.conf
%{_mandir}/man1/%{name}.1*
%{_mandir}/man1/gsr-cli.1*
%{_mandir}/man1/gsr-kms-server.1*

%changelog
* Thu Dec 31 2026 LionHeartP <LionHeartP@proton.me> - 6.2.5-1
- Update to 6.2.5

* Tue Dec 22 2026 LionHeartP <LionHeartP@proton.me> - 6.2.4-1
- Update to 6.2.4

* Fri Dec 11 2026 LionHeartP <LionHeartP@proton.me> - 6.2.3-1
- Update to 6.2.3

* Tue Dec 01 2026 LionHeartP <LionHeartP@proton.me> - 6.2.1-1
- Update to 6.2.1

* Sat Nov 28 2026 LionHeartP <LionHeartP@proton.me> - 6.2.0-1
- Update to 6.2.0

* Tue Nov 03 2026 LionHeartP <LionHeartP@proton.me> - 6.1.7-1
- Update to 6.1.7

* Wed Oct 28 2026 LionHeartP <LionHeartP@proton.me> - 6.1.6-1
- Update to 6.1.6

* Wed Oct 21 2026 LionHeartP <LionHeartP@proton.me> - 6.1.5-1
- Update to 6.1.5

* Mon Oct 12 2026 LionHeartP <LionHeartP@proton.me> - 6.1.4-1
- Update to 6.1.4

* Wed Sep 23 2026 LionHeartP <LionHeartP@proton.me> - 6.1.3-1
- Update to 6.1.3

* Sat Sep 12 2026 LionHeartP <LionHeartP@proton.me> - 6.1.2-1
- Update to 6.1.2

* Tue Sep 08 2026 LionHeartP <LionHeartP@proton.me> - 6.1.1-1
- Update to 6.1.1

* Tue Sep 01 2026 LionHeartP <LionHeartP@proton.me> - 6.1.0-1
- Update to 6.1.0

* Sat Aug 29 2026 LionHeartP <LionHeartP@proton.me> - 6.0.2-1
- Update to 6.0.2

* Sat Aug 22 2026 LionHeartP <LionHeartP@proton.me> - 6.0.1-1
- Update to 6.0.1

* Sun Aug 09 2026 LionHeartP <LionHeartP@proton.me> - 6.0.0-1
- Update to 6.0.0

* Sun Jul 26 2026 LionHeartP <LionHeartP@proton.me> - 5.15.3-1
- Update to 5.15.3

* Thu Jul 23 2026 LionHeartP <LionHeartP@proton.me> - 5.15.2-1
- Update to 5.15.2

* Thu Jul 16 2026 LionHeartP <LionHeartP@proton.me> - 5.15.1-1
- Update to 5.15.1

* Sat Jul 04 2026 LionHeartP <LionHeartP@proton.me> - 5.14.1-1
- Update to 5.14.1

* Fri Jul 03 2026 LionHeartP <LionHeartP@proton.me> - 5.14.0-1
- Update to 5.14.0

* Tue Jun 02 2026 LionHeartP <LionHeartP@proton.me> - 5.13.9-1
- Update to 5.13.9

* Sun May 17 2026 LionHeartP <LionHeartP@proton.me> - 5.13.8-1
- Update to 5.13.8

* Sat May 16 2026 LionHeartP <LionHeartP@proton.me> - 5.13.7-1
- Update to 5.13.7

* Tue May 12 2026 LionHeartP <LionHeartP@proton.me> - 5.13.6-1
- Update to 5.13.6

* Thu Apr 23 2026 LionHeartP <LionHeartP@proton.me> - 5.13.3-1
- Update to 5.13.3

* Sun Apr 19 2026 LionHeartP <LionHeartP@proton.me> - 5.13.1-1
- Update to 5.13.1

* Fri Apr 17 2026 LionHeartP <LionHeartP@proton.me> - 5.13.0-1
- Update to 5.13.0

* Mon Mar 02 2026 LionHeartP <LionHeartP@proton.me> - 5.12.5-1
- Update to 5.12.5

* Thu Feb 12 2026 LionHeartP <LionHeartP@proton.me> - 5.12.4-1
- Update to 5.12.4

* Wed Jan 28 2026 LionHeartP <LionHeartP@proton.me> - 5.12.3-1
- Update to 5.12.3

* Fri Jan 23 2026 LionHeartP <LionHeartP@proton.me> - 5.12.2-1
- Update to 5.12.2

* Wed Jan 21 2026 LionHeartP <LionHeartP@proton.me> - 5.12.1-1
- Update to 5.12.1

* Sun Jan 18 2026 LionHeartP <LionHeartP@proton.me> - 5.12.0-1
- Update to 5.12.0

* Fri Jan 09 2026 LionHeartP <LionHeartP@proton.me> - 5.11.5-1
- Update to 5.11.5

* Sat Dec 27 2025 LionHeartP <LionHeartP@proton.me> - 5.11.2-1
- Update to 5.11.2

* Thu Dec 25 2025 LionHeartP <LionHeartP@proton.me> - 5.11.1-1
- Update to 5.11.1

* Mon Dec 08 2025 LionHeartP <LionHeartP@proton.me> - 5.10.2-1
- Update to 5.10.2

* Fri Dec 05 2025 LionHeartP <LionHeartP@proton.me> - 5.9.4-1
- Update to 5.9.4

* Wed Nov 26 2025 LionHeartP <LionHeartP@proton.me> - 5.9.3-1
- Update to 5.9.3

* Sun Nov 23 2025 LionHeartP <LionHeartP@proton.me> - 5.9.2-1
- Update to 5.9.2

* Fri Nov 21 2025 LionHeartP <LionHeartP@proton.me> - 5.9.1-1
- Update to 5.9.1

* Sat Nov 15 2025 LionHeartP <LionHeartP@proton.me> - 5.8.2-1
- Update to 5.8.2

* Mon Nov 03 2025 LionHeartP <LionHeartP@proton.me> - 5.8.1-1
- Update to 5.8.1

* Mon Oct 06 2025 LionHeartP <LionHeartP@proton.me> - 5.8.0-1
- Update to 5.8.0

* Wed Oct 01 2025 LionHeartP <LionHeartP@proton.me> - 5.7.4-1
- Update to 5.7.4

* Sun Sep 28 2025 LionHeartP <LionHeartP@proton.me> - 5.7.3-1
- Update to 5.7.3

* Wed Sep 24 2025 LionHeartP <LionHeartP@proton.me> - 5.7.2-1
- Update to 5.7.2

* Sun Sep 21 2025 LionHeartP <LionHeartP@proton.me> - 5.7.0-1
- Update to 5.7.0

* Sat Sep 13 2025 LionHeartP <LionHeartP@proton.me> - 5.6.8-1
- Update to 5.6.8

* Sun Sep 07 2025 LionHeartP <LionHeartP@proton.me> - 5.6.7-1
- Update to 5.6.7

* Mon Aug 25 2025 LionHeartP <LionHeartP@proton.me> - 5.6.6-1
- Update to 5.6.6

* Sat Aug 09 2025 LionHeartP <LionHeartP@proton.me> - 5.6.5-1
- Update to 5.6.5

* Fri Aug 01 2025 LionHeartP <LionHeartP@proton.me> - 5.6.4-1
- Update to 5.6.4

* Mon Jul 21 2025 LionHeartP <LionHeartP@proton.me> - 5.6.3-1
- Update to 5.6.3

* Mon Jun 30 2025 LionHeartP <LionHeartP@proton.me> - 5.6.1-1
- Update to 5.6.1

* Sat Jun 28 2025 LionHeartP <LionHeartP@proton.me> - 5.6.0-1
- Update to 5.6.0

* Mon Jun 23 2025 LionHeartP <LionHeartP@proton.me> - 5.5.10-1
- Update to 5.5.10

* Thu Jun 12 2025 LionHeartP <LionHeartP@proton.me> - 5.5.9-1
- Update to 5.5.9

* Tue Jun 10 2025 LionHeartP <LionHeartP@proton.me> - 5.5.8-1
- Update to 5.5.8

* Sat Jun 7 2025 LionHeartP <LionHeartP@proton.me> - 5.5.7-1
- Update to 5.5.7

* Sat Jun 7 2025 LionHeartP <LionHeartP@proton.me> - 5.5.6-1
- Update to 5.5.6
- Switch to versioned source instead of snapshots
- Remove cap_sys_nice as per upstream change

* Wed Jun 4 2025 LionHeartP <LionHeartP@proton.me> - 5.5.5-1
- Update to 5.5.5
- Remove Epoch in preparation to ship for Nobara

* Tue Mar 18 2025 Brycen G <brycengranville@outlook.com> - 5.3.3-1
- Update to 5.3.3

* Thu Sep 05 2024 Brycen G <brycengranville@outlook.com> - 4.3.3-3
- Update to 4.3.3
