Name:           nobara-community-wallpapers
Version:        1.0
Release:        4%{?dist}
Summary:        Community-made wallpapers for Nobara
License:        GPL-2.0-only
URL:            https://github.com/nobara-project/nobara-core-packages
Source0:        %{URL}/releases/download/1.0/nobara-community-wallpapers.tar.gz

BuildArch:      noarch

# These wallpapers used to ship in kde-nobara, which was briefly retired in
# favour of this package. kde-nobara is back from 6.8.4 on (without the
# wallpapers, which it now requires from here). Conflicts, not Obsoletes: with
# Obsoletes, updates replaced an old kde-nobara with this package alone and
# removed the theme.
Conflicts:      kde-nobara < 6.8.3-3
Conflicts:      kde-nobara-sddm < 6.8.3-3
Conflicts:      kde-nobara-plasmalogin < 6.8.3-3

%description
Wallpapers made by the Nobara community.

%prep
%setup -T -b 0 -q -n nobara-community-wallpapers

%build

%install
mkdir -p %{buildroot}%{_datadir}/wallpapers
cp -a usr/share/wallpapers/. %{buildroot}%{_datadir}/wallpapers/
mkdir -p %{buildroot}%{_datadir}/gnome-background-properties
cp -a usr/share/gnome-background-properties/. %{buildroot}%{_datadir}/gnome-background-properties/

%files
%license LICENSE
%dir %{_datadir}/wallpapers
%{_datadir}/wallpapers/[Nn]obara-*
%dir %{_datadir}/gnome-background-properties
%{_datadir}/gnome-background-properties/nobara-*.xml

%changelog
* Tue Dec 15 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0-4
- Stop obsoleting old kde-nobara builds, now that the theme is back: updates
  replaced kde-nobara with the wallpapers alone, removing the theme. Conflict
  with the builds that still carried the wallpapers instead

* Thu Dec 10 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0-3
- Add Hexfield (Nobara-Hexfield), the new Nobara KDE default: a KDE
  wallpaper package with 16:9, 16:10, 21:9 and 32:9 images; its Blender
  source (sources/hexfield, not installed) is in the tarball for re-rendering.
  It is also listed in GNOME Settings (Appearance), and is the GNOME default
  through desktop-backgrounds-gnome
- Wallpapers only: the kde-nobara theme is back, so drop the one-time
  migration to Breeze Dark (script, user service, Plasma update script) and
  the login-screen and leftover-theme cleanup it ran at install time

* Wed Dec 09 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0-2
- Replace the Nobara panel layout, which is no longer shipped or maintained,
  with the stock Plasma layout; pinned taskbar apps are carried over, and so
  is the desktop wallpaper when its image still exists
- The app menu button kept the removed Nobara icon and showed a blank icon:
  widgets set to a removed Nobara icon go back to their default
- Reset a lock screen wallpaper whose image no longer exists
- Remove the empty Nobara theme folders that kde-nobara left behind
- Run the migration again for users who already ran the 1.0-1 one

* Mon Dec 07 2026 Thomas Crider <gloriouseggroll@gmail.com> - 1.0-1
- Initial package: the community wallpapers formerly shipped in kde-nobara
- Replaces the retired kde-nobara, kde-nobara-sddm and kde-nobara-plasmalogin;
  users on the Nobara theme are moved to Breeze Dark on their next login
