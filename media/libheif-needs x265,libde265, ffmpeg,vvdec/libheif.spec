%global somajor 1
# this is used for breaking a self-dependency on build:
# libheif BuildRequires: pkgconfig(sdl2) == sdl2-compat-devel
# sdl2-compat-devel -> sdl2-compat -> SDL3 -> libdecor -> gtk3
# -> gtk-update-icon-cache -> gdk-pixbuf2 -> glycin-libs -> glycin-loaders -> libheif
%bcond bootstrap 0

%if 0%{?rhel} && 0%{?rhel} <= 9
%bcond av1 0
%else
%bcond av1 1
%endif

# pixbuf loader removed originally in commit
# d6b92efe1f1495dcc7019c83b4f97e6830434427
%if 0%{?rhel} && 0%{?rhel} <= 10
%bcond pixbuf_loader 1
%else
%bcond pixbuf_loader 0
%endif

# Fedora's libheif build plus the codec plugins of libheif-freeworld (H.264,
# HEVC and VVC). This replaces Fedora's libheif, which is excluded from the
# Fedora base repositories.
Name:           libheif
Version:        1.23.7
# Above Fedora's release, so this build wins even if its libheif is not excluded.
Release:        2%{?dist}
Summary:        HEIF and AVIF file format decoder and encoder

License:        LGPL-3.0-or-later and MIT
URL:            https://github.com/strukturag/libheif
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Fix multilib issues: PLUGIN_DIRECTORY is derived from CMAKE_INSTALL_LIBDIR, the
# macro has exactly one user, get_plugin_paths() in libheif/init.cc, which is internal
# to the library, so pass it as a private compile definition instead of exporting it in
# a public header.
Patch0:         libheif-multilib-plugin-dir.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(aom)
BuildRequires:  pkgconfig(dav1d)
BuildRequires:  pkgconfig(libbrotlidec)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(libopenjp2)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libtiff-4)
BuildRequires:  pkgconfig(openjph) >= 0.18.0
%if !%{with bootstrap}
BuildRequires:  pkgconfig(sdl2)
%endif
BuildRequires:  pkgconfig(zlib)
%ifnarch %{ix86}
# openh264 is not available for i686, see:
# https://bugzilla.redhat.com/show_bug.cgi?id=2393742
BuildRequires:  pkgconfig(openh264)
%endif
# Codecs from libheif-freeworld
BuildRequires:  cmake(vvdec)
BuildRequires:  cmake(vvenc)
BuildRequires:  pkgconfig(libde265)
BuildRequires:  pkgconfig(x264)
BuildRequires:  pkgconfig(x265)

%if %{with av1}
BuildRequires:  pkgconfig(libsharpyuv)
BuildRequires:  pkgconfig(rav1e)
BuildRequires:  pkgconfig(SvtAv1Enc)
%endif

%if %{without pixbuf_loader}
Obsoletes:      heif-pixbuf-loader < 1.20.2-5
%endif

# The codec plugins of libheif-freeworld (and the older libheif-hevc) are part
# of this package.
Obsoletes:      libheif-freeworld < %{version}-%{release}
Provides:       libheif-freeworld = %{version}-%{release}
Provides:       libheif-freeworld%{?_isa} = %{version}-%{release}
Obsoletes:      libheif-hevc < %{version}-%{release}
Provides:       libheif-hevc = %{version}-%{release}
Provides:       libheif-hevc%{?_isa} = %{version}-%{release}

Recommends:     %{name}-ffmpeg%{_isa}

%description
libheif is an ISO/IEC 23008-12:2017 HEIF and AVIF (AV1 Image File Format)
file format decoder and encoder.

This build includes support for H.264, HEVC and VVC-encoded HEIC files.

%files
%license COPYING
%doc README.md
%{_libdir}/%{name}.so.%{somajor}{,.*}
%dir %{_libdir}/%{name}
%{_libdir}/%{name}/%{name}-aomdec.so
%{_libdir}/%{name}/%{name}-aomenc.so
%{_libdir}/%{name}/%{name}-dav1d.so
%{_libdir}/%{name}/%{name}-j2kdec.so
%{_libdir}/%{name}/%{name}-j2kenc.so
%{_libdir}/%{name}/%{name}-jpegdec.so
%{_libdir}/%{name}/%{name}-jpegenc.so
%{_libdir}/%{name}/%{name}-jphenc.so
%{_libdir}/%{name}/%{name}-libde265.so
%{_libdir}/%{name}/%{name}-vvdec.so
%{_libdir}/%{name}/%{name}-vvenc.so
%{_libdir}/%{name}/%{name}-x264.so
%{_libdir}/%{name}/%{name}-x265.so
%ifnarch %{ix86}
%{_libdir}/%{name}/%{name}-openh264dec.so
%endif
%if %{with av1}
%{_libdir}/%{name}/%{name}-rav1e.so
%{_libdir}/%{name}/%{name}-svtenc.so
%endif

# ----------------------------------------------------------------------

%if !%{with bootstrap}
%package        ffmpeg
Summary:        FFmpeg plugin that enables hardware accelerated decoding of HEIF files
License:        MIT
BuildRequires:  pkgconfig(libavcodec)
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Conflicts:      %{name} < 1.23.4-5
Obsoletes:      %{name} < 1.23.4-5

%description    ffmpeg
The FFMPEG decoding plugin is an alternative decoder for all HEIF codecs and
can make use of hardware decoders.

%files ffmpeg
%{_libdir}/%{name}/%{name}-ffmpegdec.so
%endif

# ----------------------------------------------------------------------

%if %{with pixbuf_loader}
%if !%{with bootstrap}
%package -n     heif-pixbuf-loader
Summary:        HEIF image loader for GTK+ applications
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       gdk-pixbuf2%{?_isa}

%description -n heif-pixbuf-loader
This package provides a plugin to load HEIF files in GTK+ applications.

%files -n heif-pixbuf-loader
%{_libdir}/gdk-pixbuf-2.0/*/loaders/libpixbufloader-heif.so
%endif
%endif

# ----------------------------------------------------------------------

%package        tools
Summary:        Tools for manipulating HEIF files
License:        MIT
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       shared-mime-info

%description    tools
This package provides tools for manipulating HEIF files.

%files tools
%{_bindir}/heif-*
%{_mandir}/man1/heif-*
%{_datadir}/thumbnailers/heif.thumbnailer

# ----------------------------------------------------------------------

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%files devel
%{_includedir}/%{name}/
%{_libdir}/cmake/%{name}/
%{_libdir}/pkgconfig/%{name}.pc
%{_libdir}/%{name}.so

# ----------------------------------------------------------------------


%prep
%autosetup -p1
rm -rf third-party/


%build
# The LTO links of the test programs need a lot of memory, especially in
# emulated aarch64 builds: run at most one build job per 4 GiB of RAM, and
# let each link use 2 LTO jobs instead of one per CPU.
%constrain_build -m 4096
%define _lto_cflags -flto=2 -ffat-lto-objects
%cmake \
 -GNinja \
 -DBUILD_SHARED_LIBS=ON \
 -DBUILD_TESTING=ON \
 -DCMAKE_COMPILE_WARNING_AS_ERROR=OFF \
 -DENABLE_PLUGIN_LOADING=ON \
 -DPLUGIN_DIRECTORY=%{_libdir}/%{name} \
 -DWITH_AOM_DECODER=ON \
 -DWITH_AOM_DECODER_PLUGIN=ON \
 -DWITH_AOM_ENCODER=ON \
 -DWITH_AOM_ENCODER_PLUGIN=ON \
 -DWITH_DAV1D=ON \
 -DWITH_DAV1D_PLUGIN=ON \
 -DWITH_EXAMPLES=ON \
%if !%{with bootstrap}
 -DWITH_FFMPEG_DECODER=ON \
 -DWITH_FFMPEG_DECODER_PLUGIN=ON \
%endif
 -DWITH_JPEG_DECODER=ON \
 -DWITH_JPEG_DECODER_PLUGIN=ON \
 -DWITH_JPEG_ENCODER=ON \
 -DWITH_JPEG_ENCODER_PLUGIN=ON \
 -DWITH_LIBDE265=ON \
 -DWITH_LIBDE265_PLUGIN=ON \
 -DWITH_LIBSHARPYUV=ON \
 -DWITH_OpenJPEG_DECODER=ON \
 -DWITH_OpenJPEG_DECODER_PLUGIN=ON \
 -DWITH_OpenJPEG_ENCODER=ON \
 -DWITH_OpenJPEG_ENCODER_PLUGIN=ON \
 -DWITH_OPENJPH_ENCODER=ON \
 -DWITH_OPENJPH_ENCODER_PLUGIN=ON \
%ifnarch %{ix86}
 -DWITH_OpenH264_DECODER=ON \
 -DWITH_OpenH264_DECODER_PLUGIN=ON \
%endif
%if %{with av1}
 -DWITH_RAV1E=ON \
 -DWITH_RAV1E_PLUGIN=ON \
 -DWITH_SvtEnc=ON \
 -DWITH_SvtEnc_PLUGIN=ON \
%endif
 -DWITH_VVDEC=ON \
 -DWITH_VVDEC_PLUGIN=ON \
 -DWITH_VVENC=ON \
 -DWITH_VVENC_PLUGIN=ON \
 -DWITH_X264=ON \
 -DWITH_X264_PLUGIN=ON \
 -DWITH_X265=ON \
 -DWITH_X265_PLUGIN=ON \
%if %{with bootstrap}
 -DWITH_EXAMPLE_HEIF_VIEW=OFF \
%endif
 -DWITH_UNCOMPRESSED_CODEC=ON \
%if %{without pixbuf_loader}
 -DWITH_GDK_PIXBUF=OFF \
%endif
 -Wno-dev

%cmake_build


%install
%cmake_install


%check
%ctest


%changelog
* Fri Dec 04 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1.23.7-2
- Build the full libheif (Fedora's spec) with the libheif-freeworld codec
  plugins, replacing Fedora's libheif
- Obsolete libheif-freeworld and libheif-hevc

* Mon Nov 23 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1.23.7-1
- update to 1.23.7 to match libheif
- limit parallel build jobs by available memory

* Wed Sep 23 2026 Dominik Mierzejewski <dominik@greysector.net> - 1.23.5-1
- update to 1.23.5
- drop merged patch

* Tue Sep 15 2026 Dominik Mierzejewski <dominik@greysector.net> - 1.23.4-1
- update to 1.23.4
- mention all codecs in summary and description
- fix sequence_mixed_bit_depth test

* Fri Sep 04 2026 Dominik Mierzejewski <dominik@greysector.net> - 1.23.3-1
- update to 1.23.3 (resolves rfbz#7540)

* Sat Aug 22 2026 Leigh Scott <leigh123linux@gmail.com> - 1.23.1-2
- Rebuild for new ffmpeg

* Sun Aug 09 2026 Dominik Mierzejewski <dominik@greysector.net> - 1.23.1-1
- update to 1.23.1
- stop building FFmpeg plugin (moved to Fedora)
- enable x264 plugin

* Fri Jul 31 2026 Leigh Scott <leigh123linux@gmail.com> - 1.21.2-5
- Rebuild for new x265

* Mon Apr 20 2026 Leigh Scott <leigh123linux@gmail.com> - 1.21.2-4
- Rebuild for new x265

* Thu Mar 19 2026 Leigh Scott <leigh123linux@gmail.com> - 1.21.2-3
- Rebuild for new libde265

* Wed Mar 18 2026 Leigh Scott <leigh123linux@gmail.com> - 1.21.2-2
- Rebuild for new libde265

* Fri Jan 16 2026 Dominik Mierzejewski <dominik@greysector.net> - 1.21.2-1
- update to 1.21.2

* Fri Jan 09 2026 Dominik Mierzejewski <dominik@greysector.net> - 1.21.1-2
- enable vvenc support

* Tue Jan 06 2026 Sérgio Basto <sergio@serjux.com> - 1.21.1-1
- Update libheif-freeworld to 1.21.1

* Wed Nov 05 2025 Leigh Scott <leigh123linux@gmail.com> - 1.20.2-3
- Rebuild for ffmpeg-8.0

* Tue Oct 07 2025 Leigh Scott <leigh123linux@gmail.com> - 1.20.2-2
- Rebuild for svt-av1 soname bump

* Wed Sep 10 2025 Dominik Mierzejewski <dominik@greysector.net> - 1.20.2-1
- update to 1.20.2

* Sun Jul 27 2025 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.20.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sun Jul 06 2025 Dominik Mierzejewski <dominik@greysector.net> - 1.20.1-1
- update to 1.20.1
- fix skipped test when HEVC encoder is built as plugin
- add explicit build dependency on zlib to run more tests

* Tue Apr 29 2025 Dominik Mierzejewski <dominik@greysector.net> - 1.19.8-1
- update to 1.19.8

* Tue Mar 18 2025 Dominik Mierzejewski <dominik@greysector.net> - 1.19.7-1
- update to 1.19.7 (resolves rhbz#2349315)

* Tue Jan 28 2025 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.19.5-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Sun Nov 24 2024 Sérgio Basto <sergio@serjux.com> - 1.19.5-1
- Update libheif-freeworld to 1.19.5

* Sat Nov 23 2024 Leigh Scott <leigh123linux@gmail.com> - 1.19.3-2
- Rebuild for new x265

* Tue Nov 12 2024 Dominik Mierzejewski <dominik@greysector.net> - 1.19.3-1
- update to 1.19.3 (resolves rhbz#2295525)
- drop obsolete patches
- run tests unconditionally, they no longer require special build options

* Tue Oct 08 2024 Nicolas Chauvet <kwizart@gmail.com> - 1.17.6-4
- Rebuilt

* Mon Sep 30 2024 Leigh Scott <leigh123linux@gmail.com> - 1.17.6-3
- Rebuild for x265

* Fri Aug 02 2024 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.17.6-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sun May 26 2024 Robert-André Mauchin <zebob.m@gmail.com> - 1.17.6-1
- Update to 1.17.6
- Fix CVE-2024-25269

* Sat Apr 06 2024 Leigh Scott <leigh123linux@gmail.com> - 1.17.5-3
- Rebuild for new x265 version

* Sat Feb 03 2024 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.17.5-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Dec 15 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.17.5-2
- Update to 1.17.5 (rhbz#2244583)
- Backport fixes for: CVE-2023-49460 (rhbz#2253575, rhbz#2253576)
                      CVE-2023-49462 (rhbz#2253567, rhbz#2253568)
                      CVE-2023-49463 (rhbz#2253565, rhbz#2253566)
                      CVE-2023-49464 (rhbz#2253562, rhbz#2253563)
- Enable HEVC decoding via libavcodec

* Fri Sep 08 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.16.2-2
- Enable uncompressed codec (rhbz#2237849)
- Run tests conditionally (requires making all symbols visible)

* Mon Sep 04 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.16.2-1
- update to 1.16.2

* Wed Aug 02 2023 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.16.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Sun May 07 2023 Sérgio Basto <sergio@serjux.com> - 1.16.1-1
- Update libheif-freeworld to 1.16.1

* Sun Apr 30 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.15.2-2
- backport fix for issue#590

* Fri Apr 21 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.15.2-1
- update to 1.15.2
- drop obsolete patch

* Sun Apr 16 2023 Sérgio Basto <sergio@serjux.com> - 1.15.1-5
- Obsolete libheif-hevc to prevent conflict

* Tue Apr 11 2023 Sérgio Basto <sergio@serjux.com> - 1.15.1-4
- add supplements:libheif

* Sat Apr 08 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.15.3-1
- rename main package to libheif-freeworld to avoid conflict in koji

* Wed Mar 22 2023 Dominik Mierzejewski <dominik@greysector.net> - 1.15.1-2.1
- drop explicit dependency on main package from -hevc subpackage

* Fri Mar 17 2023 Neal Gompa <ngompa@fedoraproject.org> - 1.15.1-2
- Adapt for Fedora

* Fri Feb 17 2023 Leigh Scott <leigh123linux@gmail.com> - 1.15.1-1
- Update to 1.15.1

* Sat Jan 07 2023 Leigh Scott <leigh123linux@gmail.com> - 1.14.2-1
- Update to 1.14.2
- Switch back to autotools to build due to cmake issues (rfbz#6550}

* Thu Jan 05 2023 Leigh Scott <leigh123linux@gmail.com> - 1.14.1-1
- Update to 1.14.1

* Mon Dec 19 2022 Leigh Scott <leigh123linux@gmail.com> - 1.14.0-4
- Don't build rav1e and SVT-AV1 as plugins (rfbz#6532)

* Mon Dec 05 2022 Nicolas Chauvet <kwizart@gmail.com> - 1.14.0-3
- Fix for SvtAv1Enc in devel - rfbz#6521

* Wed Nov 23 2022 Nicolas Chauvet <kwizart@gmail.com> - 1.14.0-2
- Enable svt-av1 on el9

* Tue Nov 15 2022 Leigh Scott <leigh123linux@gmail.com> - 1.14.0-1
- Update to 1.14.0

* Fri Sep 02 2022 Leigh Scott <leigh123linux@gmail.com> - 1.13.0-1
- Update to 1.13.0

* Sun Aug 07 2022 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.12.0-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild and ffmpeg
  5.1

* Thu Jun 23 2022 Robert-André Mauchin <zebob.m@gmail.com> - 1.12.0-5
- Rebuilt for new dav1d, rav1e and jpegxl

* Wed Feb 09 2022 RPM Fusion Release Engineering <sergiomb@rpmfusion.org> - 1.12.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Nov 25 2021 Nicolas Chauvet <kwizart@gmail.com> - 1.12.0-3
- Rebuilt

* Tue Aug 03 2021 RPM Fusion Release Engineering <leigh123linux@gmail.com> - 1.12.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Mon Jun 14 2021 Leigh Scott <leigh123linux@gmail.com> - 1.12.0-1
- Update to 1.12.0

* Sun Jun 13 2021 Robert-André Mauchin <zebob.m@gmail.com> - 1.11.0-3
- Rebuild for new aom

* Wed Apr 14 2021 Leigh Scott <leigh123linux@gmail.com> - 1.11.0-2
- Rebuild for new x265

* Sat Feb 20 2021 Leigh Scott <leigh123linux@gmail.com> - 1.11.0-1
- Update to 1.11.0

* Wed Feb 03 2021 RPM Fusion Release Engineering <leigh123linux@gmail.com> - 1.10.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Sat Dec 19 2020 Leigh Scott <leigh123linux@gmail.com> - 1.10.0-1
- Update to 1.10.0

* Mon Dec 14 2020 Leigh Scott <leigh123linux@gmail.com> - 1.9.1-3
- Actually do the dav1d rebuild

* Mon Dec 14 2020 Robert-André Mauchin <zebob.m@gmail.com> - 1.9.1-2
- Rebuild for dav1d SONAME bump

* Tue Oct 27 2020 Leigh Scott <leigh123linux@gmail.com> - 1.9.1-1
- Update to 1.9.1

* Fri Aug 28 2020 Leigh Scott <leigh123linux@gmail.com> - 1.8.0-1
- Update to 1.8.0

* Tue Aug 18 2020 RPM Fusion Release Engineering <leigh123linux@gmail.com> - 1.7.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Wed Jul 08 2020 Leigh Scott <leigh123linux@gmail.com> - 1.7.0-2
- Rebuilt

* Thu Jun 04 2020 Leigh Scott <leigh123linux@gmail.com> - 1.7.0-1
- Update to 1.7.0

* Sun May 31 2020 Leigh Scott <leigh123linux@gmail.com> - 1.6.2-3
- Rebuild for new x265 version

* Sun Feb 23 2020 RPM Fusion Release Engineering <leigh123linux@googlemail.com> - 1.6.2-2
- Rebuild for x265

* Mon Feb 10 2020 Leigh Scott <leigh123linux@gmail.com> - 1.6.2-1
- Update to 1.6.2

* Tue Feb 04 2020 RPM Fusion Release Engineering <leigh123linux@gmail.com> - 1.6.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Thu Nov 28 2019 Leigh Scott <leigh123linux@googlemail.com> - 1.6.0-1
- Update to 1.6.0
- Rebuilt for x265

* Sun Nov 03 2019 Leigh Scott <leigh123linux@googlemail.com> - 1.5.1-1
- Update to 1.5.1

* Fri Aug 09 2019 RPM Fusion Release Engineering <leigh123linux@gmail.com> - 1.4.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Tue Jul 02 2019 Nicolas Chauvet <kwizart@gmail.com> - 1.4.0-3
- Rebuilt for x265

* Mon Mar 04 2019 RPM Fusion Release Engineering <leigh123linux@gmail.com> - 1.4.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Thu Feb 28 2019 Leigh Scott <leigh123linux@googlemail.com> - 1.4.0-1
- Update to 1.4.0

* Thu Jan 03 2019 Leigh Scott <leigh123linux@googlemail.com> - 1.3.2-2
- Rebuild for new x265 for el7

* Thu Nov 29 2018 Leigh Scott <leigh123linux@googlemail.com> - 1.3.2-1
- First build
