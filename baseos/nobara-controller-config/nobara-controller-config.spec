Summary: A set of scripts to run upon first user login
Name: nobara-controller-config
Version: 1.0
Release: 25%{?dist}
License: Public Domain
Source0: 50-razer-wolverine-v2-pro.rules
Source1: 60-xbox-pads.rules
Source2: 71-sony-controllers.rules
Source3: 50-horipad-steam-controller.rules

Source4: 70-wooting.rules
Source5: 70-asus.rules
Source6: 70-drunkdeer.rules
Source7: 99-steelseries.rules
Source8: 69-keychron-not-a-joystick.rules
Source9: 01-asrock-LED-controller.rules


BuildArch: noarch
BuildRequires: filesystem

%description
This package contains the Nobara Xbox Controller configurator.

%install
rm -rf $RPM_BUILD_ROOT
install -d $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/
install -m 0644 %{SOURCE0} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/50-razer-wolverine-v2-pro.rules
install -m 0644 %{SOURCE1} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/60-xbox-pads.rules
install -m 0644 %{SOURCE2} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/71-sony-controllers.rules
install -m 0644 %{SOURCE3} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/50-horipad-steam-controller.rules
install -m 0644 %{SOURCE4} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/70-wooting.rules
install -m 0644 %{SOURCE5} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/70-asus.rules
install -m 0644 %{SOURCE6} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/70-drunkdeer.rules
install -m 0644 %{SOURCE7} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/99-steelseries.rules
install -m 0644 %{SOURCE8} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/69-keychron-not-a-joystick.rules
install -m 0644 %{SOURCE9} $RPM_BUILD_ROOT%{_sysconfdir}/udev/rules.d/01-asrock-LED-controller.rules

install -d $RPM_BUILD_ROOT%{_sysconfdir}/modprobe.d/

%files
%{_sysconfdir}/udev/rules.d/50-razer-wolverine-v2-pro.rules
%{_sysconfdir}/udev/rules.d/60-xbox-pads.rules
%{_sysconfdir}/udev/rules.d/71-sony-controllers.rules
%{_sysconfdir}/udev/rules.d/50-horipad-steam-controller.rules
%{_sysconfdir}/udev/rules.d/70-wooting.rules
%{_sysconfdir}/udev/rules.d/70-drunkdeer.rules
%{_sysconfdir}/udev/rules.d/70-asus.rules
%{_sysconfdir}/udev/rules.d/99-steelseries.rules
%{_sysconfdir}/udev/rules.d/69-keychron-not-a-joystick.rules
%{_sysconfdir}/udev/rules.d/01-asrock-LED-controller.rules

%changelog
* Mon Dec 14 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1.0-25
- Stop Keychron Hall Effect keyboards from showing up as a gamepad in games.
- Stop the ASRock motherboard LED controller from showing up as a gamepad
  in games such as RetroArch. RGB control through OpenRGB keeps working.

* Thu Nov 25 2021 Thomas Crider <gloriouseggroll@gmail.com> - 1.0.0
- New version v1.0.0
