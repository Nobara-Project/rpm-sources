%if 0%{?fedora}
%global buildforkernels akmod
%global debug_package %{nil}
%endif

%global commit f5b82c75932dd99d5041e25b6de2a58d3cd2a076
%global short_commit %(c=%{commit}; echo ${c:0:7})

Name:     xpad-noone
Version:  1
Release:  6%{?dist}
Summary:  xpad drivers without support for Xbox Controllers
License:  GPLv2
URL:      https://github.com/forkymcforkface/xpad-noone
Source0:  %{url}/archive/%{commit}/%{name}-%{short_commit}.tar.gz


BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildRequires:  sed

Requires:	dkms
Requires:       bash
Requires:	gcc

Provides:       %{name}-kmod-common = %{version}-%{release}
Obsoletes:      akmod-xpad-noone < %{version}-%{release}
Conflicts:      xow <= 0.5
Obsoletes:      xow <= 0.5

%description
xpad drivers without support for Xbox Controllers
Intended to be used with xone

%prep
%autosetup -n %{name}-%{commit}

sed -i 's/PACKAGE_VERSION=.*/PACKAGE_VERSION="%{version}"/' dkms.conf

%build

%install
%global dkms_source_dir %{_usrsrc}/%{name}-%{version}
mkdir -p %{buildroot}%{dkms_source_dir}
cp -fr . %{buildroot}%{dkms_source_dir}

%post
dkms add -m %{name} -v %{version} --rpm_safe_upgrade || :
dkms build -m %{name} -v %{version} || :
dkms install -m %{name} -v %{version} || :

%preun
dkms remove -m %{name} -v %{version} --all --rpm_safe_upgrade || :

%files
%doc README.md 
%license LICENSE
%{_usrsrc}/%{name}-%{version}

%changelog
* Fri Dec 18 2026 Kev <36553759+forkymcforkface@users.noreply.github.com> - 1-6
- Switch upstream to forkymcforkface/xpad-noone (f5b82c7) and drop upstreamed patches

* Sun Mar 22 2026 LionHeartP <LionHeartP@proton.me> - 1-5
- Convert to DKMS

* Wed Dec 17 2025 LionHeartP <LionHeartP@proton.me> - 1-4
- Patch for kernels 6.18+
- Patch to add new devices
- Change spec prep process to accomodate for patching the files

* Tue Jul 23 2024 Jan200101 <sentrycraft123@gmail.com> - 1-3
- Initial build

