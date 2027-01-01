# Nobara-signed kernel modules for the Easy Anti-Cheat kernel (kernel-eac)
#
# kernel-eac enforces module signatures and only trusts the Nobara signer and
# its own build key, no MOK: modules built locally by DKMS or akmods don't
# load in it. This package builds the out-of-tree modules Nobara ships for
# specific kernel-eac builds (the normal kernel keeps using DKMS and akmods).
# The repo sync signs them with the Nobara EAC signer (secureboot/sb-resign.sh
# signs only the kmod-*-signed-* packages of this source package, for the
# modules in its KMOD_ALLOWED list), so they are built unsigned here.
#
# One module failing to build fails them all: when a new kernel breaks one,
# patch it or drop it from the lists below until fixed.
#
# The modules go to /lib/modules/<kernel>/updates/nobara/, which depmod
# prefers over the DKMS and akmods builds in extra/: those stay installed and
# keep serving kernels without a signed package.
#
# Build in the COPR project of the kernels, after kernel-eac:
#   linux-nobara-mainline  builds for %%{kernels_mainline}
#   linux-nobara-lts       builds for %%{kernels_lts}
# Locally: --define 'kernels <uname -r> ...'
# Update the kernel lists for every kernel release (keep the installed ones:
# an NVIDIA update needs new modules for every kernel that has the old ones),
# and the module versions with their DKMS/akmod packages.

%global debug_package %{nil}
# Build flags come from the kernel, not rpm (rpm's LDFLAGS break the NVIDIA link)
%undefine _auto_set_build_flags

# Every kernel whose signed NVIDIA module is older than nvidia_prod_version.
# kernel-eac requires its signed NVIDIA module while nvidia-kmod-common is
# installed, and that module requires the exact nvidia-kmod-common version,
# so an installed kernel left with old modules blocks the driver update.
%global kernels_mainline %{lua:
local k = {"7.3.5-200", "7.3.6-200", "7.3.7-200", "7.3.7-201", "7.3.8-200",
           "7.3.8-201", "7.3.9-200", "7.3.10-200", "7.4.0-202", "7.4.0-203",
           "7.4.0-204"}
for i, v in ipairs(k) do k[i] = v .. ".eac.nobara" .. rpm.expand("%{?dist}.%{_target_cpu}") end
print(table.concat(k, " "))}
%global kernels_lts %{lua:
local k = {"6.18.60-202", "6.18.60-203", "6.18.60-204", "6.18.66-200", "6.18.66-201", "6.18.66-202",
           "6.18.71-200", "6.18.71-201"}
for i, v in ipairs(k) do k[i] = v .. ".lts.eac.nobara" .. rpm.expand("%{?dist}.%{_target_cpu}") end
print(table.concat(k, " "))}
%if "%{?copr_projectname}" == "linux-nobara-lts"
%{!?kernels:%global kernels %{kernels_lts}}
%else
%{!?kernels:%global kernels %{kernels_mainline}}
%endif

# Module versions, kept in step with their DKMS/akmod packages. v4l2loopback
# is not here: the Nobara kernels build it in-tree, signed with the kernel.
%global nvidia_prod_version   620.85.02
%global nvidia_nf_version     615.78.08
%global nvidia_epoch          3
%global xone_version          0.6.2
# baseos/xone's release: its version follows upstream, only the release goes up
%global xone_release          9
# Same fork commit as baseos/xone (xone_mtnet: both USB dongles on MediaTek's firmware, wake on wireless)
%global xone_commit           04912ba080c2728120ef05133b53a74b15e6634d
%global openrazer_version     3.12.5
# Terra's dkms-/akmod-hid-tmff2, -hid-fanatecff and -new-lg4ff
%global tmff2_commit          d890a93105a0aa52028ac49282fa1b579e12566e
%global tmff2_version         0.83^20260826git.d890a93
%global tminit_commit         8c4547288a6c182ed4ff131e36f710f11a76c4a9
%global fanatecff_commit      54fb2988b68382fbe10dc57132175f27f1681ca1
%global fanatecff_version     0.2.3^20261102git.54fb298
%global lg4ff_commit          2092db19f7b40854e0427a1b2e39eda9f8d0c3cd
%global lg4ff_version         0.5.0^20250528git.2092db1
# Terra's dkms-/akmod-nct6687d
%global nct6687d_commit       25421f527f47007d95c310cfa6c2aa97c42edd81
%global nct6687d_version      1.0^20261102git.25421f5
# baseos/displaylink (evdi) and baseos/dkms-r8125
%global evdi_version          1.15.1
%global r8125_version         9.018.00
# OpenZFS's zfs-dkms (its own Fedora repository). LTS kernels only: OpenZFS
# releases lag behind new mainline kernels
%global zfs_version           2.4.4
# baseos/dkms-msi-ec
%global msi_ec_commit         c8cbd48ed01f5c4fa7e34ff622a66f5a5380c705
%global msi_ec_version        0.18^20261109git.c8cbd48
# baseos/dkms-linuwu-sense
%global linuwu_commit         4483b6c38b9bb963ac9ada9ca476578e0c63cc08
%global linuwu_version        1.0^20261019git.4483b6c
# baseos/dkms-system76-io
%global s76io_commit          fc71f154ab8d9810f960ba171479c68c44737649
%global s76io_version         1.0.4^20241120git.fc71f15

# The modules built for a kernel (zfs: LTS kernels only), for %%build and
# %%install. As the subpackages: nct6687d, msi-ec, linuwu-sense and zfs on
# x86_64 only
%global modules_for %{expand:
modules_for() {
    echo nvidia-prod nvidia-nf xone openrazer hid-tmff2 hid-fanatecff new-lg4ff evdi r8125 system76-io
    if [ "%{_target_cpu}" = x86_64 ]; then
        echo nct6687d msi-ec linuwu-sense
        case "$1" in *.lts.*) echo zfs ;; esac
    fi
}
}

Name:           nobara-signed-kmods
Version:        1
Release:        39%{?dist}
Summary:        Nobara-signed kernel modules for the Easy Anti-Cheat kernel
License:        GPL-2.0-only AND GPL-2.0-or-later AND MIT AND CDDL-1.0 AND NVIDIA License
URL:            https://nobaraproject.org
ExclusiveArch:  x86_64 aarch64

Source0:        https://github.com/NVIDIA/open-gpu-kernel-modules/archive/refs/tags/%{nvidia_prod_version}.tar.gz#/open-gpu-kernel-modules-%{nvidia_prod_version}.tar.gz
Source1:        https://github.com/NVIDIA/open-gpu-kernel-modules/archive/refs/tags/%{nvidia_nf_version}.tar.gz#/open-gpu-kernel-modules-%{nvidia_nf_version}.tar.gz
Source2:        https://github.com/GloriousEggroll/xone/archive/%{xone_commit}/xone-%{xone_commit}.tar.gz
Source5:        https://github.com/openrazer/openrazer/releases/download/v%{openrazer_version}/openrazer-%{openrazer_version}.tar.xz
Source6:        https://github.com/Kimplul/hid-tmff2/archive/%{tmff2_commit}.tar.gz#/hid-tmff2-%{tmff2_commit}.tar.gz
Source7:        https://github.com/Kimplul/hid-tminit/archive/%{tminit_commit}.tar.gz#/hid-tminit-%{tminit_commit}.tar.gz
Source8:        https://github.com/gotzl/hid-fanatecff/archive/%{fanatecff_commit}.tar.gz#/hid-fanatecff-%{fanatecff_commit}.tar.gz
Source9:        https://github.com/berarma/new-lg4ff/archive/%{lg4ff_commit}.tar.gz#/new-lg4ff-%{lg4ff_commit}.tar.gz
Source10:       https://github.com/DisplayLink/evdi/archive/v%{evdi_version}.tar.gz#/evdi-%{evdi_version}.tar.gz
Source13:       https://github.com/awesometic/realtek-r8125-dkms/archive/refs/tags/%{r8125_version}-1.tar.gz#/realtek-r8125-dkms-%{r8125_version}-1.tar.gz
Source14:       https://github.com/Fred78290/nct6687d/archive/%{nct6687d_commit}.tar.gz#/nct6687d-%{nct6687d_commit}.tar.gz
# SHA-256 2a3c70d55a37cc71618a95a60e81ad66530201eb118d37741dc92efcf848c8b1, as
# in OpenZFS's signed zfs-%%{zfs_version}.sha256.asc
Source15:       https://github.com/openzfs/zfs/releases/download/zfs-%{zfs_version}/zfs-%{zfs_version}.tar.gz
Source16:       https://github.com/BeardOverflow/msi-ec/archive/%{msi_ec_commit}.tar.gz#/msi-ec-%{msi_ec_commit}.tar.gz
Source17:       https://github.com/0x7375646F/Linuwu-Sense/archive/%{linuwu_commit}.tar.gz#/linuwu-sense-%{linuwu_commit}.tar.gz
Source18:       https://github.com/pop-os/system76-io-dkms/archive/%{s76io_commit}.tar.gz#/system76-io-dkms-%{s76io_commit}.tar.gz

# Same patches as nvidia/prod/<version>/kmod
Patch100:       nvidia-prod-0001-nvidia-control-tunneled-PCIe-speed-during-active-epochs.patch
Patch101:       nvidia-prod-0002-add-CEC-support-via-DP-to-HDMI-dongles.patch
Patch102:       nvidia-prod-0003-fix-dp-add-Bigscreen-Beyond-VR-headset-to-WAR-databa.patch
Patch103:       nvidia-prod-0004-fix-dsc-use-VESA-DSC-1.1-RC-parameters-for-Bigscreen.patch
Patch104:       nvidia-prod-0005-fix-keep-the-VirtualMemory-in-DevMemoryTable-when-a-DMA-mapping-insert-fails.patch

# Same patches as nvidia/new-feature/<version>/kmod
Patch200:       nvidia-nf-0001-nvidia-control-tunneled-PCIe-speed-during-active-epochs.patch
Patch201:       nvidia-nf-0002-add-CEC-support-via-DP-to-HDMI-dongles.patch
Patch202:       nvidia-nf-0003-kernel-7.4-vma_is_hugetlb-and-drm-clients-fbdev-helper.patch
# Same patches as baseos/xone and baseos/openrazer
Patch300:       xone-0002-fix-wired-usb-reset-race-condition.patch
Patch500:       openrazer-device-support.patch
Patch501:       openrazer-lts-reset-resume.patch
# Drop rtltool (the SIOCRTLTOOL ioctl): it gives root raw writes to the NIC's
# PCI config space, MMIO, PHY, EEPROM and OCP registers, which lockdown
# exists to remove. It is also the only way to enable the DASH firmware
# buffer ioctls (rtk_enable_diag), which stay disabled without it
Patch600:       r8125-remove-rtltool.patch
# Drop msi-ec's debug mode (the debug parameter): its ec_set attribute gives
# root raw writes to every embedded controller register (same patch as
# baseos/dkms-msi-ec)
Patch700:       msi-ec-remove-debug.patch
# Fix linuwu-sense's state-file save error paths (an error pointer passed to
# kernel_write, and a double close), which crashed the kernel when /etc
# couldn't be written (same patch as baseos/dkms-linuwu-sense)
Patch800:       linuwu-sense-state-file-errors.patch
# Unregister system76-io's suspend notifier before taking the device lock in
# disconnect, which deadlocked when the board was unplugged while the system
# started to suspend (same patch as baseos/dkms-system76-io)
Patch900:       system76-io-pm-notifier-deadlock.patch
# evdi's own fixes for Linux 7.4, both newer than 1.15.1 (DisplayLink/evdi
# 67dfbede and 51748043): drm_fb_helper.h moved, and .reset became
# .atomic_create_state. Older kernels keep the existing code
Patch1000:      evdi-linux-7.4.patch

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  elfutils-libelf-devel
BuildRequires:  kmod
BuildRequires:  hostname
# dnf installs at most installonly_limit (3) kernels in one transaction, so
# builddep fails ("conflicting requests") with more kernel-devel packages.
# Only the newest kernel's is installed; %%prep downloads and unpacks the
# others (COPR builds have network access).
%{lua:
local last
for kver in rpm.expand("%{kernels}"):gmatch("%S+") do last = kver end
print("BuildRequires:  kernel-devel-uname-r = " .. last .. "\n")
}
BuildRequires:  dnf5
BuildRequires:  cpio

%description
Out-of-tree kernel modules built for specific Nobara Easy Anti-Cheat kernels
(kernel-eac), signed by the Nobara Secure Boot signer when the repository is
synced: the only out-of-tree modules kernel-eac loads.

%{lua:
-- One subpackage per module and kernel. The modules are installed in
-- updates/nobara/<dir>, which depmod prefers over DKMS and akmods in extra/.
-- lts_only: built for the LTS kernels only. x86_only: built on x86_64 only
-- (no aarch64 zfs-dkms package, x86 hardware drivers).
local modules = {
  { name = "nvidia-prod", dir = "nvidia-prod", epoch = rpm.expand("%{nvidia_epoch}"),
    version = rpm.expand("%{nvidia_prod_version}"),
    summary = "NVIDIA %{nvidia_prod_version} (production branch) kernel modules",
    extra = "Requires:       nvidia-kmod-common = %{nvidia_epoch}:%{nvidia_prod_version}\n" ..
            "Provides:       nvidia-kmod = %{nvidia_epoch}:%{nvidia_prod_version}\n" ..
            "Provides:       nvidia-signed-kmod-KVER = %{nvidia_epoch}:%{nvidia_prod_version}\n" ..
            "Conflicts:      kmod-nvidia-nf-signed-KVER\n" },
  { name = "nvidia-nf", dir = "nvidia-nf", epoch = rpm.expand("%{nvidia_epoch}"),
    version = rpm.expand("%{nvidia_nf_version}"),
    summary = "NVIDIA %{nvidia_nf_version} (new feature branch) kernel modules",
    extra = "Requires:       nvidia-kmod-common = %{nvidia_epoch}:%{nvidia_nf_version}\n" ..
            "Provides:       nvidia-kmod = %{nvidia_epoch}:%{nvidia_nf_version}\n" ..
            "Provides:       nvidia-signed-kmod-KVER = %{nvidia_epoch}:%{nvidia_nf_version}\n" ..
            "Conflicts:      kmod-nvidia-prod-signed-KVER\n" },
  { name = "xone", dir = "xone", version = rpm.expand("%{xone_version}"),
    -- 1-30 was published as 0.6.2.3, which is higher than the corrected 0.6.2
    epoch = "1",
    summary = "xone (Xbox One and Series X|S accessories) kernel modules",
    -- xone now loads before the in-tree xpad instead of blacklisting it, so
    -- xpad-noone isn't needed; the EAC kernels require its kmod while
    -- xpad-noone (which xone provides) is installed
    extra = "Requires:       xone >= %{xone_version}-%{xone_release}\n" ..
            "Provides:       kmod-xpad-noone-signed-KVER = 1-%{release}\n" ..
            "Obsoletes:      kmod-xpad-noone-signed-KVER < 1-%{release}\n" },
  { name = "openrazer", dir = "openrazer", version = rpm.expand("%{openrazer_version}"),
    summary = "OpenRazer (Razer devices) kernel modules",
    extra = "Requires:       openrazer-kernel-modules-dkms\n" },
  { name = "hid-tmff2", dir = "hid-tmff2", version = rpm.expand("%{tmff2_version}"),
    summary = "hid-tmff2 (Thrustmaster wheels force feedback) kernel modules",
    extra = "Requires:       hid-tmff2\n" },
  { name = "hid-fanatecff", dir = "hid-fanatecff", version = rpm.expand("%{fanatecff_version}"),
    summary = "hid-fanatecff (Fanatec wheels and pedals) kernel module",
    extra = "Requires:       hid-fanatecff\n" },
  { name = "new-lg4ff", dir = "new-lg4ff", version = rpm.expand("%{lg4ff_version}"),
    summary = "new-lg4ff (Logitech wheels force feedback) kernel module",
    extra = "Requires:       new-lg4ff\n" },
  { name = "evdi", dir = "evdi", version = rpm.expand("%{evdi_version}"),
    summary = "evdi (DisplayLink) kernel module",
    extra = "Requires:       displaylink = %{evdi_version}\n" },
  { name = "r8125", dir = "r8125", version = rpm.expand("%{r8125_version}"),
    summary = "Realtek r8125 (RTL8125 2.5GbE) kernel module",
    extra = "Requires:       dkms-r8125\n" },
  -- nct6687d has the nct6683 blacklist and the modules-load.d entry
  { name = "nct6687d", dir = "nct6687d", version = rpm.expand("%{nct6687d_version}"),
    summary = "nct6687d (Nuvoton NCT6687-R sensors) kernel module", x86_only = true,
    extra = "Requires:       nct6687d\n" },
  -- Replaces the kernel's own msi-ec (updates/ is searched first)
  { name = "msi-ec", dir = "msi-ec", version = rpm.expand("%{msi_ec_version}"),
    summary = "msi-ec (MSI laptop embedded controller) kernel module", x86_only = true,
    extra = "Requires:       dkms-msi-ec\n" },
  -- dkms-linuwu-sense blacklists acer_wmi and saves the settings at shutdown
  { name = "linuwu-sense", dir = "linuwu-sense", version = rpm.expand("%{linuwu_version}"),
    summary = "Linuwu-Sense (Acer Predator and Nitro laptops) kernel module", x86_only = true,
    extra = "Requires:       dkms-linuwu-sense\n" },
  -- Thelio desktops, including the aarch64 Thelio Astra
  { name = "system76-io", dir = "system76-io", version = rpm.expand("%{s76io_version}"),
    summary = "system76-io (System76 Thelio Io board fan control) kernel modules",
    extra = "Requires:       dkms-system76-io\n" },
  { name = "zfs", dir = "zfs", version = rpm.expand("%{zfs_version}"), lts_only = true, x86_only = true,
    summary = "OpenZFS (zfs and spl) kernel modules",
    extra = "Requires:       zfs-dkms\n" },
}
local x86 = rpm.expand("%{_target_cpu}") == "x86_64"
for kver in rpm.expand("%{kernels}"):gmatch("%S+") do
  for _, m in ipairs(modules) do
    if m.lts_only and not kver:find(".lts.", 1, true) then goto continue end
    if m.x86_only and not x86 then goto continue end
    local pkg = "kmod-" .. m.name .. "-signed-" .. kver
    local extra = m.extra:gsub("KVER", kver)
    print(rpm.expand(
      "%package -n " .. pkg .. "\n" ..
      "Summary:        " .. m.summary .. " for kernel " .. kver .. "\n" ..
      (m.epoch and ("Epoch:          " .. m.epoch .. "\n") or "") ..
      "Version:        " .. m.version .. "\n" ..
      "Requires:       kernel-uname-r = " .. kver .. "\n" ..
      "Requires(post): kmod\n" ..
      "Requires(postun): kmod\n" ..
      extra ..
      "%description -n " .. pkg .. "\n" ..
      m.summary .. " for the Easy Anti-Cheat kernel " .. kver .. ", signed by\n" ..
      "Nobara: the only out-of-tree modules that kernel loads.\n" ..
      "%post -n " .. pkg .. "\n" ..
      "/usr/sbin/depmod -a " .. kver .. " || :\n" ..
      "%postun -n " .. pkg .. "\n" ..
      "[ -d /lib/modules/" .. kver .. "/kernel ] && /usr/sbin/depmod -a " .. kver .. " || :\n" ..
      "%files -n " .. pkg .. "\n" ..
      "%dir /lib/modules/" .. kver .. "/updates/nobara\n" ..
      "/lib/modules/" .. kver .. "/updates/nobara/" .. m.dir .. "\n"))
    ::continue::
  end
end
}

%prep
%setup -q -c -T
mkdir nvidia-prod nvidia-nf xone openrazer hid-tmff2 hid-fanatecff new-lg4ff evdi r8125 nct6687d msi-ec linuwu-sense system76-io zfs
tar -xf %{SOURCE0} -C nvidia-prod --strip-components=1
tar -xf %{SOURCE1} -C nvidia-nf --strip-components=1
tar -xf %{SOURCE2} -C xone --strip-components=1
find xone -type f -name '*.c' -exec sed -i 's/#VERSION#/%{xone_version}-%{xone_release}/' {} +
tar -xf %{SOURCE5} -C openrazer --strip-components=1
tar -xf %{SOURCE6} -C hid-tmff2 --strip-components=1
rm -rf hid-tmff2/deps/hid-tminit
mkdir -p hid-tmff2/deps/hid-tminit
tar -xf %{SOURCE7} -C hid-tmff2/deps/hid-tminit --strip-components=1
tar -xf %{SOURCE8} -C hid-fanatecff --strip-components=1
tar -xf %{SOURCE9} -C new-lg4ff --strip-components=1
tar -xf %{SOURCE10} -C evdi --strip-components=1
tar -xf %{SOURCE13} -C r8125 --strip-components=1
tar -xf %{SOURCE14} -C nct6687d --strip-components=1
tar -xf %{SOURCE15} -C zfs --strip-components=1
tar -xf %{SOURCE16} -C msi-ec --strip-components=1
tar -xf %{SOURCE17} -C linuwu-sense --strip-components=1
tar -xf %{SOURCE18} -C system76-io --strip-components=1
# Upstream's Makefile installs and signs; build the module alone
echo 'obj-m := linuwu_sense.o' > linuwu-sense/src/Kbuild
echo 'obj-m := system76-io.o system76-thelio-io.o' > system76-io/Kbuild
# The same options as rpm's %%patch, so the patches apply as in their own specs
apply() { %{__patch} -p1 -s --fuzz=2 --no-backup-if-mismatch -f -d "$1" -i "$2"; }
for p in %{P:100} %{P:101} %{P:102} %{P:103} %{P:104}; do apply nvidia-prod $p; done
for p in %{P:200} %{P:201} %{P:202}; do apply nvidia-nf $p; done
apply xone %{P:300}
apply openrazer %{P:500}
apply openrazer %{P:501}
apply r8125 %{P:600}
apply msi-ec %{P:700}
apply linuwu-sense %{P:800}
apply system76-io %{P:900}
apply evdi %{P:1000}
# kernel-devel of the kernels not installed by BuildRequires (see there)
mkdir -p kdevel-rpms kdevel
for kver in %{kernels}; do
    [ -d /usr/src/kernels/$kver ] && continue
    dnf5 download -q --destdir=kdevel-rpms "kernel-devel-uname-r = $kver"
    ls kdevel-rpms/*-$kver.rpm >/dev/null
done
for r in kdevel-rpms/*.rpm; do
    [ -e "$r" ] || continue
    rpm2cpio "$r" | (cd kdevel && cpio -idm --quiet)
done

%build
%{modules_for}
for kver in %{kernels}; do
    kdir=/usr/src/kernels/$kver
    [ -d $kdir ] || kdir=$PWD/kdevel/usr/src/kernels/$kver
    for m in $(modules_for $kver); do
        rm -rf "build-$kver/$m"
        mkdir -p "build-$kver"
        cp -a "$m" "build-$kver/$m"
    done
    pushd "build-$kver"
    for m in $(modules_for $kver); do
        case $m in
            nvidia-prod|nvidia-nf)
                make -C $m %{?_smp_mflags} SYSSRC=$kdir KERNEL_UNAME=$kver modules ;;
            # All the wireless dongles on xone_mtnet, as in baseos/xone
            xone) make %{?_smp_mflags} -C $kdir M=$PWD/xone XONE_MTNET=1 modules ;;
            openrazer) make %{?_smp_mflags} -C $kdir M=$PWD/openrazer/driver modules ;;
            hid-tmff2) make %{?_smp_mflags} -C hid-tmff2 KDIR=$kdir ;;
            evdi) make %{?_smp_mflags} -C $kdir M=$PWD/evdi/module modules ;;
            r8125|linuwu-sense) make %{?_smp_mflags} -C $kdir M=$PWD/$m/src modules ;;
            zfs)
                # As zfs-dkms (scripts/dkms.mkconf): only the kernel modules
                pushd zfs
                ./configure --disable-dependency-tracking --prefix=/usr --with-config=kernel \
                    --with-linux=$kdir --with-linux-obj=$kdir
                make %{?_smp_mflags}
                popd
                ;;
            *) make %{?_smp_mflags} -C $kdir M=$PWD/$m modules ;;
        esac
    done
    popd
done

%install
%{modules_for}
for kver in %{kernels}; do
    b="build-$kver"
    d=%{buildroot}/lib/modules/$kver/updates/nobara
    for m in $(modules_for $kver); do
        install -d $d/$m
        case $m in
            nvidia-prod|nvidia-nf) install -m 0644 $b/$m/kernel-open/*.ko $d/$m/ ;;
            xone|system76-io) install -m 0644 $b/$m/*.ko $d/$m/ ;;
            openrazer) install -m 0644 $b/openrazer/driver/*.ko $d/openrazer/ ;;
            hid-tmff2) install -m 0644 $b/hid-tmff2/hid-tmff-new.ko $b/hid-tmff2/deps/hid-tminit/*.ko $d/hid-tmff2/ ;;
            hid-fanatecff) install -m 0644 $b/hid-fanatecff/hid-fanatec.ko $d/hid-fanatecff/ ;;
            # As dkms-new-lg4ff: it replaces the in-kernel hid-logitech
            new-lg4ff) install -m 0644 $b/new-lg4ff/hid-logitech-new.ko $d/new-lg4ff/hid-logitech.ko ;;
            evdi) install -m 0644 $b/evdi/module/evdi.ko $d/evdi/ ;;
            r8125) install -m 0644 $b/r8125/src/r8125.ko $d/r8125/ ;;
            nct6687d) install -m 0644 $b/nct6687d/nct6687.ko $d/nct6687d/ ;;
            msi-ec) install -m 0644 $b/msi-ec/msi-ec.ko $d/msi-ec/ ;;
            linuwu-sense) install -m 0644 $b/linuwu-sense/src/linuwu_sense.ko $d/linuwu-sense/ ;;
            zfs) install -m 0644 $b/zfs/module/zfs.ko $b/zfs/module/spl.ko $d/zfs/ ;;
        esac
    done
done
# Unsigned and uncompressed: secureboot/sb-resign.sh signs them at repo sync
find %{buildroot}/lib/modules -name '*.ko' -exec strip --strip-debug {} +

%changelog
* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-39
- Build for kernel-eac 7.4.0-204 and 6.18.71-201

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-38
- xone: fork 04912ba, matching baseos/xone 0.6.2-9: works around a kernel crash
  when waking up with a dongle that xone_mtnet doesn't run on; kmod-xone-signed
  requires xone >= 0.6.2-9

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-37
- xone: fork e7c4505, matching baseos/xone 0.6.2-8: fixes the dongle not coming
  back if the system sleeps again right after waking up; kmod-xone-signed
  requires xone >= 0.6.2-8

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-36
- xone: fork accdff0, matching baseos/xone 0.6.2-7: fixes headset audio cutting
  out and controllers disconnecting with xone_mtnet; kmod-xone-signed requires
  xone >= 0.6.2-7

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-35
- nvidia-nf: build on Linux 7.4 on aarch64, too

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-34
- evdi: build on Linux 7.4, with upstream's fixes

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-33
- Build for kernel-eac 7.4.0-203 and 6.18.71-200

* Thu Dec 31 2026 Nobara Project <support@nobaraproject.org> - 1-32
- nvidia-prod: add NVIDIA/open-gpu-kernel-modules#1542, matching
  nvidia/prod/620.85.02/kmod 3:620.85.02-2 (rpm-sources#712)
- Mainline kernels: drop 7.3.4-202, add 7.4.0-202 (from rpm-sources#720)
- nvidia-nf: build on Linux 7.4, matching nvidia/new-feature/615.78.08/kmod
  3:615.78.08-2

* Wed Dec 30 2026 Nobara Project <support@nobaraproject.org> - 1-31
- xone: version 0.6.2 (fork a32c98b), matching baseos/xone 0.6.2-5, built with
  XONE_MTNET=1, as the fork now defaults to xone_dongle; kmod-xone-signed
  requires xone >= 0.6.2-5, and has an epoch, as 1-30 had 0.6.2.3 by mistake

* Tue Dec 29 2026 Nobara Project <support@nobaraproject.org> - 1-30
- xone: version 0.6.2.3 (fork fb88565), matching baseos/xone 0.6.2.3-1: fixes
  from the upstream PR review; kmod-xone-signed requires xone >= 0.6.2.3-1

* Tue Dec 29 2026 Nobara Project <support@nobaraproject.org> - 1-29
- xone: version 0.6.2.2 (fork 4e7c9f0), matching baseos/xone 0.6.2.2-1: fixes
  from the upstream PR review; kmod-xone-signed requires xone >= 0.6.2.2-1

* Tue Dec 29 2026 Nobara Project <support@nobaraproject.org> - 1-28
- openrazer: version 3.12.5, matching baseos/openrazer 3.12.5-1; the patches
  are unchanged

* Tue Dec 29 2026 Nobara Project <support@nobaraproject.org> - 1-27
- Drop xpad-noone: xone now loads xone_wired before the in-tree xpad instead
  of blacklisting it. kmod-xone-signed provides and obsoletes
  kmod-xpad-noone-signed for its kernel, so the EAC kernels that require it
  while xpad-noone is installed (xone 0.6.2.1-2 provides it) stay
  installable, and requires xone >= 0.6.2.1-2

* Tue Dec 29 2026 Nobara Project <support@nobaraproject.org> - 1-26
- xone: version 0.6.2.1 (fork e0e8417), matching baseos/xone 0.6.2.1-1: the
  built-in dongles run on mt76x2u and xone_mtnet too; kmod-xone-signed
  requires xone >= 0.6.2.1-1

* Tue Dec 29 2026 Nobara Project <support@nobaraproject.org> - 1-25
- xone: version 0.6.2 (fork 53577e0), matching baseos/xone 0.6.2-1: rebased
  onto upstream xone 0.6.2, with the wired reset patch ported to it;
  kmod-xone-signed requires xone >= 0.6.2-1

* Sun Dec 20 2026 LionHeartP <LionHeartP@proton.me> - 1-26
- Build for kernel-eac 7.3.10-200

* Tue Dec 15 2026 LionHeartP <LionHeartP@proton.me> - 1-25
- Build for kernel-eac 7.3.9-200

* Wed Dec 09 2026 Nobara Project <support@nobaraproject.org> - 1-24
- xone: fork 61cf6d1, matching baseos/xone 0.5.8.4-4 (the setup script no longer
  runs twice at once when the dongle is plugged in with Wi-Fi off); the
  module code is unchanged; kmod-xone-signed requires xone >= 0.5.8.4-4

* Wed Dec 09 2026 Nobara Project <support@nobaraproject.org> - 1-23
- xone: fork 52f1224, matching baseos/xone 0.5.8.4-3 (the dongle comes back
  after Wi-Fi is turned off, rpm-sources#690); the module code is unchanged
- kmod-xone-signed requires xone >= 0.5.8.4-3, so EAC kernels get that fix
  (it's in xone's udev rule and setup script)

* Tue Dec 08 2026 Nobara Project <support@nobaraproject.org> - 1-22
- Rebuild NVIDIA 620.85.02 (and the other modules) for every kernel-eac
  that still had 620.70.06 modules: 7.3.4-200 to 7.3.8-200 and 6.18.60-202
  to 6.18.66-200. 1-21 built only 7.3.8-201 and 6.18.66-201, so an installed
  older kernel-eac kept requiring nvidia-kmod-common 620.70.06 and blocked
  the 620.85.02 driver update.
- Install only the newest kernel's kernel-devel as a BuildRequires and
  download and unpack the others in %%prep: dnf's installonly_limit (3) made
  builddep fail with "conflicting requests" for more kernels.

* Mon Dec 07 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-21
- Build for kernel-eac 7.3.8-201 and 6.18.66-201
- Add system76-io %{s76io_version} (System76 Thelio Io board fan control:
  system76-io and system76-thelio-io), as baseos/dkms-system76-io, with its
  disconnect deadlock against the suspend notifier fixed
- NVIDIA production branch 620.85.02, with nvidia/prod/620.85.02/kmod's
  refreshed patches. The Linux 7.3 PCI sysfs config patch is dropped:
  upstream removed nv_get_pci_sysfs_config()

* Tue Dec 01 2026 LionHeartP <LionHeartP@proton.me> - 1-19
- Build for kernel-eac 7.3.7-200

* Mon Nov 23 2026 LionHeartP <LionHeartP@proton.me> - 1-18
- Build for kernel-eac 7.3.6-200

* Wed Nov 18 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-17
- xone: version 0.5.8.4 (fork 9f96cb5), matching baseos/xone: the old
  dongle (045e:02e6) runs on mt76x2u and xone_mtnet too, xone_mtnet
  syncs the dongle's MAC and BSSID registers so pairing works, and waits
  for the post-resume re-probe before the next suspend

* Tue Nov 17 2026 LionHeartP <LionHeartP@proton.me> - 1-17
- Build for kernel-eac 7.3.5-200

* Sat Nov 14 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-16
- Build for kernel-eac 7.3.4-202 and 6.18.60-204 (aarch64 platform drivers)

* Fri Nov 13 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-14
- NVIDIA production branch 620.70.06, with nvidia/prod/620.70.06/kmod's
  patches: tunneled PCIe speed, CEC over DP-to-HDMI dongles, the Bigscreen
  Beyond DP and DSC fixes, and opening the PCI sysfs config file through
  init's root on Linux 7.3 (kthreads start in an empty nullfs there, so
  runtime D3 stayed disabled)
- Build for kernel-eac 7.3.4-201 and 6.18.60-203
- Build on aarch64 too, for the aarch64 kernel-eac (Secure Boot signed from
  7.3.4-201 and 6.18.60-203): NVIDIA (prod and new feature), xone,
  xpad-noone, openrazer, hid-tmff2, hid-fanatecff, new-lg4ff, evdi and r8125.
  zfs stays x86_64 only (no aarch64 zfs-dkms), as do the x86 hardware
  drivers nct6687d, msi-ec and linuwu-sense

* Thu Nov 12 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-12
- Add linuwu-sense %{linuwu_version} (Acer Predator and Nitro laptops, a
  fork of acer-wmi), as baseos/dkms-linuwu-sense, with its state-file save
  error paths fixed

* Thu Nov 12 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-11
- Add msi-ec %{msi_ec_version} (MSI laptops' embedded controller), as
  baseos/dkms-msi-ec, replacing the kernel's own msi-ec. Its debug mode is
  removed: the ec_set attribute gave root raw writes to every embedded
  controller register

* Wed Nov 11 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-9
- xone: version 0.5.8.3 (fork ea58108), matching baseos/xone: xone_mtnet
  turns controllers off before system sleep and after 15 minutes idle
  (idle_poweroff toggle)

* Wed Nov 11 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-8
- xone: version 0.5.8.2 (fork ad0d17e), matching baseos/xone: xone_mtnet
  no longer enables wakeup on the USB root hub, which let other devices on
  the bus (e.g. a laptop webcam) wake the system as soon as it suspended

* Tue Nov 10 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-7
- xone: version 0.5.8.1, matching baseos/xone (same source), with
  MODULE_VERSION filled in instead of "#VERSION#"

* Tue Nov 10 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-6
- xone: build from the GloriousEggroll/xone fork (same commit as baseos/xone
  0.5.8-4), which adds xone_mtnet with wake on wireless and moves the new
  dongle (045e:02fe) off Microsoft's firmware; require xone >= 0.5.8-4 for
  its udev rule and modprobe changes

* Thu Nov 05 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-5
- r8125: remove rtltool (the SIOCRTLTOOL ioctl), which gives root raw access
  to the NIC's PCI config space and registers

* Wed Nov 04 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-4
- Build for kernel-eac 7.3.1-202 and 6.18.60-200, the first signed by the
  Nobara EAC hierarchy; sb-resign.sh signs the modules with the Nobara EAC signer
- Add zfs %{zfs_version} (as OpenZFS's zfs-dkms), for the LTS kernels only

* Mon Nov 02 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-3
- Build for kernel-eac 7.3.1-201 and 6.18.55-202
- Add nct6687d (as Terra's DKMS/akmod package)

* Mon Nov 02 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-2
- Add hid-tmff2, hid-fanatecff and new-lg4ff (as Terra's DKMS/akmod packages),
  evdi (DisplayLink) and r8125

* Mon Nov 02 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1-1
- Initial package: NVIDIA %{nvidia_prod_version} and %{nvidia_nf_version}, xone,
  xpad-noone and OpenRazer modules for the Easy Anti-Cheat kernels (kernel-eac),
  signed at repo sync
