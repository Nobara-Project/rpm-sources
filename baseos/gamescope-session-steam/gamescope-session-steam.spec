Name:           gamescope-session-steam
Version:        0.2.git.201.5538cd66
Release:        78%{?dist}
Summary:        Steam Deck Mode session

License:        MIT
URL:            https://github.com/nobara-project/steamdeck-edition-packages
Source0:        %{URL}/releases/download/1.0/gamescope-session-steam.tar.gz
# Snapshot of an up-to-date game-mode Steam client (steamdeck_stable), made by
# make-steam-bootstrap.sh, which says why it replaces SteamOS's own
# (steam-jupiter-stable). It is unpacked into ~/.local/share/Steam on the first
# game-mode session.
%global steam_client_ver 1792618285
Source1:        %{URL}/releases/download/1.0/steam-bootstrap-steamdeck_stable-%{steam_client_ver}.tar.xz

BuildArch:      noarch

Requires:       gamescope-session-plus
Requires:       gamescope
Requires:       edid-decode
Requires:       xprop
Requires:       python3
Requires:       pulseaudio-utils
Requires:       steam
Requires:       opengamepadui

BuildRequires:  systemd-rpm-macros
BuildRequires:  tar

%description
Steam Deck Mode session

# Disable debug packages
%define debug_package %{nil}

%prep
tar -xf %{SOURCE0}

%build

%install
mkdir -p %{buildroot}%{_bindir}/
mkdir -p %{buildroot}%{_datadir}/
mkdir -p %{buildroot}%{_datadir}/gamescope-session-plus/
mkdir -p %{buildroot}%{_libexecdir}/
mkdir -p %{buildroot}%{_sysconfdir}/skel/Desktop/
cp -rv gamescope-session-steam/usr/bin/* %{buildroot}%{_bindir}
cp -rv gamescope-session-steam/usr/share/* %{buildroot}%{_datadir}
cp -rf gamescope-session-steam/usr/libexec/* %{buildroot}%{_libexecdir}/
cp -rf gamescope-session-steam/etc/* %{buildroot}%{_sysconfdir}/
mv gamescope-session-steam/LICENSE .
install -m 644 %{SOURCE1} %{buildroot}%{_datadir}/gamescope-session-plus/bootstraplinux_ubuntu12_32.tar.xz

# This lists all the files that are included in the rpm package and that
# are going to be installed into target system where the rpm is installed.
%files
%license LICENSE
%{_bindir}/steam-http-loader
%{_bindir}/steamos-select-branch
%{_bindir}/steamos-session-select
%{_bindir}/steamos-desktop-return
%{_bindir}/steamos-update
%{_datadir}/applications/gamescope-mimeapps.list
%{_datadir}/applications/steam_http_loader.desktop
%{_datadir}/gamescope-session-plus/sessions.d/steam
%{_datadir}/gamescope-session-plus/bootstraplinux_ubuntu12_32.tar.xz
%{_datadir}/polkit-1/actions/org.nobaraproject.update.policy
%{_datadir}/polkit-1/actions/org.nobaraproject.session.select.policy
%{_datadir}/wayland-sessions/gamescope-session-steam.desktop
%{_datadir}/icons/hicolor/scalable/actions/*
%{_datadir}/icons/hicolor/scalable/places/*
%{_datadir}/icons/breeze-dark/*
%{_sysconfdir}/skel/Desktop/Return.desktop
%{_libexecdir}/os-session-select

# Finally, changes from the latest release of your application are generated from
# your project's Git history. It will be empty until you make first annotated Git tag.
%changelog
{{{ git_dir_changelog }}}
