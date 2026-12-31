Name:          nobara-updater
Version:       2.0.2
Release:       32%{?dist}
License:       GPL-3.0-or-later
Summary:       Nobara System Updater

URL:            https://github.com/nobara-project/nobara-core-packages
Source0:        %{URL}/releases/download/1.0/nobara-updater.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  make
BuildRequires:  systemd-rpm-macros

Provides:   nobara-updater

# App Deps
Requires: python
Requires: python3
Requires: python3-gobject
Requires: python3-psutil
Requires: python3-requests
Requires: python3-dnf
Requires: python3-libdnf5 >= 5.4.3
Requires: python3-packaging
Requires: python3-tkinter
Requires: python3-dasbus
Requires: python3-cairo
Requires: python3-pillow
Requires: python3-pillow-tk
Requires: python3-evdev
Requires: python3-vdf

Requires: akmods
Requires: dracut
Requires: lvm2
Requires: grub2-tools
Requires: btrfs-progs
Requires: dnf5 >= 5.4.3
Requires: flatpak
Requires: glib2
Requires: gtk3
Requires: gtk4
Requires: libadwaita
Requires: adw-gtk3-theme
Requires: rpm
Requires: python3-rpm
Requires: systemd
Requires: util-linux
Requires: xdg-utils
Requires: xprop
Requires: libnotify
Requires: pbcli
# pkexec, for the Secure Boot key setup dialog
Requires: polkit
# nobara-eac-enroll --password-stdin and the Nobara EAC CA
Requires: (nobara-eac >= 1.2 if nobara-eac)

Provides: nobara-sync
Obsoletes: nobara-sync

%description
Nobara System Updater.

%prep
%autosetup -p1 -n nobara-updater

%install
make all DESTDIR=%{buildroot} PYTHON=%{python3} PYTHON_SITE_PACKAGES=%{python3_sitelib}

%posttrans
# Earlier workers used umask 077 for DNF, making its public state unreadable.
for nobara_state_name in packages nevras groups environments modules system; do
    nobara_state_file=/usr/lib/sysimage/libdnf5/$nobara_state_name.toml
    if [ -f "$nobara_state_file" ] && [ ! -L "$nobara_state_file" ]; then
        chmod 0644 "$nobara_state_file" || :
    fi
done
/usr/bin/systemctl daemon-reload >/dev/null 2>&1 || :

%files
%license %{_datadir}/licenses/nobara-updater/LICENSE
%{python3_sitelib}/nobara_updater/
%{_bindir}/nobara-sync
%{_bindir}/nobara-updater
%dir %{_datadir}/nobara-updater
%doc %{_datadir}/nobara-updater/OFFLINE_UPDATES.md
%doc %{_datadir}/nobara-updater/RECOVERY.md
%doc %{_datadir}/nobara-updater/UPDATES.md
%{_libexecdir}/nobara-update-worker
%{_libexecdir}/nobara-update-reboot
%{_libexecdir}/nobara-update-notice
%{_sysconfdir}/xdg/autostart/nobara-update-notice.desktop
%{_libexecdir}/nobara-eac-enroll-notice
%{_sysconfdir}/xdg/autostart/nobara-eac-enroll-notice.desktop
%{_datadir}/applications/nobara-update-recovery.desktop
%{_sysconfdir}/grub.d/42_nobara_update
%{_prefix}/lib/dracut/modules.d/91nobara-rollback/
%{_unitdir}/nobara-updater-*.service
%{_unitdir}/system-update.target.wants/nobara-updater-offline.service
%{_unitdir}/multi-user.target.wants/nobara-updater-confirm.service
%{_unitdir}/graphical.target.wants/nobara-updater-autologin.service
%{_unitdir}/dnf5-offline-transaction.service.d/
%{_unitdir}/dnf5-offline-transaction-cleanup.service.d/
%{_unitdir}/dnf-system-upgrade.service.d/
%{_unitdir}/dnf-system-upgrade-cleanup.service.d/
%{_unitdir}/packagekit-offline-update.service.d/
%{_unitdir}/plymouth-start.service.d/
%{_unitdir}/plymouth-read-write.service.d/

%clean
rm -rf %{buildroot}

%changelog
* Wed Dec 30 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-32
- Startup confirmation does nothing during the offline update boot. When
  another unit pulled multi-user.target into that boot, confirmation ran
  during the installation, failed on the update lock, and its recovery
  stopped the installation and rolled back (rpm-sources#711).

* Wed Dec 30 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-31
- Put a stale full EFI grub.cfg back to Fedora's chainload stub (from
  nobara-core-packages#186 by jalsarraf0). grub2-mkconfig aimed at
  /boot/efi/EFI/fedora/grub.cfg leaves firmware a menu that reads its own
  grubenv, so the trial boot was never seen and every update, including
  43 to 44 upgrades, rolled back (rpm-sources#704). The previous file is
  kept as grub.cfg.nobara-updater.bak.
- This is checked while preparing an update with automatic recovery. A
  file the updater will not rewrite (a GRUB password, or a hand-written
  menu) stops preparation with an explanation. Offline it only warns, so it
  can never fail a finished update or stop a recovery.

* Wed Dec 30 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-30
- abandon-recovery no longer refuses when the interrupted update's prepared
  files are missing or changed, such as engine files that older updaters
  removed (nobara-core-packages#181). Nothing from the prepared update is
  used: the running system's packages and boot files are checked and kept.
  Together with the handling of a missing recovery snapshot (2.0.2-26), this
  unblocks systems on which retry-recovery and abandon-recovery both failed.

* Wed Dec 30 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-29
- A finished update is no longer reported as failed or rolled back when the
  restart it requests stops the offline service (nobara-core-packages#192).
  The reboot, soft reboot or shutdown sometimes stopped the service before
  its last command exited. The service then failed with result=signal, which
  logged "stopped before completion" and started the recovery service. Without
  a separate /boot, the update was marked interrupted, which blocked further
  updates. With one, the saved system could be selected.
  - That last command's exit no longer counts as a failure of the service.
  - finalize records that the installation finished, as its last step.
    Recovery and the failure report leave such an update alone; the next
    boot confirms it as usual.

* Wed Dec 30 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-28
- After a rollback, remove the failed update's kernels from /boot again.
  Recovery cleanup deleted the list of their disabled boot entries
  (/boot/nobara-updater/<job>) before reading it, so the fix for
  nobara-core-packages#164 never ran: about 120 MiB per kernel stayed on
  /boot, and the next update failed with "Not enough space on /boot".
  The list is now saved first.
- When /boot is too small for an update, first remove kernels that nothing
  can boot: no boot entry, module tree or package uses them. This clears
  what earlier rollbacks left behind. Then retire the kernels the update
  replaces, only as many as are still needed. Both now also work right
  after a rollback.

* Sat Dec 19 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-26
- Add nobara-sync after-update shutdown: shut the computer down instead of
  restarting when the prepared offline update has finished or failed. The
  updated system, or the saved one after a failure, starts at the next
  power-on. It is off by default and applies to one update; DNF App Center
  offers it as a switch next to Reboot.
- abandon-recovery now keeps the running system when the saved recovery
  copy is incomplete or damaged, for example a Btrfs snapshot left without
  its recovery marker when the disk filled up, or a missing or full LVM
  snapshot. The installed packages and boot files are still checked first.
  Such a system was stuck: retry-update, retry-recovery and abandon-recovery
  all refused. retry-recovery and retry-update now point to
  abandon-recovery in that case.
- Boot diagnostics are recorded for abandon-recovery again; they were
  refused as an unknown phase.

* Thu Dec 17 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-25
- Automatic login works again after an update's soft reboot. Login managers
  log in automatically only once per boot, and a soft reboot keeps the boot.
  greetd and tessel-login: their runfile in /run is removed before the soft
  reboot. plasma-login-manager: a temporary Relogin=true drop-in covers the
  first login and nobara-updater-autologin.service removes it afterwards.
  When /etc/plasmalogin.conf sets Relogin=false itself, the update restarts
  normally instead.

* Mon Dec 14 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-24
- After updating Flatpaks, remove runtimes and extensions that no installed
  app uses any more, for system and user installations. Runtimes installed
  on purpose are kept. A failed cleanup is logged and does not fail the
  update.

* Mon Dec 14 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-23
- Fix Nobara 43 KDE and GNOME systems being refused the upgrade to 44 with
  "The release identity package nobara-release-identity-kde is not ready".
  nobara-release 44-8 replaces the edition identity packages with
  nobara-release-identity-basic through Obsoletes, which the check did not
  count (rpm-sources#694).

* Mon Dec 14 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-22
- LVM rollback: the recovery entry booted without its initramfs and the
  kernel panicked instead of merging the snapshot. kernel-install entries end
  with a blank line, GRUB stops reading an entry there, and the recovery
  initrd was appended after it. The initrd now replaces the original in
  place, blank lines are dropped, entries are validated the way GRUB reads
  them, and saved entries from earlier versions are repaired when recovery
  is selected (nobara-core-packages#185).
- LVM: the recovery entry is titled "restore previous system", distinct from
  the "previous kernel" entry that boots the root without merging.
- The rollback initramfs' systemd drop-ins are world-readable (0644).

* Sun Dec 13 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-21
- Replace cuda-cccl-devel with cccl-devel in the update. negativo17 renamed
  the package without a working Obsoletes, so updates stopped on a file
  conflict until cuda-cccl-devel was removed by hand. Skipped when no
  repository offers cccl-devel.

* Sun Dec 13 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-20
- Fix offline updates rolling back at the finalize step with "No module
  named 'nobara_updater.update_power'". The battery check module was not
  copied into the job's isolated engine (nobara-core-packages#183).

* Sun Dec 13 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-18
- Fix updates failing with "No match for argument: libnvidia-ml.i686" or
  "conflicting requests" on systems taking the NVIDIA migration. NVIDIA 620
  merged libnvidia-ml, libnvidia-cfg and libnvidia-gpucomp into
  nvidia-driver-common, and nvidia-xconfig into nvidia-driver. The migration
  asked for the old names, which selected the 595 packages and conflicted
  with the new driver. They now come in as dependencies (rpm-sources#701).

* Thu Dec 10 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-17
- Show the Plymouth progress screen after a soft reboot into offline mode.
  plymouth-start.service and plymouth-read-write.service stayed active
  across soft reboots, so the splash was never started again and offline
  mode showed console text. A drop-in resets them on every soft reboot.
- Do not start an offline installation on a discharging battery below 20%
  (min_battery_percent in /etc/nobara-updater/offline.json, 0 disables).
  Offline mode keeps the prepared update, returns to the desktop without
  changing anything and shows a notification; nobara-sync reboot refuses to
  restart while the battery is low.

* Thu Dec 10 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-16
- Rebuild: 2.0.2-15 was built from an older source tarball without the
  soft reboot changes.

* Thu Dec 10 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-15
- Soft reboots: Restart in DNF App Center and nobara-sync reboot enter offline
  mode with systemctl soft-reboot, without firmware, boot loader or kernel
  startup. A successful update returns the same way when the running kernel
  and its modules are unchanged; a new kernel, kernel drivers, microcode, a
  release upgrade or fixups still restart fully, and so does recovery. The
  trial boot is used up before a soft return, so a real restart before
  confirmation boots the saved system. soft_reboot: false in
  /etc/nobara-updater/offline.json restores full restarts.
- Leave offline mode after a failure before any package changed (mismatched
  downloads, packages changed since preparation, a failed snapshot). Offline
  mode previously stayed on screen until a forced restart.
- nobara-sync shows the notices from updates.nobaraproject.org/updates.txt
  again before updating.
- Remove xwaylandvideobridge, no longer used or shipped.

* Wed Dec 09 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-14
- Kernel retention honors an installonly_limit set in DNF's configuration for
  standard kernels, and runs once per confirmed update instead of on every
  boot, so a kernel installed by hand survives until the next update
  (nobara-core-packages#166).
- Updates certain to install on restart check /boot space, swapfiles and the
  rollback policy before downloading. A failed preparation keeps its RPMs for
  the next attempt, which verifies them against repository checksums
  (nobara-core-packages#168).
- Run LVM in the C locale: a decimal comma in data_percent made healthy
  rollback snapshots look invalid (nobara-core-packages#169).
- Read LVM segment types separately, so LVs extended after installation are
  no longer reported once per segment and rejected (nobara-core-packages#170).
- When policy requires rollback and it is unavailable, say which setting
  requires it and how to proceed (nobara-core-packages#171).

* Wed Dec 09 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-13
- Mask and stop PackageKit for the offline update boot. Started there by
  package scriptlets or D-Bus activation, it shared the RPM database with the
  final dependency check, which then crashed inside librpm's SQLite access and
  rolled the update back (nobara-core-packages#164).
- After a rollback, recovery cleanup removes the boot files of kernels only
  the failed root had. They filled /boot and blocked the next update.

* Wed Dec 09 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-12
- retry-update rebuilds and checks the modules, initramfs and boot entries of
  every installed kernel before clearing a failed installation without
  rollback: the failed job never ran finalize, so a kernel whose install
  scriptlet failed could lack them (nobara-core-packages#177).
- A prepared or scheduled update on a system without automatic rollback says
  so, with the reason, in nobara-sync and the App Center instead of only in
  the update log (nobara-core-packages#178).
- A failed offline installation without rollback explains how to restart and
  boot normally, or into an older kernel, instead of sending users to
  recovery media first. RECOVERY.md documents which layouts get automatic
  rollback and how to check them.

* Tue Dec 08 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-10
- Startup confirmation checks the login manager again on graphical boots
  (nobara-core-packages#176). graphical.target is still inactive while
  confirmation runs, because it waits for multi-user.target, so a queued
  start job for it now also counts as a graphical boot. Headless boots are
  still not failed for a login manager systemd never starts.

* Fri Dec 04 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-8
- Remove the Codec Wizard, nobara-sync install-codecs and the DNF codec guard.
  Media codecs are now part of Nobara's default packages: the full-codec
  FFmpeg, Mesa, GStreamer, libheif and VLC builds replace Fedora's -free and
  the former -freeworld packages through RPM Obsoletes in normal updates.
- Enable the Nobara media repository during updates when it is disabled, and
  save the setting after installation.
- nobara-sync install-codecs now exits with a message to use nobara-sync cli.
  Codec Wizard worker actions from an older updater run as normal updates.
- Drop the vte291 and libdnf5-plugin-actions dependencies, which only the
  Codec Wizard and the codec guard used.
* Thu Nov 12 2026 Nobara Project <support@nobaraproject.org> - 2.0.2-1
- Remove rsyslog and its rsyslog-* modules once, as with the move from SDDM:
  the journal keeps every message, and rsyslog's copies in /var/log grew
  without a size limit. After the update, delete the logs it wrote (messages,
  secure, maillog, cron, spooler and their rotated copies) and
  /var/lib/rsyslog. Recorded in /var/lib/nobara-updater/rsyslog-removal.json,
  so a reinstalled rsyslog is left alone; rsyslog also stays while another
  installed package requires it.
- Fix Btrfs recovery that could never be confirmed when the recovery entry's
  kernel has no modules in the recovered root (an earlier rollback left that
  kernel in the shared /boot). The recovered system started on another
  installed kernel through its normal entry was refused ("The recovery boot
  entry does not match the running kernel"). Recovery now confirms with that
  kernel when the recovered root has its complete module tree and its normal
  entry, and disables the entries of kernels the root has no modules for.
- Don't roll back an update because a DKMS module that no package provides
  fails to build for the new kernel (such as xone or xpad-noone installed
  with upstream's install.sh, which no longer build for 7.2). Skip it for
  that kernel and, once the update is confirmed, name it at the desktop with
  the command to remove it. Packaged DKMS modules still have to build.

* Wed Nov 11 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-99
- Fix the move to the Nobara boot splash never happening: every standard
  install has gamescope-session-common (the Steam session), and was treated as
  an HTPC and put back on BGRT at every update. Only installs with both
  gamescope-htpc-common and gamescope-session-common are HTPC/handheld now and
  keep the SteamOS splash; all others follow the standard rule, and a selected
  Nobara or custom theme is no longer reverted to BGRT.
- A Theme= line naming a theme that is not installed (steamos left behind by a
  removed gamescope-htpc-common) counts as the default, as Plymouth treats it.

* Wed Nov 11 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-96
- Move standard installs that still use the default BGRT boot splash, once, to
  the Nobara Plymouth theme from nobara-logos 44.0.0-2, rebuilding the boot
  images. Chosen themes, a later return to BGRT and HTPC/handheld (gamescope)
  installs are left alone; without the theme files the splash is kept and a
  later update tries again.

* Wed Nov 04 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-94
- With Secure Boot on and the Easy Anti-Cheat kernel installed, offer at login
  to enroll the Nobara EAC CA: the user chooses the one-time MokManager password
  in a dialog, and nobara-eac-enroll queues the keys through pkexec.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-53
- Document immediate and offline updates, restart behavior, and recovery triggers.
- Explain supported filesystems and snapshot creation, promotion, and retirement.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-52
- Bundle user guidance for recovery, retries, and package origins.
- Include status-specific instructions in failure reports and offline bundles.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-51
- Preserve locally installed RPMs during distro-sync and migrations.
- Identify conflicting local and third-party packages and their repositories.
- Preserve origin diagnostics in preparation reports and recovery bundles.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-50
- Retire Btrfs rollback snapshots and recovery entries after boot confirmation.
- Preserve active recovered roots and referenced boot images.
- Retry interrupted cleanup without failing an already confirmed boot.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-49
- Keep DNF system-state files readable by ordinary users.
- Promote recovered Btrfs roots to normal kernel boot entries.
- Preserve active root arguments across later kernel and system updates.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-48
- Replay saved RPMs without remote repository objects and preflight native replay.
- Finish recovery before rebooting to avoid losing access to boot files.
- Preserve failure diagnostics across rollback and provide desktop recovery notices.
- Add offline support bundles and explicit pbcli log sharing.
- Report failures on bootable systems without snapshots while keeping partial updates blocked.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-47
- Revalidate scheduled jobs and repair missing offline boot triggers.
- Invalidate stale plans and report missed scheduling at startup.
- Prevent updater downgrades and guard other offline cleanup services.

* Mon Sep 28 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-46
- Add ext4/XFS LVM rollback with a pre-update recovery initramfs.
- Arm GRUB fallback through installation and boot confirmation.
- Restore reserved storage after confirmation and preserve SSD TRIM support.

* Sun Sep 27 2026 Nobara Project <support@nobaraproject.org> - 2.0.1-45
- Package the offline update backend, systemd units, and documentation.
- Remove obsolete updater GUI and group inventory entries from the file list.
- Require the DNF5 backend version and codec wizard terminal dependency.

* Fri Jun 28 2024 Your Name <you@example.com> - 1.0-1
- Initial package
