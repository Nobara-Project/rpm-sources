Name:           drm-awaiter
Version:        1
Release:        8%{?dist}
Summary:        Load GPU drivers from the root filesystem before graphical login
License:        GPL-3.0-or-later
URL:            https://github.com/CachyOS/CachyOS-PKGBUILDS/pull/1695
BuildArch:      noarch
Source0:        drm-module-awaiter-generator
Source1:        90-drm-awaiter.conf
Source2:        README.md
Source3:        COPYING
Source4:        test-generator.py
Source5:        drm-awaiter-initramfs
Source6:        test-initramfs.py
Source7:        test-dracut-conf.py
BuildRequires:  systemd-rpm-macros
BuildRequires:  python3
BuildRequires:  bash
Requires:       bash
Requires:       coreutils
Requires:       kmod
Requires:       systemd
Requires:       dracut
Requires:       grep
Requires:       util-linux-core
Requires(post): bash coreutils util-linux-core

%description
Adaptation of CachyOS's DRM awaiter for Nobara. A systemd generator orders
graphical login after GPU module insertion on the real root. Vendor GPU
modules and their firmware no longer need to be included in each initramfs.

%prep
%setup -q -T -c
cp %{SOURCE0} %{SOURCE1} %{SOURCE2} %{SOURCE3} %{SOURCE4} %{SOURCE5} %{SOURCE6} %{SOURCE7} .

%build

%install
install -Dpm0755 drm-module-awaiter-generator %{buildroot}%{_systemdgeneratordir}/drm-module-awaiter-generator
install -Dpm0644 90-drm-awaiter.conf %{buildroot}%{_prefix}/lib/dracut/dracut.conf.d/90-drm-awaiter.conf
install -Dpm0755 drm-awaiter-initramfs %{buildroot}%{_libexecdir}/drm-awaiter-initramfs

%check
bash -n drm-module-awaiter-generator
bash -n drm-awaiter-initramfs
python3 test-generator.py
python3 test-initramfs.py
python3 test-dracut-conf.py

%post
%{_libexecdir}/drm-awaiter-initramfs request

# Both trigger types may run during an upgrade. The shared pending request is
# consumed only once, after all DKMS scriptlets and kernel posttrans work.
%transfiletriggerin -P 100 -- %{_usrsrc}/nvidia- %{_prefix}/lib/dracut/dracut.conf.d/90-drm-awaiter.conf %{_prefix}/lib/modprobe.d/nvidia-driver-blacklist.conf
%{_libexecdir}/drm-awaiter-initramfs flush

%transfiletriggerpostun -P 100 -- %{_usrsrc}/nvidia- %{_prefix}/lib/modprobe.d/nvidia-driver-blacklist.conf
%{_libexecdir}/drm-awaiter-initramfs flush

%files
%license COPYING
%doc README.md
%{_systemdgeneratordir}/drm-module-awaiter-generator
%{_prefix}/lib/dracut/dracut.conf.d/90-drm-awaiter.conf
%{_libexecdir}/drm-awaiter-initramfs

%changelog
* Wed Dec 09 2026 Nobara Project <contact@nobaraproject.org> - 1-8
- When the boot display is an NVIDIA GPU, also leave the other display
  devices' drivers out of host-only images, as before 1-7. With the monitor
  on the NVIDIA card, an iGPU driver in the initramfs (amdgpu, i915) took
  over from SimpleDRM and drew the boot splash and LUKS prompt on the iGPU's
  unconnected outputs: a black screen at boot (rpm-sources#662). Machines
  whose boot display is another GPU keep its driver in the initramfs.

* Thu Nov 12 2026 Nobara Project <contact@nobaraproject.org> - 1-7
- Leave only NVIDIA, Nouveau and Nova out of the initramfs. Every other GPU
  driver, on any architecture, is included as dracut normally selects it, so
  the boot splash and LUKS prompt are drawn at the monitor's resolution: on
  SimpleDRM they used the firmware framebuffer's, which many GPUs (AMD in
  particular) start below the monitor's, so they looked stretched. Images
  with amdgpu grow by about 33 MB (its firmware). The upgrade rebuilds the
  initramfs of every installed kernel.

* Sun Nov 01 2026 Nobara Project <contact@nobaraproject.org> - 1-6
- Skip installed kernels whose boot files are missing instead of letting
  dracut guess a stale /boot/efi/<machine-id> destination and fail the RPM
  transaction.

* Mon Oct 19 2026 Nobara Project <contact@nobaraproject.org> - 1-5
- Filter modprobe -c to blacklist lines before parsing; saves ~1.4 s per boot
  and daemon-reload (#635).

* Sat Oct 03 2026 Nobara Project <contact@nobaraproject.org> - 1-4
- Rebuild only kernels with an installed image, skipping orphan module trees.
- Use explicit /boot initramfs paths for split kernel layouts.
- Keep genuine rebuild failures fatal and retain the pending retry request.

* Sat Oct 03 2026 Nobara Project <contact@nobaraproject.org> - 1-3
- Prefer NVIDIA over competing drivers for the same unbound GPU.
- Report conflicting candidates and already-bound blacklisted drivers.
- Flush queued initramfs updates when the NVIDIA blacklist is installed or removed.

* Wed Sep 09 2026 Nobara Project <contact@nobaraproject.org> - 1-1
- Adapt CachyOS DRM awaiter for root-filesystem GPU loading with dracut.
