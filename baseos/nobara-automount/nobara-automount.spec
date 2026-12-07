Summary: Manage auto-mounting of data drives via udisks2
Name: nobara-automount
Version: 2.0
Release: 6%{?dist}
License: MIT
Group: System Environment/Base
URL: https://github.com/nobara-project/nobara-core-packages
Source0: %{URL}/releases/download/1.0/nobara-automount.tar.gz

# 2.0 is a from-scratch Rust rewrite (GTK4/libadwaita front-end over udisks2),
# so this is no longer a noarch package.
BuildRequires: cargo
BuildRequires: rust
BuildRequires: gcc
BuildRequires: make
BuildRequires: pkgconf-pkg-config
BuildRequires: gtk4-devel
BuildRequires: libadwaita-devel
BuildRequires: glib2-devel
BuildRequires: systemd-rpm-macros
# NOTE: `make build` runs `cargo build --release --locked`, which needs the
# crates in Cargo.lock. In an offline build environment (mock/koji), provide a
# `cargo vendor` tree + .cargo/config.toml in the source tarball, or enable
# network access for the build.

Requires: udisks2
Requires: gtk4
Requires: libadwaita
Requires: ntfs-3g
Requires: polkit
Requires: systemd
Requires: util-linux

%description
Nobara Drive Mount Manager. Configure which data drives are mounted
automatically at boot. Mounts are persisted as /etc/fstab entries written
through udisks2, so they coexist with GNOME Disks, KDE and the file managers
instead of mounting out-of-band. The GUI runs unprivileged; udisks2's own
polkit rules govern privileged actions.

%prep
%autosetup -p1 -n nobara-automount

%build
make build

%install
make install DESTDIR=%{buildroot}

%post
# Migration from the pre-2.0 out-of-band automount mechanism: stop and disable
# any leftover per-instance units from the old design so they can't double-mount
# alongside the new fstab entries, and clear dangling enable symlinks.
if [ -d /run/systemd/system ]; then
    for unit in $(systemctl list-unit-files 'nobara-automount@*.service' --no-legend 2>/dev/null | awk '{print $1}'); do
        systemctl disable --now "$unit" >/dev/null 2>&1 || :
    done
    rm -f /etc/systemd/system/multi-user.target.wants/nobara-automount@*.service >/dev/null 2>&1 || :
    rm -f /etc/systemd/system/*/nobara-automount@*.service >/dev/null 2>&1 || :
    systemctl daemon-reload >/dev/null 2>&1 || :
fi
# Drives that were auto-mounted by the old version are no longer managed; open
# the Nobara Drive Mount Manager and re-enable them. The old choices are kept in
# /etc/nobara/automount/enabled.conf (saved as enabled.conf.rpmsave) for
# reference.

%files
%license %{_datadir}/licenses/nobara-automount/LICENSE
%{_bindir}/nobara-drive-mount-manager
%{_datadir}/applications/nobara-drive-mount-manager.desktop
%{_datadir}/polkit-1/rules.d/60-nobara-automount.rules
%{_datadir}/polkit-1/rules.d/50-nobara-automount-take-ownership.rules
%{_libexecdir}/nobara-automount-take-ownership-check
%{_libexecdir}/nobara-automount-rmdir
%{_unitdir}/nobara-automount-rmdir@.service

%changelog
* Sat Dec 05 2026 Thomas Crider <gloriouseggroll@gmail.com> - 2.0-5
- New Linux drives are writable right away: when an auto-mounted ext4, btrfs,
  xfs or f2fs drive is mounted read-write and its top folder belongs to root,
  the manager hands that folder (only that folder) to the user through udisks2's
  Filesystem.TakeOwnership, with no button or dialog. It never takes a folder
  from another user or a drive that holds an operating system, and tries once
  per drive each time the app runs
- New polkit rule 50-nobara-automount-take-ownership.rules lets active local
  wheel users do this without a password, but only for a drive whose every
  mount is under /run/media/<user>/ or /media/<user>/ (checked by
  /usr/libexec/nobara-automount-take-ownership-check; udisks2 itself would also
  chown "/"); anything else keeps the admin prompt
- Turning auto-mount off now also removes the empty mount folder under
  /run/media/<user>/ once the drive is unmounted, so mounting the drive from a
  file manager afterwards no longer lands at "<uuid>1". It does not ask for a
  password: the packaged nobara-automount-rmdir@.service runs the fixed helper
  /usr/libexec/nobara-automount-rmdir, which only removes an empty, unmounted
  /run/media/<user>/<uuid> folder, and 60-nobara-automount.rules lets active
  local wheel users start it

* Mon Nov 30 2026 Thomas Crider <gloriouseggroll@gmail.com> - 2.0-1
- Rewrite in Rust (GTK4/libadwaita) around udisks2. Auto-mount is now persisted
  as marker-tagged /etc/fstab entries written through udisks
  (x-systemd.automount, nofail, x-gvfs-show), so drives coexist with GNOME Disks,
  KDE and the file managers instead of being mounted out-of-band at
  /run/media/<user>/<uuid> by a transient systemd-mount unit
- Removes the privileged helper /usr/libexec/nobara-automount, the
  nobara-automount@.service template and the org.nobaraproject.automount.policy
  action: udisks2's own polkit actions govern mount/unmount/unlock, and the GUI
  no longer self-elevates. A scoped rules.d grants the active local wheel session
  passwordless mount/unmount/unlock + automount-unit control, while changing
  persistent configuration (/etc/fstab) still requires admin authentication
- LUKS auto-unlock at boot is configured via a udisks /etc/crypttab entry; the
  tool only ever touches entries carrying its own marker, so a user's existing
  fstab/crypttab entries are never modified
- Previously auto-mounted drives must be re-enabled in the new app; the old
  per-instance units are disabled on upgrade
