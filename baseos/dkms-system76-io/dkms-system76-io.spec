%global debug_package %{nil}
%global modulename system76-io
%global commit fc71f154ab8d9810f960ba171479c68c44737649
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate 20241120

Name:           dkms-%{modulename}
Version:        1.0.4^%{commitdate}git.%{shortcommit}
Release:        1%{?dist}
Summary:        System76 Thelio Io board fan control driver (DKMS)
License:        GPL-2.0-or-later
URL:            https://github.com/pop-os/system76-io-dkms
Source0:        %{url}/archive/%{commit}.tar.gz#/%{modulename}-dkms-%{commit}.tar.gz
# Same patch as nobara-signed-kmods: unregister the suspend notifier before
# taking the device lock in disconnect, which deadlocked when the board was
# unplugged while the system started to suspend
Patch0:         system76-io-pm-notifier-deadlock.patch
Requires:       dkms
Requires:       gcc, make
Provides:       %{modulename}-kmod = %{version}
BuildArch:      noarch

%description
The out-of-tree drivers for the Io board in System76 Thelio desktops, built
by DKMS for every installed kernel: system76-io (Thelio Io) and
system76-thelio-io (Thelio Io 2). They report the fan speeds and set the fan
duty through hwmon, and tell the board when the system suspends. The fan
curve itself comes from system76-power.

%prep
%autosetup -n %{modulename}-dkms-%{commit} -p1

%build

%install
mkdir -p %{buildroot}%{_usrsrc}/%{modulename}-%{version}
cp -a system76-io.c system76-io_dev.c system76-io_hwmon.c system76-thelio-io.c \
    LICENSE %{buildroot}%{_usrsrc}/%{modulename}-%{version}/
echo 'obj-m := system76-io.o system76-thelio-io.o' > %{buildroot}%{_usrsrc}/%{modulename}-%{version}/Kbuild
cat > %{buildroot}%{_usrsrc}/%{modulename}-%{version}/dkms.conf <<'DKMS'
PACKAGE_NAME="%{modulename}"
PACKAGE_VERSION="%{version}"
MAKE[0]="'make' -C ${kernel_source_dir} M=${dkms_tree}/${PACKAGE_NAME}/${PACKAGE_VERSION}/build modules"
BUILT_MODULE_NAME[0]="system76-io"
DEST_MODULE_LOCATION[0]="/extra"
BUILT_MODULE_NAME[1]="system76-thelio-io"
DEST_MODULE_LOCATION[1]="/extra"
AUTOINSTALL="yes"
DKMS
# Do not enable weak modules support in Fedora (no kABI)
install -d %{buildroot}%{_sysconfdir}/dkms
echo 'NO_WEAK_MODULES="yes"' > %{buildroot}%{_sysconfdir}/dkms/%{modulename}.conf

%post
dkms add -m %{modulename} -v %{version} -q --rpm_safe_upgrade || :
dkms build -m %{modulename} -v %{version} -q || :
dkms install -m %{modulename} -v %{version} -q --force || :

%preun
dkms remove -m %{modulename} -v %{version} -q --all --rpm_safe_upgrade || :

%files
%license LICENSE
%doc README.md
%{_usrsrc}/%{modulename}-%{version}
%config(noreplace) %{_sysconfdir}/dkms/%{modulename}.conf

%changelog
* Mon Dec 07 2026 GloriousEggroll <gloriouseggroll@gmail.com> - 1.0.4^20241120git.fc71f15-1
- Initial package. nobara-signed-kmods builds the signed modules for the Easy
  Anti-Cheat kernel from the same source and patch
