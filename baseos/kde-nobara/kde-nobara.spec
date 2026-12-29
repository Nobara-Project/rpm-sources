Name:           kde-nobara
Version:        6.8.4
Release:        2%{?dist}
Summary:        KDE Presets from NobaraProject Official
License:    	GPLv2
URL:            https://github.com/nobara-project/nobara-core-packages
Source0:        %{URL}/releases/download/1.0/kde-nobara.tar.gz

ExcludeArch:    %{ix86}

BuildArch:      noarch

BuildRequires: systemd-rpm-macros
Requires:		kde-filesystem
Requires:       papirus-icon-theme
Requires:       papirus-icon-theme-dark
Requires:       papirus-folders
# nobara-folder-colors matches folder colours to the accent.
Requires:       python3
Recommends:       starship
Provides: plasma-lookandfeel-nobara
Requires: kde-nobara-sddm
Requires: kde-nobara-plasmalogin
# The default desktop and lock screen wallpaper (Nobara-Hexfield) ships there.
Requires: nobara-community-wallpapers >= 1.0-3
Recommends: kde-steamdeck-additions
# The panel uses KDE's stock Peek at Desktop widget (org.kde.plasma.showdesktop).
Requires: plasma-desktop
# The Nobara app menu (org.nobaraproject.appmenu) uses Plasma's launcher and
# session QML modules; the theme helper widget uses plasma5support.
Requires: plasma-workspace
Requires: plasma5support
Obsoletes: nobara-kde-presets
Obsoletes: plasma-lookandfeel-nobara
# Last built as 6.7.3-1. Keep this: without it, systems that still have the
# package cannot update.
Obsoletes: kde-nobara-extras-wallpapers < 6.7.3-2
# https://bugzilla.redhat.com/show_bug.cgi?id=1356890
Obsoletes: f22-kde-theme < 22.4
Obsoletes: f23-kde-theme < 23.1
Obsoletes: f24-kde-theme < 24.6
Obsoletes: f24-kde-theme-core < 5.10.5-2
Conflicts: steam-kde-presets

%description
KDE Presets from Nobara Official

%package sddm
Provides: plasma-lookandfeel-nobara-sddm
Obsoletes: plasma-lookandfeel-nobara-sddm

Summary: Nobara sddm theme

License: GPLv2+ or LGPLv3+

%description sddm

%package plasmalogin

Summary: Nobara plasmalogin theme

License: GPLv2+ or LGPLv3+

%description plasmalogin

Nobara plasmalogin theme

# Disable debug packages
%define debug_package %{nil}

%prep
%setup -T -b 0 -q -n kde-nobara

%build

%install
mkdir -p %{buildroot}%{_datadir}/
mkdir -p %{buildroot}%{_sysconfdir}/
mkdir -p %{buildroot}%{_userunitdir}/
cp -rv usr/share/* %{buildroot}%{_datadir}
cp -rv usr/lib/systemd/* %{buildroot}%{_prefix}/lib/systemd/
cp -rv etc/* %{buildroot}%{_sysconfdir}

# Do post-installation
%post
%systemd_user_post nobara-clean-theme-login.service
%systemd_user_post nobara-clean-theme-logout.service
%systemd_user_post nobara-folder-colors.path
%systemd_user_post nobara-folder-colors.service

# Do before uninstallation
%preun

# Do after uninstallation
%postun

%posttrans
%systemd_user_post nobara-clean-theme-login.service
%systemd_user_post nobara-clean-theme-logout.service
%systemd_user_post nobara-folder-colors.path
%systemd_user_post nobara-folder-colors.service

# This lists all the files that are included in the rpm package and that
# are going to be installed into target system where the rpm is installed.
%files
%license LICENSE
%{_datadir}/color-schemes/Nobara.colors
%{_datadir}/konsole/Nobara.colorscheme
%{_datadir}/konsole/Nobara.profile
%{_datadir}/plasma/desktoptheme/Nobara/*
%{_datadir}/plasma/look-and-feel/org.nobaraproject.desktop/*
%{_datadir}/plasma/layout-templates/*
%{_datadir}/plasma/plasmoids/*
%{_datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/nobara-stock-showdesktop.js
%{_datadir}/themes/Nobara/assets/*
%{_datadir}/themes/Nobara/gtk-2.0/*
%{_datadir}/themes/Nobara/gtk-3.0/*
%{_datadir}/themes/Nobara/gtk-4.0/*
%{_datadir}/themes/Nobara/settings.ini
%{_datadir}/themes/Nobara/window_decorations.css
%{_datadir}/icons/*
%{_datadir}/polkit-1/*
%{_datadir}/aurorae/*
%{_prefix}/lib/systemd/*
%{_sysconfdir}/*

%files sddm
%{_datadir}/sddm/*

%files plasmalogin
%{_datadir}/plasmalogin/*

# Finally, changes from the latest release of your application are generated from
# your project's Git history. It will be empty until you make first annotated Git tag.
%changelog
* Tue Dec 15 2026 Thomas Crider <gloriouseggroll@gmail.com> - 6.8.4-2
- Obsolete kde-nobara-extras-wallpapers again. 6.8.4-1 dropped it, so systems
  that still had the package could not update: only older kde-nobara builds
  replaced it, and those conflict with 6.8.4 and nobara-community-wallpapers
- Drop the unversioned Provides of the packages' own names: they match any
  version, so "Conflicts: kde-nobara < x" also hit this build

* Thu Dec 10 2026 Thomas Crider <gloriouseggroll@gmail.com> - 6.8.4-1
- Bring the theme back; the community wallpapers now ship separately in
  nobara-community-wallpapers
- New default desktop and lock screen wallpaper: Hexfield (Nobara-Hexfield,
  from nobara-community-wallpapers, now required), a Blender-rendered field
  of graphite hex columns lit tanzanite to zircon with the Nobara mark at the
  centre; its accent is the logo's #6876f2. The splash screen uses it too.
  Wallpapers users already picked are left alone
- Replace the Nobara Peek at Desktop panel widget with KDE's stock one; a
  Plasma update script swaps it in place in existing panels
- New app launcher icon: the Nobara mark used by Tessel's taskbar
- Panel is now 75% opaque (25% transparent, like Tessel's frosted bar) with
  blur behind it
- Wallpaper colour matching, like Tessel: the Nobara colour scheme tints its
  surfaces with the accent colour (TintFactor 0.1, about Tessel's strength),
  and the first time the Nobara theme runs it turns on Plasma's accent
  colour from the wallpaper. The Plasma style no longer carries its own
  fixed colours, so the panel, menus and popups follow the scheme too
- The app menu's settings gear, System Information and Edit Applications
  open through KDE's launchers, so a window that is already open comes to
  the front instead of nothing happening
- No outline around windows again: Plasma 6.8 Breeze replaced
  OutlineIntensity with OutlineEnabled, so breezerc and the global theme
  defaults now set OutlineEnabled=false too
- No tree lines beside items in file views (Breeze
  ViewDrawTreeBranchLines=false in breezerc and the global theme defaults)
- The task manager's active and hover lines use the colour scheme's
  accent (and so follow the wallpaper) instead of a fixed light blue
- The session button's power icon matches the system tray's icons at any
  panel height, instead of growing with the panel
- Peek at Desktop uses a light outline icon (nobara-show-desktop-symbolic,
  shipped with the theme) instead of the solid block
- New Nobara Workspaces widget in place of the pager, like Tessel's bar:
  a dot per workspace, the current one a wider pill in the accent colour
  (brightened on dark panels), amber when a window there wants attention;
  click to switch, name in the tooltip
- The panel is a fixed 48 px, the Windows 11 taskbar height, instead of
  following the font size; task icons stay 28 px, with about 10 px above
  and below them
- A new desktop gets a Nobara panel on every screen; Add Panel > Nobara
  still adds a single one
- The panel is a standard panel along the whole screen edge, like Tessel's
  bar: not floating, and no longer capped at 21:9 width on wide screens
- User units install to /usr/lib/systemd/user/ again instead of
  /usr/lib/systemd/user/user/, where systemd never found them
- Folder icons follow the accent colour: a user service picks the Papirus
  folder colour nearest the accent each time it changes, through a small
  per-user overlay of the folder icons at every size (including the 96 and
  128 px ones papirus-folders leaves alone, used for large previews), so no
  root password prompt. A user's own copy of Papirus is never changed.
  Replaces the one-time system-wide switch to violet
- The Nobara wallpaper sets its own accent (#7a6ec8 dark, #5a4eb0 light),
  matching Tessel's, brighter than the one KDE derives from it
- libadwaita (GTK4) apps follow the Nobara colours and wallpaper matching:
  a stylesheet maps their colours onto the KDE colours KDE keeps current in
  ~/.config/gtk-4.0/colors.css; the theme imports it once per user. GTK3
  apps already follow them (the Nobara GTK theme is Breeze GTK)
- New panel layout, arranged like Tessel's bar: power button and workspace
  pager on the left; app menu, pinned apps (App Center, browser, Settings,
  Dolphin) with grouped running apps, then Trash centred; tray, clock and
  Peek at Desktop on the right. 40 px tall at the default font, with icons
  that scale with the panel
- Four virtual desktops by default, so the workspace pager shows
- The panel's power button is now a small Nobara widget
  (org.nobaraproject.session) that opens the logout screen like before, with
  the monochrome symbolic power icon that follows dark and light schemes
- New Nobara app menu (org.nobaraproject.appmenu), laid out like Tessel's:
  Favorites (shown first), All Applications and the categories on the left
  with session and power actions under them, a Frequent row and a grid of
  app tiles on the right, and search on the side nearer the panel. It
  opens centred on its group of panel widgets (the centre group in the
  default panel), not on its icon
- Plasma 6.8 updates:
  - drop the lock screen copy (an unmodified Plasma 6.0 Breeze copy); the
    current Plasma lock screen is used, with the Nobara default wallpaper
  - SDDM theme rebased on Plasma 6.8.4's Breeze theme, keeping Nobara's
    name, background and logo settings, and now showing the clock
  - global theme defaults: fix the splash setting (it never applied),
    use the Breeze widget style (there is no Nobara Qt style) and KWin's
    default window switcher (the old Breeze switcher no longer exists)
  - Aurorae decoration moved into aurorae/themes/Nobara so KWin finds it
  - desktop theme Id now matches its folder (Nobara)
  - nobara-apply-theme.sh no longer re-runs every login: exec stopped it
    before it recorded that it had run
  - theme helper widget: drop Plasma 5 metadata and dead click handlers
- The SDDM theme carries its own copy of its background

* Mon Nov 30 2026 Thomas Crider <gloriouseggroll@gmail.com> - 6.8.3-2
- Security: the nobara-theming polkit action (papirus-folders) no longer allows
  inactive or remote sessions to run it as root; it is now limited to the
  active local session

