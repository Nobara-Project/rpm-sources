Summary: A set of scripts to run upon first user login
Name: nobara-login
Version: 1.2
Release: 20%{?dist}
License: Public Domain
Group: System Environment/Base
Source0: hwcheck.sh
Source1: nobara-firstrun.sh
Source3: nobara-firstrun.desktop
Source5: 20-starcitizen-max_map_count.conf
Source7: 20-disable-split-lock-detect.conf
Source9: nobara.conf
Source10: 40-hpet-permissions.rules
Source11: 60-ioschedulers.rules
Source12: 20-uplay-mtu-probing.conf
Source13: updatecheck.sh
Source14: 90-corectrl.rules
Source15: 00-handheld-power.conf
Source16: wine_gaming.conf
Source21: 99-ntsync.rules
Source27: 75-powercap.rules
Source28: krunnerrc
Source30: nobara_login_discord.sh
Source31: nobara_login_extest_wayland_input.sh
Source32: nobara_login_force_nobara_rpm_installer_default.sh
Source33: nobara_login_gnome_newfile.sh
Source34: 99-thunderbolt.rules
Source35: 60-nobara-journal-size.conf

BuildArch: noarch
BuildRequires: filesystem
Requires: system-release
Requires: nobara-login-sysctl
Requires: pbcli-nobara
Provides: nobara-amdgpu-config > 2.1
Obsoletes: nobara-amdgpu-config <= 2.1

%description
This package contains the Nobara NVIDIA installer, AMD ROCM installer, and Video Codec installer.


%package sysctl

Summary: nobara sysctl game modifications

License: GPLv2+ or LGPLv3+

Requires: nobara-login


%description sysctl

nobara sysctl game modifications


%install
rm -rf $RPM_BUILD_ROOT
install -d $RPM_BUILD_ROOT%{_bindir}/
install -d $RPM_BUILD_ROOT%{_libexecdir}
install -d $RPM_BUILD_ROOT%{_sysconfdir}/xdg/autostart/
install -d $RPM_BUILD_ROOT%{_sysconfdir}/modprobe.d/
install -d $RPM_BUILD_ROOT%{_sysconfdir}/dnf/protected.d/
install -d $RPM_BUILD_ROOT%{_prefix}/lib/sysctl.d/
install -d $RPM_BUILD_ROOT%{_prefix}/lib/systemd/journald.conf.d/
install -d $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/
install -d $RPM_BUILD_ROOT%{_sysconfdir}/polkit-1/rules.d/
install -d $RPM_BUILD_ROOT%{_datadir}/polkit-1/actions/
install -d $RPM_BUILD_ROOT%{_sysconfdir}/login.conf.d/
install -d $RPM_BUILD_ROOT%{_datadir}/pipewire/pipewire-pulse.conf.d/
install -m 0755 %{SOURCE0} $RPM_BUILD_ROOT%{_bindir}/hwcheck
install -m 0755 %{SOURCE1} $RPM_BUILD_ROOT%{_bindir}/nobara-firstrun
install -m 0755 %{SOURCE3} $RPM_BUILD_ROOT%{_sysconfdir}/xdg/autostart/nobara-firstrun.desktop
install -m 0644 %{SOURCE5} $RPM_BUILD_ROOT%{_prefix}/lib/sysctl.d/20-starcitizen-max_map_count.conf
install -m 0644 %{SOURCE7} $RPM_BUILD_ROOT%{_prefix}/lib/sysctl.d/20-disable-split-lock-detect.conf
install -m 0644 %{SOURCE9} $RPM_BUILD_ROOT%{_sysconfdir}/dnf/protected.d/nobara.conf
install -m 0644 %{SOURCE10} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/40-hpet-permissions.rules
install -m 0644 %{SOURCE11} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/60-ioschedulers.rules
install -m 0644 %{SOURCE12} $RPM_BUILD_ROOT%{_prefix}/lib/sysctl.d/20-uplay-mtu-probing.conf
install -m 0644 %{SOURCE35} $RPM_BUILD_ROOT%{_prefix}/lib/systemd/journald.conf.d/60-nobara-journal-size.conf
install -m 0755 %{SOURCE13} $RPM_BUILD_ROOT%{_bindir}/updatecheck
install -m 0755 %{SOURCE14} $RPM_BUILD_ROOT%{_sysconfdir}/polkit-1/rules.d/90-corectrl.rules
install -m 0755 %{SOURCE15} $RPM_BUILD_ROOT%{_sysconfdir}/login.conf.d/00-handheld-power.conf
install -m 0755 %{SOURCE16} $RPM_BUILD_ROOT%{_datadir}/pipewire/pipewire-pulse.conf.d/wine_gaming.conf
install -m 0644 %{SOURCE21} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/99-ntsync.rules
install -m 0644 %{SOURCE34} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/99-thunderbolt.rules
install -m 0644 %{SOURCE27} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/75-powercap.rules
install -m 0644 %{SOURCE28} $RPM_BUILD_ROOT%{_sysconfdir}/xdg/krunnerrc
install -m 0755 %{SOURCE30} $RPM_BUILD_ROOT%{_bindir}/nobara_login_discord.sh
install -m 0755 %{SOURCE31} $RPM_BUILD_ROOT%{_bindir}/nobara_login_extest_wayland_input.sh
install -m 0755 %{SOURCE32} $RPM_BUILD_ROOT%{_bindir}/nobara_login_force_nobara_rpm_installer_default.sh
install -m 0755 %{SOURCE33} $RPM_BUILD_ROOT%{_bindir}/nobara_login_gnome_newfile.sh


%files
%{_prefix}/lib/systemd/journald.conf.d/60-nobara-journal-size.conf
%{_bindir}/nobara-firstrun
%{_bindir}/hwcheck
%{_bindir}/updatecheck
%{_bindir}/nobara_login_discord.sh
%{_bindir}/nobara_login_extest_wayland_input.sh
%{_bindir}/nobara_login_force_nobara_rpm_installer_default.sh
%{_bindir}/nobara_login_gnome_newfile.sh
%{_sysconfdir}/dnf/protected.d/nobara.conf
%{_sysconfdir}/udev/rules.d/40-hpet-permissions.rules
%{_sysconfdir}/udev/rules.d/60-ioschedulers.rules
%{_sysconfdir}/udev/rules.d/99-ntsync.rules
%{_sysconfdir}/udev/rules.d/99-thunderbolt.rules
%{_sysconfdir}/udev/rules.d/75-powercap.rules
%{_sysconfdir}/polkit-1/rules.d/90-corectrl.rules
%{_sysconfdir}/login.conf.d/00-handheld-power.conf
%{_datadir}/pipewire/pipewire-pulse.conf.d/wine_gaming.conf
%{_sysconfdir}/xdg/krunnerrc
%{_sysconfdir}/xdg/autostart/nobara-firstrun.desktop

%files sysctl
%{_prefix}/lib/sysctl.d/20-starcitizen-max_map_count.conf
%{_prefix}/lib/sysctl.d/20-disable-split-lock-detect.conf
%{_prefix}/lib/sysctl.d/20-uplay-mtu-probing.conf

%changelog
* Mon Dec 14 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1.2-20
- Limit the systemd journal to 2G and one month of logs instead of systemd's
  default of up to 4G (rpm-sources#703). Override in
  /etc/systemd/journald.conf.d/.

* Sun Dec 28 2025 LionHeartP <LionHeartP@proton.me> - 1.2-14
- Pull all updates from copr
- Update wooting rules
- Add ROG Falcata rules

* Mon May 5 2025 LionHeartP <LionHeartP@proton.me> - 1.2-2
- Add udev rule for MangoHud power reading

* Thu Nov 25 2021 Thomas Crider <gloriouseggroll@gmail.com> - 1.0.0
- New version v1.0.0
