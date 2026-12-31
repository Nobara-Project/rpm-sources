%global debug_package %{nil}
%global dkms_name nvidia
%define major_version %(printf '%s\n' %{version} | cut -d. -f1)

Name:           dkms-%{dkms_name}
Version:        620.85.02
Release:        2%{?dist}
Summary:        NVIDIA display driver kernel module
Epoch:          3
License:        NVIDIA License
URL:            http://www.nvidia.com/object/unix.html
BuildArch:      noarch

Source0:        https://github.com/NVIDIA/open-gpu-kernel-modules/archive/refs/tags/%{version}.tar.gz
Source1:        %{name}.conf
# Anatase patches adopted by negativo17/dkms-nvidia at a367d0d0.
Patch0:         0001-nvidia-control-tunneled-PCIe-speed-during-active-epochs.patch
Patch1:         0002-add-CEC-support-via-DP-to-HDMI-dongles.patch
# Bigscreen Beyond fixes, from negativo17.
Patch2:         0003-fix-dp-add-Bigscreen-Beyond-VR-headset-to-WAR-databa.patch
Patch3:         0004-fix-dsc-use-VESA-DSC-1.1-RC-parameters-for-Bigscreen.patch
# NVIDIA/open-gpu-kernel-modules#1542 (open upstream, carried by CachyOS)
Patch4:         0005-fix-keep-the-VirtualMemory-in-DevMemoryTable-when-a-DMA-mapping-insert-fails.patch

BuildRequires:  sed

# The run file contains precompiled C++ code for the open modules:
#   kernel-open/nvidia/nv-kernel.o_binary
#   kernel-open/nvidia-modeset/nv-modeset-kernel.o_binary
# The full open tarball requires also a c++ compiler to build those bits:
Requires:       gcc-c++
Provides:       %{dkms_name}-kmod = %{?epoch:%{epoch}:}%{version}
Requires:       %{dkms_name}-kmod-common = %{?epoch:%{epoch}:}%{version}
Requires:       dkms >= 3.4.3
Requires:       drm-awaiter >= 1-2
Requires(post): dkms >= 3.4.3
Requires(post): drm-awaiter >= 1-2
Requires(preun): dkms >= 3.4.3
Requires(preun): drm-awaiter >= 1-2
# Lets CFHDB skip its redundant rebuild only with the updated RPM scriptlets.
Provides:       nvidia-dkms-batched-initramfs = 1

Conflicts:      akmod-nvidia

%description
This package provides the proprietary Nvidia kernel driver modules.
The modules are rebuilt through the DKMS system when a new kernel or modules
become available.

%prep
%setup -T -c -n open-gpu-kernel-modules-%{version}
tar -xf %{SOURCE0} --strip-components=1
%autopatch -q -p1

cp -f %{SOURCE1} dkms.conf

sed -i -e 's/__VERSION_STRING/%{version}/g' dkms.conf

%build

%install
# Create empty tree:
mkdir -p %{buildroot}%{_usrsrc}/%{dkms_name}-%{version}/
cp -fr * %{buildroot}%{_usrsrc}/%{dkms_name}-%{version}/
rm -f %{buildroot}%{_usrsrc}/%{dkms_name}-%{version}/*/dkms.conf

%post
# Request first so a partially failed installation still gets image cleanup.
%{_libexecdir}/drm-awaiter-initramfs request || exit $?
dkms add -m %{dkms_name} -v %{version} --rpm_safe_upgrade
add_status=$?
# DKMS returns 3 when this version is already registered (RPM reinstall).
if [ "$add_status" -ne 0 ] && [ "$add_status" -ne 3 ]; then
    echo "Failed to register NVIDIA %{version} with DKMS." >&2
    exit 1
fi

failed=0
found=0
# DKMS's post_transaction is global. Override it only for these invocations;
# the shared RPM transaction trigger performs the final image rebuild instead.
for ksrc in /usr/src/kernels/*; do
    kver="${ksrc##*/}"
    [ -d "$ksrc" ] && [ -d "/lib/modules/$kver" ] || continue
    found=1
    echo "Building NVIDIA %{version} for $kver..."
    if ! dkms build -m %{dkms_name} -v %{version} -k "$kver" --force --kernelsourcedir "$ksrc" --directive post_transaction=; then
        echo "NVIDIA build failed for $kver; see /var/lib/dkms/%{dkms_name}/%{version}/build/make.log." >&2
        failed=1
        continue
    fi
    echo "Installing NVIDIA %{version} for $kver..."
    if ! dkms install -m %{dkms_name} -v %{version} -k "$kver" --force --kernelsourcedir "$ksrc" --directive post_transaction=; then
        echo "NVIDIA module installation failed for $kver." >&2
        failed=1
    fi
done
if [ "$found" -eq 0 ]; then
    echo 'No installed kernels with headers found; NVIDIA modules have not been built.' >&2
fi
exit "$failed"

%preun
%{_libexecdir}/drm-awaiter-initramfs request || exit $?
# Keep the same version-specific removal semantics, but batch its image update.
dkms remove -m %{dkms_name} -v %{version} --all --rpm_safe_upgrade --directive post_transaction=

%files
%{_usrsrc}/%{dkms_name}-%{version}

%changelog
* Thu Dec 31 2026 Nobara Project <contact@nobaraproject.org> - 3:620.85.02-2
- Add NVIDIA/open-gpu-kernel-modules#1542: a failed DMA mapping insert no
  longer unlinks a VirtualMemory it did not insert from DevMemoryTable, which
  crashed in btreeUnlink or froze the desktop (rpm-sources#712).

* Mon Dec 07 2026 Nobara Project <contact@nobaraproject.org> - 3:620.85.02-1
- Update to 620.85.02.
- Drop the Linux 7.3 PCI sysfs config patch, nv_get_pci_sysfs_config() was removed upstream.
- Refresh remaining patches.

* Fri Nov 13 2026 Nobara Project <contact@nobaraproject.org> - 3:620.70.06-1
- Update to 620.70.06.
- Add Bigscreen Beyond patches and re-enable D3 power management on Linux 7.3 (from negativo17).

* Sat Oct 03 2026 Nobara Project <contact@nobaraproject.org> - 3:615.71.09-4
- Add Anatase's tunneled PCIe link-speed control and DisplayPort-to-HDMI CEC support.

* Thu Mar 05 2026 Simone Caronni <negativo17@gmail.com> - 3:595.45.04-1
- Update to 595.45.04.

* Thu Feb 12 2026 Simone Caronni <negativo17@gmail.com> - 3:590.48.01-2
- Add 6.19 kernel patch.

* Thu Dec 18 2025 Simone Caronni <negativo17@gmail.com> - 3:590.48.01-1
- Update to 590.48.01.

* Fri Dec 05 2025 Simone Caronni <negativo17@gmail.com> - 3:590.44.01-1
- Update to 590.44.01.
- Drop proprietary modules support (required only for vGPU).
- Switch to open source tarball.

* Fri Nov 07 2025 Simone Caronni <negativo17@gmail.com> - 3:580.105.08-1
- Update to 580.105.08.

* Wed Oct 08 2025 Simone Caronni <negativo17@gmail.com> - 3:580.95.05-2
- Fix modules not getting rebuilt when reinstalling package.
- Do not filter out as success module build steps.

* Wed Oct 01 2025 Simone Caronni <negativo17@gmail.com> - 3:580.95.05-1
- Update to 580.95.05.

* Thu Sep 11 2025 Simone Caronni <negativo17@gmail.com> - 3:580.82.09-1
- Update to 580.82.09.

* Mon Sep 01 2025 Simone Caronni <negativo17@gmail.com> - 3:580.82.07-1
- Update to 580.82.07.

* Thu Aug 14 2025 Simone Caronni <negativo17@gmail.com> - 3:580.76.05-1
- Update to 580.76.05.

* Tue Aug 05 2025 Simone Caronni <negativo17@gmail.com> - 3:580.65.06-1
- Update to 580.65.06.

* Wed Jul 23 2025 Simone Caronni <negativo17@gmail.com> - 3:575.64.05-1
- Update to 575.64.05.

* Tue Jul 01 2025 Simone Caronni <negativo17@gmail.com> - 3:575.64.03-1
- Update to 575.64.03.

* Wed Jun 18 2025 Simone Caronni <negativo17@gmail.com> - 3:575.64-1
- Update to 575.64.

* Thu May 29 2025 Simone Caronni <negativo17@gmail.com> - 3:575.57.08-1
- Update to 575.57.08.

* Tue May 20 2025 Simone Caronni <negativo17@gmail.com> - 3:575.51.02-1
- Update to 575.51.02.

* Tue May 20 2025 Simone Caronni <negativo17@gmail.com> - 3:570.153.02-1
- Update to 570.153.02.

* Sat May 10 2025 Simone Caronni <negativo17@gmail.com> - 3:570.144-2
- Update dkms.conf file.

* Tue Apr 22 2025 Simone Caronni <negativo17@gmail.com> - 3:570.144-1
- Update to 570.144.

* Sat Apr 12 2025 Simone Caronni <negativo17@gmail.com> - 3:570.133.07-2
- Convert EXTRA_CFLAGS to ccflags-y for kernel 6.15 and add -std=gnu17 to fix
  compilation on Fedora 42's 6.14.1 kernel.

* Wed Mar 19 2025 Simone Caronni <negativo17@gmail.com> - 3:570.133.07-1
- Update to 570.133.07.

* Fri Feb 28 2025 Simone Caronni <negativo17@gmail.com> - 3:570.124.04-1
- Update to 570.124.04.

* Sun Feb 09 2025 Simone Caronni <negativo17@gmail.com> - 3:570.86.16-2
- Simplify DKMS configuration.

* Fri Jan 31 2025 Simone Caronni <negativo17@gmail.com> - 3:570.86.16-1
- Update to 570.86.16.

* Mon Jan 27 2025 Simone Caronni <negativo17@gmail.com> - 3:570.86.15-1
- Update to 570.86.15.

* Thu Dec 05 2024 Simone Caronni <negativo17@gmail.com> - 3:565.77-1
- Update to 565.77.

* Mon Nov 25 2024 Simone Caronni <negativo17@gmail.com> - 3:565.57.01-2
- Add kernel 6.12 patch.

* Wed Oct 23 2024 Simone Caronni <negativo17@gmail.com> - 3:565.57.01-1
- Update to 565.57.01.

* Wed Oct 16 2024 Simone Caronni <negativo17@gmail.com> - 3:560.35.03-3
- Do not uninstall in preun scriptlet in case of an upgrade.

* Fri Oct 11 2024 Simone Caronni <negativo17@gmail.com> - 3:560.35.03-2
- Fix versioning in the dkms.conf file.
- Add kernel 6.11 patch

* Wed Aug 21 2024 Simone Caronni <negativo17@gmail.com> - 3:560.35.03-1
- Update to 560.35.03.

* Tue Aug 06 2024 Simone Caronni <negativo17@gmail.com> - 3:560.31.02-1
- Update to 560.31.02.

* Mon Aug 05 2024 Simone Caronni <negativo17@gmail.com> - 3:560.28.03-1
- Update to 560.28.03.

* Tue Jul 02 2024 Simone Caronni <negativo17@gmail.com> - 3:555.58.02-1
- Update to 555.58.02.

* Thu Jun 27 2024 Simone Caronni <negativo17@gmail.com> - 3:555.58-1
- Update to 555.58.

* Thu Jun 06 2024 Simone Caronni <negativo17@gmail.com> - 3:555.52.04-1
- Update to 555.52.04.

* Wed May 22 2024 Simone Caronni <negativo17@gmail.com> - 3:555.42.02-1
- Update to 555.42.02.

* Fri Apr 26 2024 Simone Caronni <negativo17@gmail.com> - 3:550.78-1
- Update to 550.78.

* Thu Apr 18 2024 Simone Caronni <negativo17@gmail.com> - 3:550.76-1
- Update to 550.76.

* Sun Mar 24 2024 Simone Caronni <negativo17@gmail.com> - 3:550.67-1
- Update to 550.67.

* Sat Mar 09 2024 Simone Caronni <negativo17@gmail.com> - 3:550.54.14-2
- Enable aarch64.

* Sun Mar 03 2024 Simone Caronni <negativo17@gmail.com> - 3:550.54.14-1
- Update to 550.54.14.

* Tue Feb 06 2024 Simone Caronni <negativo17@gmail.com> - 3:550.40.07-1
- Update to 550.40.07.

* Tue Feb 06 2024 Simone Caronni <negativo17@gmail.com> - 3:545.29.06-2
- Add patch to fix build with the latest 6.6/6.7 kernels.

* Fri Dec 01 2023 Simone Caronni <negativo17@gmail.com> - 3:545.29.06-1
- Update to 545.29.06.

* Tue Nov 14 2023 Simone Caronni <negativo17@gmail.com> - 3:545.29.02-3
- Update location of configuration file.

* Tue Nov 14 2023 Simone Caronni <negativo17@gmail.com> - 3:545.29.02-2
- Trim changelog.
- Allow building proprietary or open source modules.
- Adjust compile command to match with what Nvidia ships nowadays.

* Tue Oct 31 2023 Simone Caronni <negativo17@gmail.com> - 3:545.29.02-1
- Update to 545.29.02.

* Wed Oct 18 2023 Simone Caronni <negativo17@gmail.com> - 3:545.23.06-1
- Update to 545.23.06.

* Fri Sep 22 2023 Simone Caronni <negativo17@gmail.com> - 3:535.113.01-1
- Update to 535.113.01.

* Thu Aug 24 2023 Simone Caronni <negativo17@gmail.com> - 3:535.104.05-1
- Update to 535.104.05.

* Wed Aug 09 2023 Simone Caronni <negativo17@gmail.com> - 3:535.98-1
- Update to 535.98.

* Wed Jul 19 2023 Simone Caronni <negativo17@gmail.com> - 3:535.86.05-1
- Update to 535.86.05.

* Thu Jun 15 2023 Simone Caronni <negativo17@gmail.com> - 3:535.54.03-1
- Update to 535.54.03.

* Tue Jun 13 2023 Simone Caronni <negativo17@gmail.com> - 3:535.43.02-1
- Update to 535.43.02.

* Fri Mar 24 2023 Simone Caronni <negativo17@gmail.com> - 3:530.41.03-1
- Update to 530.41.03.

* Wed Mar 08 2023 Simone Caronni <negativo17@gmail.com> - 3:530.30.02-1
- Update to 530.30.02.

* Fri Feb 10 2023 Simone Caronni <negativo17@gmail.com> - 3:525.89.02-1
- Update to 525.89.02.

* Fri Jan 20 2023 Simone Caronni <negativo17@gmail.com> - 3:525.85.05-1
- Update to 525.85.05.

* Mon Jan 09 2023 Simone Caronni <negativo17@gmail.com> - 3:525.78.01-1
- Update to 525.78.01.

* Tue Nov 29 2022 Simone Caronni <negativo17@gmail.com> - 3:525.60.11-1
- Update to 525.60.11.

* Thu Oct 13 2022 Simone Caronni <negativo17@gmail.com> - 3:520.56.06-1
- Update to 520.56.06.

* Wed Sep 21 2022 Simone Caronni <negativo17@gmail.com> - 3:515.76-1
- Update to 515.76.

* Mon Aug 08 2022 Simone Caronni <negativo17@gmail.com> - 3:515.65.01-1
- Update to 515.65.01.

* Wed Jun 29 2022 Simone Caronni <negativo17@gmail.com> - 3:515.57-1
- Update to 515.57.

* Wed Jun 01 2022 Simone Caronni <negativo17@gmail.com> - 3:515.48.07-1
- Update to 515.48.07.

* Thu May 12 2022 Simone Caronni <negativo17@gmail.com> - 3:515.43.04-1
- Update to 515.43.04.

* Mon May 02 2022 Simone Caronni <negativo17@gmail.com> - 3:510.68.02-1
- Update to 510.68.02.

* Mon Mar 28 2022 Simone Caronni <negativo17@gmail.com> - 3:510.60.02-1
- Update to 510.60.02.

* Mon Feb 14 2022 Simone Caronni <negativo17@gmail.com> - 3:510.54-1
- Update to 510.54.

* Wed Feb 02 2022 Simone Caronni <negativo17@gmail.com> - 3:510.47.03-1
- Update to 510.47.03.
