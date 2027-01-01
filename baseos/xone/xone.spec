%global _default_patch_fuzz 2
%global debug_package %{nil}
# Follow upstream's version, and only raise the release for changes to the fork
%global rel 9
# DKMS never rebuilds a version it already has, so its version has the release too
%global dkms_version %{version}-%{rel}
%global dkms_source_dir %{_usrsrc}/%{name}-%{dkms_version}
# Nobara's fork: xone_mtnet runs the old and new dongles on MediaTek's firmware, with wake on wireless
%global commit 04912ba080c2728120ef05133b53a74b15e6634d

Name:     xone
Version:  0.6.2
Release:  %{rel}%{?dist}
Summary:  Linux kernel driver for Xbox One and Xbox Series X|S accessories
License:  GPLv2
URL:      https://github.com/GloriousEggroll/xone
Source0:  %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

# NOTE: xone_gip_headset is intentionally left out of early module loading because it tries to load snd before snd is available
# It should still load automatically when you plug in the device.
Source1:  modules-load-d-%{name}.conf
Patch1:   0002-fix-wired-usb-reset-race-condition.patch

BuildRequires:  systemd-rpm-macros
BuildRequires:  sed

BuildArch:      noarch

Requires:       dkms
Requires:       bash
# Microsoft's firmware (lpf-xone-firmware) is only needed for the built-in dongles
# (045e:02f9, 045e:091e) in a few laptops, so it isn't required
Requires:       gcc, make, kernel-devel
# xone_wired now loads before the in-tree xpad instead of blacklisting it, so
# xpad still handles Xbox 360 controllers and xpad-noone isn't needed
Provides:       xpad-noone = 1-6
Obsoletes:      xpad-noone < 1-6
# xone-mtnet-setup puts the dongle's interface into monitor mode with iw
Requires:       iw
# xone-mtnet-setup serializes its runs with flock
Requires:       util-linux-core
# The dongles (045e:02e6, 045e:02fe) run on mt76x2u, which fails to probe
# without MediaTek's mt7662 firmware; linux-firmware doesn't pull it in
Requires:       mt7xxx-firmware

Conflicts:      xow <= 0.5
Obsoletes:      xow <= 0.5
# nobara-signed-kmods 1-30 was published requiring xone >= 0.6.2.3-1, before this
# package's version was corrected to 0.6.2. Keep this until xone's own version is
# at least 0.6.2.3
Provides:       %{name} = 0.6.2.3-1
Provides:       %{name}-kmod-common = %{version}-%{release}
Obsoletes:      akmod-xone < %{version}-%{release}

%description
xone is a Linux kernel driver for Xbox One and Xbox Series X|S dongle.

%prep
%autosetup -p1 -n %{name}-%{commit}
# Fill the version into dkms.conf and the modules (as upstream's install.sh does):
# with MODULE_VERSION left at "#VERSION#", DKMS sees every build as the same
# version and won't replace installed modules on upgrade
find . -type f \( -name dkms.conf -o -name '*.c' \) -exec sed -i 's/#VERSION#/%{dkms_version}/' {} +
# Run all the wireless dongles on mt76x2u and xone_mtnet (upstream defaults to
# xone_dongle and Microsoft's firmware). DKMS builds from this Kbuild
sed -i '1i XONE_MTNET := 1' Kbuild

%build

%install
mkdir -p %{buildroot}%{dkms_source_dir}
cp -fr . %{buildroot}%{dkms_source_dir}
install -D -m 0644 install/mtnet/modprobe.conf %{buildroot}%{_modprobedir}/60-%{name}.conf
install -D -m 0644 %{SOURCE1} %{buildroot}%{_modulesloaddir}/%{name}.conf
# The old and new dongles (045e:02e6, 045e:02fe) run on mt76x2u + xone_mtnet:
# this udev rule puts their interface into monitor mode so xone_mtnet attaches.
install -D -m 0644 install/mtnet/70-xone-mtnet.rules %{buildroot}%{_udevrulesdir}/70-xone-mtnet.rules
install -D -m 0755 install/mtnet/xone-mtnet-setup %{buildroot}%{_libexecdir}/xone-mtnet-setup

%post
%udev_rules_update
# xone's own install.sh writes /etc/modprobe.d/xone-blacklist.conf, and older
# versions of it blacklisted mt76x2u there. /etc overrides this package's
# /usr/lib/modprobe.d/60-xone.conf, so that line keeps the new dongle (045e:02fe)
# from binding any driver. Drop it, and drop the file if all that's left is the
# xpad blacklist that 60-xone.conf already has; anything else the user added stays.
f=/etc/modprobe.d/xone-blacklist.conf
if [ -f "$f" ] && grep -qE '^[[:space:]]*blacklist[[:space:]]+mt76x2u[[:space:]]*$' "$f"; then
    sed -i -E '/^[[:space:]]*blacklist[[:space:]]+mt76x2u[[:space:]]*$/d' "$f"
    if ! grep -vE '^[[:space:]]*(#.*)?$|^[[:space:]]*blacklist[[:space:]]+xpad[[:space:]]*$' "$f" | grep -q .; then
        rm -f "$f"
    fi
fi
# Builds before 0.5.8.1 left MODULE_VERSION as "#VERSION#", which DKMS ranks above
# any real version, so it would never replace them. Remove those xone modules from
# every kernel first; DKMS then installs this version for each kernel as usual.
for k in /lib/modules/*; do
    stale=
    for m in "$k"/extra/xone_*.ko*; do
        [ -e "$m" ] || continue
        if [ "$(modinfo -F version "$m" 2>/dev/null)" = "#VERSION#" ]; then
            rm -f "$m"; stale=1
        fi
    done
    [ -n "$stale" ] && depmod -a "${k##*/}" 2>/dev/null || :
done
dkms add -m %{name} -v %{dkms_version} --rpm_safe_upgrade || :
dkms build -m %{name} -v %{dkms_version} || :
dkms install -m %{name} -v %{dkms_version} --force || :

%preun
dkms remove -m %{name} -v %{dkms_version} --all --rpm_safe_upgrade || :

%files
%license LICENSE
%doc README.md
%{_usrsrc}/%{name}-%{dkms_version}
%{_modprobedir}/60-%{name}.conf
%{_modulesloaddir}/%{name}.conf
%{_udevrulesdir}/70-xone-mtnet.rules
%{_libexecdir}/xone-mtnet-setup

%changelog
* Thu Dec 31 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-9
- xone_mtnet: work around a bug in mt76x2u that crashed the kernel the third
  time the system woke up with a dongle that xone_mtnet didn't run on. If
  xone_mtnet can't be loaded, the setup script takes the dongle off mt76x2u:
  replug it once the module loads
- xone_mtnet: finish connecting and disconnecting controllers before the system
  goes to sleep

* Thu Dec 31 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-8
- xone_mtnet: fix the dongle not coming back if the system went to sleep again
  while it was still being set up after the last wake-up
- xone_mtnet: try again if the beacon can't be started, don't send beacons where
  the country doesn't allow it, tell controllers when the interface goes down,
  and undo everything if the amplifier can't be turned on

* Thu Dec 31 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-7
- xone_mtnet: fix headset audio cutting out and controllers disconnecting,
  mainly with older ones (model 1698): turn on the amplifiers in Microsoft's
  dongles, answer each wake-up of the controller with one packet, and send
  packets again that it doesn't acknowledge
- Send headset audio at the rate the headset asks for, also with xone_dongle
- xone_mtnet: keep the headset when a controller loses the link for a moment,
  and no longer log a kernel warning at every wake-up

* Thu Dec 31 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-6
- xone_mtnet: send headset audio at a more even pace
- Merge upstream master: authentication fixes for headsets and controllers that
  didn't finish connecting, and a channel parameter for xone_dongle

* Wed Dec 30 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-5
- Build with XONE_MTNET=1: the fork now defaults to xone_dongle, this keeps all
  the dongles on xone_mtnet
- xone_mtnet: send packets while the controller is awake (lost rumble and
  audio), pick the channel with the most transmit power, warn if the country
  doesn't allow it, fix the dongle not working after a warm reboot, fix a
  possible deadlock when powering controllers off, don't change the buffers of
  a capture on the interface, build on Linux 7.4
- Include the release in the DKMS version, so that DKMS rebuilds the modules for
  every release

* Wed Dec 30 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-4
- Provide xone = 0.6.2.3-1, which the published kmod-xone-signed (1-30)
  requires; the version was corrected from 0.6.2.3 to 0.6.2, same source

* Tue Dec 29 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2.3-1
- Fixes from the upstream PR review (fork fb88565): suspend with wake off,
  not half armed, if arming fails; bounds-check radiotap headers; power off
  controllers under the lock (use after free); retry restoring the wake gate

* Tue Dec 29 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2.2-1
- Fixes from the upstream PR review (fork 4e7c9f0): swap encryption keys under
  the transmit lock, only wrap suspend/resume for the dongle (not other
  mt76x2u adapters), recover from a failed suspend, don't arm wake if its
  gate can't be installed, power off every controller before sleep, write
  the beacon with unaligned helpers, don't race client teardown on stop

* Tue Dec 29 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2.1-2
- Provide and obsolete xpad-noone: xone_wired loads before the in-tree xpad
  now, which handles Xbox 360 controllers again

* Tue Dec 29 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2.1-1
- Run the built-in dongles (045e:02f9 in ASUS and Lenovo laptops, 045e:091e
  in the Surface Book 2) on mt76x2u and xone_mtnet too (fork e0e8417);
  xone_dongle.ms_firmware=1 keeps them on Microsoft's firmware

* Tue Dec 29 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.6.2-1
- Rebase the fork onto upstream xone 0.6.2 (fork 53577e0)
- xone_wired now loads before xpad instead of xpad being blacklisted, so the
  in-tree xpad handles Xbox 360 controllers again
- Port 0002-fix-wired-usb-reset-race-condition.patch to the new wired.c

* Tue Dec 29 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.4-5
- xone-mtnet-setup: rewrite 6c:5d:3a dongle addresses to 62:45:bd like
  xone_dongle does; controllers only connect to 62:45:bx addresses, so
  they never paired with those dongles (rpm-sources#679)

* Wed Dec 09 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.4-4
- xone-mtnet-setup: a dongle plugged in while Wi-Fi is off ran the setup
  twice at once, and the runs undid each other's steps ("can't set channel
  153"); they now take turns and skip what's already done (rpm-sources#679)

* Wed Dec 09 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.4-3
- xone_mtnet: bring the dongle back when Wi-Fi is turned off (NetworkManager,
  rfkill, or systemd-rfkill at boot): its own radio is unblocked and the
  interface is set up again; other radios aren't touched (rpm-sources#690)
- xone-mtnet-setup logs why it failed to the journal (tag xone-mtnet)
- Module code is unchanged from 0.5.8.4-2, so the version stays the same

* Mon Nov 23 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.4-2
- Require mt7xxx-firmware: without mt7662_rom_patch.bin mt76x2u fails to probe
  the dongle (error -2), so controllers can't pair
- The EAC kernels now require their Nobara-signed xone and xpad-noone modules
  when xone is installed (kernel.spec), so installing xone on a running EAC
  kernel pulls them in; the DKMS build is rejected there (module.sig_enforce)

* Tue Nov 17 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.4-1
- xone_mtnet: run the old dongle (045e:02e6) on mt76x2u and MediaTek's
  firmware too; xone_dongle no longer claims it
- xone_mtnet: keep the hardware MAC address in sync with the interface; a
  random address left by NetworkManager stopped controllers from pairing
- xone_mtnet: don't let a suspend start while the dongle is still being
  re-probed after the previous resume, which hung the next resume
- Drop the lpf-xone-firmware requirement: Microsoft's firmware is only needed
  for the built-in dongles (045e:02f9, 045e:091e) in a few laptops

* Wed Nov 11 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.3-1
- xone_mtnet: turn connected controllers off before the system sleeps; one
  left on kept transmitting and woke the system straight back up
- xone_mtnet: turn controllers off after 15 minutes without input; stick
  drift and report timestamps don't count. Live toggle: the idle_poweroff
  module parameter (Y/N), with idle_timeout for the minutes

* Wed Nov 11 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.2-2
- Remove "blacklist mt76x2u" from /etc/modprobe.d/xone-blacklist.conf (left
  by xone's install.sh), which overrode 60-xone.conf and left the new dongle
  (045e:02fe) with no driver; remove the file if nothing else is left in it
  (rpm-sources#659)

* Wed Nov 11 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.2-1
- xone_mtnet: stop enabling wakeup on the USB root hub. It armed wake on
  connect/disconnect for every port on the bus, so another device there
  (a Framework laptop webcam that drops off as the system suspends) woke
  the system at once, controller on or off. The dongle and any external
  hubs above it still get wakeup, which is all the controller wake needs

* Tue Nov 10 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8.1-1
- Bump the version so DKMS rebuilds: 0.5.8-4 kept DKMS version 0.5.8, so
  upgrades reported the old build as installed and never built the new
  source (dkms status: "Built modules are missing" for xone_mtnet)
- Fill in MODULE_VERSION (was left as "#VERSION#"). DKMS ranks "#VERSION#"
  above real versions, so %post removes the old xone modules carrying it and
  installs with --force; otherwise upgrades kept the old modules

* Tue Nov 10 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 0.5.8-4
- Build from the GloriousEggroll/xone fork
- Run the new dongle (045e:02fe) on mt76x2u and xone_mtnet with MediaTek's
  firmware instead of xone_dongle and Microsoft's firmware; the old and
  built-in dongles stay on xone_dongle
- Add wake on wireless to xone_mtnet: a controller turning on wakes the host
  from s2idle or S3; the system's sleep mode is left as it is

* Tue Feb 10 2026 LionHeartP <LionHeartP@proton.me> - 0.5.8-3
- Add xpad-noone as a dependency

* Tue Feb 10 2026 LionHeartP <LionHeartP@proton.me> - 0.5.5-1
- Update to 0.5.5
- Convert to dkms

* Wed Dec 17 2025 LionHeartP <LionHeartP@proton.me> - 0.5.0-1
- Update to 0.5.0

* Sat Nov 15 2025 LionHeartP <LionHeartP@proton.me> - 0.4.11-1
- Update to 0.4.11

* Thu Oct 16 2025 LionHeartP <LionHeartP@proton.me> - 0.4.8-1
- Update to 0.4.8

* Sat Aug 23 2025 LionHeartP <LionHeartP@proton.me> - 0.4.3-1
- Update to 0.4.3
- Rebase 0001-convert-to-dongle-only-build.patch
- Remove elite-paddles.patch (upstreamed)

* Sun Jan 28 2024 Jan Drögehoff <sentrycraft123@gmail.com> - 0.3-4
- Force bump release

* Tue Jun 06 2023 Jan Drögehoff <sentrycraft123@gmail.com> - 0.3-3
- Fix Linux 6.3 compilation, add some patches

* Sun Nov 13 2022 Jan Drögehoff <sentrycraft123@gmail.com> - 0.3-2
- correct modules

* Thu Jun 23 2022 Jan Drögehoff <sentrycraft123@gmail.com> - 0.3-1
- Update to 0.3

* Sat Mar 19 2022 Jan Drögehoff <sentrycraft123@gmail.com> - 0.2-2
- Obsolete xow and require firmware

* Sun Feb 27 2022 Jan Drögehoff <sentrycraft123@gmail.com> - 0.2-1
- Update to 0.2

* Fri Jul 02 2021 Jan Drögehoff <sentrycraft123@gmail.com> - 0.1-1
- Initial spec

