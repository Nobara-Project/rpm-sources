Summary: Switch between the Tessel, KDE Plasma and GNOME desktops
Name: nobara-desktop-manager
Version: 1.0.0
Release: 5%{?dist}
License: MIT
URL: https://github.com/nobara-project/nobara-core-packages
Source0: %{URL}/releases/download/1.0/nobara-desktop-manager.tar.gz

ExcludeArch: %{ix86}

BuildRequires: cargo
BuildRequires: rust
BuildRequires: gcc
BuildRequires: make
BuildRequires: pkgconf-pkg-config
BuildRequires: gtk4-devel
BuildRequires: libadwaita-devel
BuildRequires: desktop-file-utils
# NOTE: with a `cargo vendor` tree in the tarball (vendor/), the build runs
# offline; without one it needs network access for the crates in Cargo.lock.

Requires: dnf5
Requires: polkit
Requires: rpm
Requires: systemd
Requires: util-linux
Requires: gtk4
Requires: libadwaita

%description
Nobara Desktop Manager switches the system between the Tessel, KDE Plasma and
GNOME desktops. It removes the current desktop and its login screen, installs
the chosen one with its login screen, and makes that login screen the
system's. Kernels, boot packages, graphics drivers and base system packages
are never removed, so the system still starts (to a text login if no login
screen is installed). Every change is resolved, downloaded and checked first,
then shown for confirmation, and runs in a system service that finishes even
when the old login screen's removal ends the user's session.

%prep
%autosetup -p1 -n nobara-desktop-manager
if [ -d vendor ]; then
mkdir -p .cargo
cat > .cargo/config.toml << 'EOF'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF
fi

%build
if [ -d vendor ]; then
make build CARGO_FLAGS="--release --locked --offline"
else
make build
fi

%check
if [ -d vendor ]; then
cargo test --release --locked --offline
else
cargo test --release --locked
fi

%install
make install_no_build DESTDIR=%{buildroot}
desktop-file-validate %{buildroot}%{_datadir}/applications/org.nobaraproject.DesktopManager.desktop

%files
%license LICENSE
%doc README.md
%{_bindir}/nobara-desktop-manager
%{_libexecdir}/nobara-desktop-manager-helper
%{_datadir}/nobara-desktop-manager/
%{_datadir}/applications/org.nobaraproject.DesktopManager.desktop
%{_datadir}/icons/hicolor/scalable/apps/org.nobaraproject.DesktopManager.svg
%{_datadir}/polkit-1/actions/org.nobaraproject.desktop-manager.policy

%changelog
* Fri Dec 18 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0.0-5
- Keep google-noto-color-emoji-fonts when switching desktops: DNF dropped it
  as no longer needed, and apps showed boxes for emoji

* Sun Dec 13 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0.0-3
- Keep fuse, fuse-libs and fuse3 when switching desktops: AppImages need
  libfuse, and DNF dropped it as no longer needed when leaving KDE

* Wed Dec 09 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0.0-2
- Fix every switch stopping with "not signed with a trusted key" on
  translated systems: rpm's signature check output is read untranslated

* Tue Dec 08 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0.0-1
- Initial release: switch between Tessel, KDE Plasma and GNOME, with their
  login screens. Plans with dnf5 --store, refuses any plan that removes a
  protected package (kernels, boot, base system, graphics drivers and the
  owners of driver files) or lacks the new login screen, and replays the
  checked transaction in a transient system service
