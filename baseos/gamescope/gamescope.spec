%global libliftoff_minver 0.5.0

# OpenGamingCollective's fork, the gamescope Bazzite ships (Terra's
# terra-gamescope). It succeeds the ChimeraOS/Bazzite patch set this package
# used to carry, and is based on upstream 3.17.0.
%global ogc_tag 3.17.0-ogc1
%global ogc_rel %(t=%{ogc_tag}; echo ${t##*-})
%global _default_patch_fuzz 2

Name:           gamescope
Version:        %(t=%{ogc_tag}; echo ${t%%-*})
Release:        2.%{ogc_rel}%{?dist}
Summary:        Micro-compositor for video games on Wayland

License:        BSD
URL:            https://github.com/OpenGamingCollective/gamescope

# Create stb.pc to satisfy dependency('stb')
Source0:        stb.pc
# Asus ROG Flow Z13 panel profile, from the ChimeraOS/Bazzite patch set this
# package carried before; the OGC fork does not have it.
Source1:        asus.z13.lcd.lua

# From Fedora, by way of Terra: build with the system's stb and glm
Patch1:         Use-system-stb-glm.patch

# Frame pacing and frame limiter fixes from upstream ValveSoftware/gamescope,
# newer than 3.17.0-ogc1 (SteamOS 3.9.7/3.9.8). Upstream commits:
# 309eee74f9: games below the refresh rate on 240 Hz and faster displays
Patch2:         vblankmanager-fixed-refresh-wakeup-after-previous-vblank.patch
# 4c2ed60083: a swapchain acquire fence leaked on every swapchain remake
Patch3:         rendervulkan-create-swapchain-acquire-fence-once.patch
# 37c1d3f69e: --framerate-limit was dropped after the first frame
Patch4:         steamcompmgr-keep-framerate-limit-across-refresh-cycle-updates.patch
# b1cc416f92: frames whose fence had already signaled showed a refresh late
# (rebased: 3.17.0-ogc1 has no subsurface commit queue)
Patch5:         steamcompmgr-import-commits-before-done-commits.patch
# a0e8076aca: gamescope hung or crashed closing the KMS device on exit
# (Switch to Desktop), leaving the display stuck
Patch6:         wlserver-hold-wlserver-lock-while-closing-kms-device.patch

BuildRequires:  meson >= 0.54.0
BuildRequires:  ninja-build
BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  glm-devel
BuildRequires:  google-benchmark-devel
BuildRequires:  pkgconfig(catch2-with-main)
BuildRequires:  lcms2-devel
BuildRequires:  libXmu-devel
BuildRequires:  libXcursor-devel
BuildRequires:  libeis-devel
BuildRequires:  pixman-devel
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pkgconfig(pixman-1) >= 0.42.0
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xrender)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xxf86vm)
BuildRequires:  pkgconfig(xtst)
BuildRequires:  pkgconfig(xres)
BuildRequires:  pkgconfig(libdrm) >= 2.4.113
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-server) >= 1.21
BuildRequires:  pkgconfig(wayland-protocols) >= 1.41
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libavif)
# Use subproject wlroots -- per discussion with valve/joshie
#BuildRequires:  pkgconfig(wlroots-0.18)
BuildRequires:  (pkgconfig(libliftoff) >= %{libliftoff_minver} with pkgconfig(libliftoff) < 0.6)
BuildRequires:  pkgconfig(libcap)
BuildRequires:  pkgconfig(hwdata)
BuildRequires:  spirv-headers-devel
BuildRequires:  luajit-devel
# Enforce the the minimum EVR to contain fixes for all of:
# CVE-2021-28021 CVE-2021-42715 CVE-2021-42716 CVE-2022-28041 CVE-2023-43898
# CVE-2023-45661 CVE-2023-45662 CVE-2023-45663 CVE-2023-45664 CVE-2023-45666
# CVE-2023-45667
BuildRequires:  stb_image-devel >= 2.28^20231011gitbeebb24-12
# Header-only library: -static is for tracking per guidelines
BuildRequires:  stb_image-static
BuildRequires:  stb_image_resize-devel
BuildRequires:  stb_image_resize-static
BuildRequires:  stb_image_write-devel
BuildRequires:  stb_image_write-static
BuildRequires:  /usr/bin/glslangValidator
BuildRequires:  libdecor-devel
BuildRequires:  libXdamage-devel
BuildRequires:  xorg-x11-server-Xwayland-devel
BuildRequires:  git

# Needed for building wlroots since we don't use fedora's
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(gbm) >= 17.1.0
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(libinput) >= 1.21.0
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(x11-xcb)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-errors)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-renderutil)
BuildRequires:  pkgconfig(xwayland)

# libliftoff hasn't bumped soname, but API/ABI has changed for 0.2.0 release
Requires:       libliftoff%{?_isa} >= %{libliftoff_minver}
Requires:       xorg-x11-server-Xwayland
Requires:       gamescope-libs = %{version}-%{release}
%ifarch x86_64
Requires:       gamescope-libs(x86-32) = %{version}-%{release}
%endif
Recommends:     mesa-dri-drivers
Recommends:     mesa-vulkan-drivers

%description
%{name} is the micro-compositor optimized for running video games on Wayland.

%package libs
Summary:	libs for %{name}
%description libs
%summary

%prep
git clone %{URL}
cd gamescope
git checkout %{ogc_tag}
git submodule update --init --recursive
mkdir -p pkgconfig
cp %{SOURCE0} pkgconfig/stb.pc

# Replace spirv-headers include with the system directory
sed -i 's^../thirdparty/SPIRV-Headers/include/spirv/^/usr/include/spirv/^' src/meson.build

%autopatch -p1

%build
cd gamescope
export PKG_CONFIG_PATH=pkgconfig
%meson \
    -Davif_screenshots=enabled \
    -Dbenchmark=enabled \
    -Ddrm_backend=enabled \
    -Denable_gamescope=true \
    -Denable_gamescope_wsi_layer=true \
    -Denable_openvr_support=true \
    -Dforce_fallback_for=vkroots,wlroots,libliftoff \
    -Dinput_emulation=enabled \
    -Dpipewire=enabled \
    -Drt_cap=enabled \
    -Dsdl2_backend=enabled
%meson_build

%install
cd gamescope
%meson_install --skip-subprojects
install -m 644 %{SOURCE1} %{buildroot}%{_datadir}/gamescope/scripts/00-gamescope/displays/

%files
%license gamescope/LICENSE
%doc gamescope/README.md
%caps(cap_sys_nice=eip) %{_bindir}/gamescope
%{_bindir}/gamescopectl
%{_bindir}/gamescopestream
%{_bindir}/gamescopereaper
%{_bindir}/gamescope-type
%{_datadir}/gamescope

%files libs
%{_libdir}/libVkLayer_FROG_gamescope_wsi_*.so
%{_datadir}/vulkan/implicit_layer.d/VkLayer_FROG_gamescope_wsi.*.json

%changelog
