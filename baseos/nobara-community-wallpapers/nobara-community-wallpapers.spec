Name:           nobara-community-wallpapers
Version:        1.0
Release:        2%{?dist}
Summary:        Community-made wallpapers for Nobara
License:        GPL-2.0-only
URL:            https://github.com/nobara-project/nobara-core-packages
Source0:        %{URL}/releases/download/1.0/nobara-community-wallpapers.tar.gz

BuildArch:      noarch

BuildRequires:  systemd-rpm-macros
# For the one-time KDE theme migration helper.
Requires:       python3

# kde-nobara (the Nobara KDE global theme) is retired. Its wallpapers moved
# here, and this package replaces it on upgrade. The last kde-nobara build
# was 6.8.3-2.
Obsoletes:      kde-nobara < 6.8.3-3
Obsoletes:      kde-nobara-sddm < 6.8.3-3
Obsoletes:      kde-nobara-plasmalogin < 6.8.3-3

%description
Wallpapers made by the Nobara community.

This package also replaces the retired kde-nobara theme. On the first Plasma
login after the upgrade, users who were on the Nobara theme are moved to the
stock Breeze Dark global theme, default lock screen and the stock Plasma panel
layout. Pinned taskbar apps are carried over, and so is the desktop wallpaper
when its image still exists.

%prep
%setup -T -b 0 -q -n nobara-community-wallpapers

%build

%install
mkdir -p %{buildroot}%{_datadir}/wallpapers
cp -a usr/share/wallpapers/. %{buildroot}%{_datadir}/wallpapers/

# The tarball holds only the wallpapers. The one-time kde-nobara theme
# migration helper and its user unit are written out here.
mkdir -p %{buildroot}%{_libexecdir} %{buildroot}%{_userunitdir}
cat > %{buildroot}%{_libexecdir}/nobara-kde-theme-migrate << 'NOBARA_MIGRATE_EOF'
#!/usr/bin/python3
"""One-time, per-user migration off the retired kde-nobara theme.

kde-nobara (the Nobara global theme, Plasma style, colors, window decoration,
GTK theme, splash, SDDM/plasmalogin themes and two panel widgets) has been
retired. Its community wallpapers live on in nobara-community-wallpapers,
which ships this script and runs it once per user, from
nobara-kde-theme-migrate.service, before KWin and plasmashell start.

For a user who was on the Nobara theme it:
  * applies the stock Breeze Dark global theme (colors, Plasma style, window
    decoration, icons, cursor, splash and lock screen);
  * replaces the Nobara panel layout, which is no longer shipped or
    maintained, with the stock Plasma one. Plasma builds the stock layout
    itself when the layout file is missing, so the old file is moved aside
    (to plasma-org.kde.plasma.desktop-appletsrc.nobara-layout.bak). The
    pinned taskbar apps, and the desktop wallpaper if its image still exists,
    are stashed in nobara-layout-migrationrc and put back by a one-time
    Plasma update script (nobara-restore-after-layout-reset.js);
  * in any other layout, swaps the Nobara "Peek at Desktop" widget for the
    stock one, drops the Nobara "Run Command" helper widget and resets widget
    icons that pointed at the removed Nobara icons;
  * resets the lock screen wallpaper if it was the Nobara default or its
    image no longer exists;
  * points GTK apps and Konsole away from the removed Nobara themes.

Every step only acts when it finds a Nobara reference, so running it for a
user who never used the theme changes nothing. A stamp file in
$XDG_STATE_HOME/nobara makes it run only once.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
STATE = Path(os.environ.get("XDG_STATE_HOME") or HOME / ".local" / "state")
# Bump the stamp name when a later package version adds migration steps, so
# users who already ran an older version run it again. Every step is safe to
# repeat.
STAMP = STATE / "nobara" / "kde-theme-migrated-2"
KDEDEFAULTS = CONFIG / "kdedefaults"

NOBARA_LNF = "org.nobaraproject.desktop"
TARGET_LNF = "org.kde.breezedark.desktop"

OLD_SHOWDESKTOP = "org.kde.plasma.nobara.showdesktop"
NEW_SHOWDESKTOP = "org.kde.plasma.showdesktop"
OLD_RUNCOMMAND = "com.kde.plasma.nobara.runcommand"

# Icons kde-nobara shipped. A panel widget configured with one of them (the
# app menu button uses nobara-app-menu-icon) shows a blank icon once they are
# gone; dropping the setting gives the widget back its default icon.
REMOVED_ICON_RX = re.compile(
    r"^icon=(?:\S*/)?(?:nobara-app-menu-icon|nobara-desktop-(?:show|hide)-symbolic)(?:\.svg)?\s*$")

# Lock screen settings that came from kde-nobara.
LOCKSCREEN_MARKERS = (
    NOBARA_LNF,
    "/usr/share/plasmalogin/wallpapers/nobara/",
    "/usr/share/wallpapers/nobara-winds1.webp",
)


def log(msg):
    print(msg, flush=True)


def read(path):
    try:
        return path.read_text(encoding="utf-8", errors="surrogateescape")
    except (FileNotFoundError, NotADirectoryError):
        return None


def write(path, text, backup=False):
    if backup:
        bak = path.with_name(path.name + ".nobara-theme-migration.bak")
        if not bak.exists():
            shutil.copy2(path, bak)
    tmp = path.with_name(path.name + ".nobara-tmp")
    tmp.write_text(text, encoding="utf-8", errors="surrogateescape")
    shutil.copymode(path, tmp)
    os.replace(tmp, path)


def any_match(paths, pattern):
    rx = re.compile(pattern, re.MULTILINE)
    return any(rx.search(read(p) or "") for p in paths)


def uses_nobara_theme():
    kdeglobals = [CONFIG / "kdeglobals", KDEDEFAULTS / "kdeglobals"]
    return (
        (read(KDEDEFAULTS / "package") or "").strip() == NOBARA_LNF
        or any_match(kdeglobals, r"^LookAndFeelPackage=" + re.escape(NOBARA_LNF) + r"\s*$")
        or any_match(kdeglobals, r"^(ColorScheme|widgetStyle)=Nobara\s*$")
        or any_match([CONFIG / "plasmarc", KDEDEFAULTS / "plasmarc"], r"^name=Nobara\s*$")
        or any_match([CONFIG / "kwinrc", KDEDEFAULTS / "kwinrc"], r"__aurorae__svg__Nobara")
        or any_match([CONFIG / "ksplashrc", KDEDEFAULTS / "ksplashrc"], r"^Theme=org\.nobaraproject")
    )


def apply_breeze_dark():
    if not uses_nobara_theme():
        return True
    tool = shutil.which("plasma-apply-lookandfeel")
    if not tool:
        log("plasma-apply-lookandfeel not found; leaving the global theme alone")
        return True
    # No compositor is up yet: the tool only writes config, so run it offscreen.
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    res = subprocess.run([tool, "--apply", TARGET_LNF], env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, timeout=20)
    if res.returncode != 0:
        log(f"applying {TARGET_LNF} failed ({res.returncode}): {res.stdout.strip()}")
        return False
    log(f"applied {TARGET_LNF} in place of {NOBARA_LNF}")
    return True


GROUP_RX = re.compile(r"^\[.*\]\s*$")
APPLET_RX = re.compile(r"^\[Containments\]\[(\d+)\]\[Applets\]\[(\d+)\](.*)$")
GENERAL_RX = re.compile(r"^\[Containments\]\[(\d+)\]\[General\]\s*$")


TASK_MANAGERS = ("org.kde.plasma.icontasks", "org.kde.plasma.taskmanager")
DESKTOP_CONTAINMENTS = ("org.kde.plasma.folder", "org.kde.desktopcontainment")
CONTAINMENT_RX = re.compile(r"^\[Containments\]\[(\d+)\]\s*$")
APPLETSRC = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"
LAYOUT_STASH = CONFIG / "nobara-layout-migrationrc"


def parse_groups(text):
    """Map each [group] header of a KConfig file to its raw key=value pairs."""
    groups = {}
    group = None
    for line in text.splitlines():
        s = line.strip()
        if GROUP_RX.match(s):
            group = s
            groups.setdefault(group, {})
        elif group and "=" in s and not s.startswith("#"):
            key, value = s.split("=", 1)
            groups[group][key] = value
    return groups


def split_kconfig_list(raw):
    """Split a raw KConfig list value on its unescaped commas."""
    items, cur, i = [], "", 0
    while i < len(raw):
        c = raw[i]
        if c == "\\" and i + 1 < len(raw):
            # "\," is a literal comma; keep every other escape for KConfig.
            cur += "," if raw[i + 1] == "," else raw[i:i + 2]
            i += 2
            continue
        if c == ",":
            items.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    items.append(cur)
    return [item for item in items if item]


def image_exists(raw):
    path = raw.strip()
    if path.startswith("file://"):
        path = path[len("file://"):]
    return bool(path) and Path(path).exists()


def is_nobara_layout(text):
    # A layout made from the Nobara panel template: its widgets, or its app
    # menu icon if 1.0-1 already swapped the widgets (and left a backup).
    return (any(marker in text for marker in (OLD_SHOWDESKTOP, OLD_RUNCOMMAND))
            or "icon=nobara-app-menu-icon" in text
            or APPLETSRC.with_name(APPLETSRC.name + ".nobara-theme-migration.bak").exists())


def reset_nobara_layout():
    text = read(APPLETSRC)
    if text is None or not is_nobara_layout(text):
        return
    groups = parse_groups(text)

    # Pinned apps of the first task manager that has any.
    launchers = []
    for group, keys in groups.items():
        m = APPLET_RX.match(group)
        if m and not m.group(3) and keys.get("plugin") in TASK_MANAGERS:
            general = groups.get(f"[Containments][{m.group(1)}][Applets][{m.group(2)}][Configuration][General]", {})
            launchers = split_kconfig_list(general.get("launchers", ""))
            if launchers:
                break

    # Desktop wallpaper per screen, when it is a picture that still exists.
    wallpapers = {}
    for group, keys in groups.items():
        m = CONTAINMENT_RX.match(group)
        if not m or keys.get("plugin") not in DESKTOP_CONTAINMENTS:
            continue
        if keys.get("wallpaperplugin", "org.kde.image") != "org.kde.image":
            continue
        image = groups.get(f"[Containments][{m.group(1)}][Wallpaper][org.kde.image][General]", {}).get("Image", "")
        screen = keys.get("lastScreen", "0")
        if image_exists(image) and screen not in wallpapers:
            wallpapers[screen] = image

    stash = ["[Launchers]\n", f"count={len(launchers)}\n"]
    stash += [f"{i}={item}\n" for i, item in enumerate(launchers)]
    stash += ["\n[Wallpapers]\n"]
    stash += [f"screen{screen}={image}\n" for screen, image in sorted(wallpapers.items())]
    tmp = LAYOUT_STASH.with_name(LAYOUT_STASH.name + ".nobara-tmp")
    tmp.write_text("".join(stash), encoding="utf-8", errors="surrogateescape")
    os.replace(tmp, LAYOUT_STASH)

    # With no layout file, plasmashell builds the stock layout on start.
    bak = APPLETSRC.with_name(APPLETSRC.name + ".nobara-layout.bak")
    if bak.exists():
        APPLETSRC.unlink()
    else:
        os.replace(APPLETSRC, bak)

    # Panel sizes and positions are kept per containment id in plasmashellrc;
    # drop them so the stale ones do not land on the new panel.
    shellrc = CONFIG / "plasmashellrc"
    old = read(shellrc)
    if old is not None:
        out, group = [], ""
        for line in old.splitlines(keepends=True):
            s = line.strip()
            if GROUP_RX.match(s):
                group = s
            if not group.startswith("[PlasmaViews]"):
                out.append(line)
        new = "".join(out)
        if new != old:
            write(shellrc, new)
    log(f"replaced the Nobara panel layout with the stock one "
        f"({len(launchers)} pinned apps and {len(wallpapers)} wallpapers carried over)")


def fix_panel_widgets():
    path = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"
    text = read(path)
    if text is None or not any(marker in text for marker in (
            OLD_SHOWDESKTOP, OLD_RUNCOMMAND, "icon=nobara-", "/nobara-")):
        return
    lines = text.splitlines(keepends=True)

    # Applets (containment id, applet id) that are the Run Command helper.
    drop = set()
    group = None
    for line in lines:
        s = line.rstrip("\r\n")
        if GROUP_RX.match(s):
            group = s
            continue
        m = APPLET_RX.match(group or "")
        if m and not m.group(3) and s == "plugin=" + OLD_RUNCOMMAND:
            drop.add((m.group(1), m.group(2)))

    out = []
    group = None
    skipping = False
    for line in lines:
        s = line.rstrip("\r\n")
        if GROUP_RX.match(s):
            group = s
            m = APPLET_RX.match(s)
            skipping = bool(m and (m.group(1), m.group(2)) in drop)
            if skipping:
                continue
        elif skipping:
            continue
        elif APPLET_RX.match(group or "") and REMOVED_ICON_RX.match(s):
            continue
        else:
            m = APPLET_RX.match(group or "")
            if m and not m.group(3) and s == "plugin=" + OLD_SHOWDESKTOP:
                line = line.replace(OLD_SHOWDESKTOP, NEW_SHOWDESKTOP)
            g = GENERAL_RX.match(group or "")
            if g and s.startswith("AppletOrder="):
                gone = {a for c, a in drop if c == g.group(1)}
                if gone:
                    order = [a for a in s[len("AppletOrder="):].split(";") if a and a not in gone]
                    line = "AppletOrder=" + ";".join(order) + "\n"
        out.append(line)

    # Drop blank lines left behind by removed groups.
    new = re.sub(r"\n{3,}", "\n\n", "".join(out))
    if new != text:
        write(path, new, backup=True)
        log("replaced Nobara panel widgets and icons with stock ones")


def strip_lines(path, keep):
    """Rewrite path keeping only the lines for which keep(group, line) is true."""
    text = read(path)
    if text is None:
        return False
    out = []
    group = ""
    for line in text.splitlines(keepends=True):
        s = line.rstrip("\r\n")
        if GROUP_RX.match(s):
            group = s
        elif not keep(group, s):
            continue
        out.append(line)
    new = "".join(out)
    if new != text:
        write(path, new)
        return True
    return False


def reset_lockscreen():
    def keep(group, line):
        if not group.startswith("[Greeter]"):
            return True
        if any(marker in line for marker in LOCKSCREEN_MARKERS):
            return False
        # A lock screen picture that is gone (kde-nobara's old wallpapers).
        if line.startswith("Image=") and not image_exists(line[len("Image="):]):
            return False
        return True

    if strip_lines(CONFIG / "kscreenlockerrc", keep):
        log("reset the lock screen to the default theme and wallpaper")


def substitute(path, pattern, repl):
    text = read(path)
    if text is None:
        return False
    new = re.sub(pattern, repl, text, flags=re.MULTILINE)
    if new != text:
        write(path, new)
        return True
    return False


def fix_gtk():
    changed = False
    for p in (CONFIG / "gtk-3.0" / "settings.ini", CONFIG / "gtk-4.0" / "settings.ini"):
        changed |= substitute(p, r"^(gtk-theme-name\s*=\s*)Nobara\s*$", r"\1Breeze")
    changed |= substitute(HOME / ".gtkrc-2.0", r'^(gtk-theme-name\s*=\s*)"Nobara"\s*$', r'\1"Breeze"')
    changed |= substitute(CONFIG / "xsettingsd" / "xsettingsd.conf", r'^(Net/ThemeName\s+)"Nobara"\s*$', r'\1"Breeze"')

    gsettings = shutil.which("gsettings")
    if gsettings:
        key = ["org.gnome.desktop.interface", "gtk-theme"]
        try:
            cur = subprocess.run([gsettings, "get", *key], capture_output=True,
                                 text=True, timeout=10).stdout.strip()
            if cur == "'Nobara'":
                subprocess.run([gsettings, "set", *key, "Breeze"], timeout=10)
                changed = True
        except subprocess.TimeoutExpired:
            log("gsettings timed out; GTK theme in dconf left alone")
    if changed:
        log("switched the GTK theme from Nobara to Breeze")


def fix_konsole():
    if strip_lines(CONFIG / "konsolerc", lambda g, l: l != "DefaultProfile=Nobara.profile"):
        log("Konsole default profile reset")


def main():
    ok = True
    steps = (apply_breeze_dark, reset_nobara_layout, fix_panel_widgets,
             reset_lockscreen, fix_gtk, fix_konsole)
    for step in steps:
        try:
            if step() is False:
                ok = False
        except Exception as e:  # keep going: one broken file must not block the rest
            log(f"{step.__name__} failed: {e}")
            ok = False

    try:
        (CONFIG / "nobara-theme-first-apply").unlink()
    except FileNotFoundError:
        pass

    if ok:
        STAMP.parent.mkdir(parents=True, exist_ok=True)
        STAMP.touch()
    # Never fail the unit: the session must start regardless.
    return 0


if __name__ == "__main__":
    sys.exit(main())
NOBARA_MIGRATE_EOF
chmod 0755 %{buildroot}%{_libexecdir}/nobara-kde-theme-migrate

cat > %{buildroot}%{_userunitdir}/nobara-kde-theme-migrate.service << 'NOBARA_UNIT_EOF'
[Unit]
Description=Move this user off the retired Nobara KDE theme (one-time)
Documentation=file:///usr/libexec/nobara-kde-theme-migrate
# Runs once per user, before the compositor, splash and shell read their
# config, so the first session after the upgrade already comes up Breeze Dark.
Before=plasma-kwin_wayland.service plasma-ksplash.service plasma-kded6.service plasma-ksmserver.service plasma-plasmashell.service
ConditionPathExists=!%%S/nobara/kde-theme-migrated-2

[Service]
Type=oneshot
ExecStart=/usr/libexec/nobara-kde-theme-migrate
TimeoutStartSec=30s
Slice=session.slice

[Install]
WantedBy=plasma-core.target
NOBARA_UNIT_EOF
chmod 0644 %{buildroot}%{_userunitdir}/nobara-kde-theme-migrate.service

# Plasma runs each script in this folder once per user, after it loads the
# layout: this one puts back what nobara-kde-theme-migrate stashed when it
# replaced a Nobara panel layout with the stock one.
mkdir -p %{buildroot}%{_datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates
cat > %{buildroot}%{_datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/nobara-restore-after-layout-reset.js << 'NOBARA_JS_EOF'
// Put the pinned taskbar apps and the desktop wallpaper back after
// /usr/libexec/nobara-kde-theme-migrate replaced a retired Nobara panel
// layout with the stock one. Without its stash this does nothing.
var stash = ConfigFile("nobara-layout-migrationrc", "Launchers");
var count = parseInt(stash.readEntry("count") || "0", 10);
var launchers = [];
for (var i = 0; i < count; ++i) {
    var item = stash.readEntry(String(i));
    if (item) {
        launchers.push(String(item));
    }
}
if (launchers.length > 0) {
    panels().forEach(function (panel) {
        panel.widgets().forEach(function (widget) {
            if (widget.type === "org.kde.plasma.icontasks" || widget.type === "org.kde.plasma.taskmanager") {
                widget.currentConfigGroup = ["General"];
                widget.writeConfig("launchers", launchers);
            }
        });
    });
}
stash.deleteEntry("count");
for (var j = 0; j < count; ++j) {
    stash.deleteEntry(String(j));
}

var walls = ConfigFile("nobara-layout-migrationrc", "Wallpapers");
desktops().forEach(function (desktop) {
    var image = walls.readEntry("screen" + desktop.screen);
    if (image) {
        desktop.wallpaperPlugin = "org.kde.image";
        desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
        desktop.writeConfig("Image", String(image));
    }
});
walls.keyList.forEach(function (key) {
    walls.deleteEntry(key);
});
NOBARA_JS_EOF
chmod 0644 %{buildroot}%{_datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/nobara-restore-after-layout-reset.js

mkdir -p %{buildroot}%{_userunitdir}/plasma-core.target.wants
ln -s ../nobara-kde-theme-migrate.service %{buildroot}%{_userunitdir}/plasma-core.target.wants/nobara-kde-theme-migrate.service

%posttrans
# Clean up what kde-nobara left behind once it has been removed.
if [ ! -d %{_datadir}/sddm/themes/nobara ]; then
    # Fall back to the distribution's default SDDM theme.
    for f in %{_sysconfdir}/sddm.conf %{_sysconfdir}/sddm.conf.d/*.conf; do
        [ -f "$f" ] && sed -i '/^Current=nobara[[:space:]]*$/d' "$f"
    done
fi
if [ ! -d %{_datadir}/plasmalogin/wallpapers/nobara ]; then
    # Login screen wallpaper pointing at the removed Nobara image: use the default.
    for f in %{_sysconfdir}/plasmalogin.conf %{_sysconfdir}/plasmalogin.conf.d/*.conf; do
        [ -f "$f" ] && sed -i '\|^Image=\(file:/*\)\?/*usr/share/plasmalogin/wallpapers/nobara/|d' "$f"
    done
fi
# kde-nobara listed only the files in these folders, so removing it leaves the
# folders behind, empty. An empty theme folder still looks like an installed
# theme to some tools: remove the ones that are empty.
for d in %{_datadir}/plasma/look-and-feel/org.nobaraproject.desktop \
         %{_datadir}/plasma/desktoptheme/Nobara \
         %{_datadir}/plasma/layout-templates/org.kde.plasma.desktop.nobaraPanel \
         %{_datadir}/plasma/plasmoids/org.kde.plasma.nobara.showdesktop \
         %{_datadir}/plasma/plasmoids/com.kde.plasma.nobara.runcommand \
         %{_datadir}/themes/Nobara \
         %{_datadir}/sddm/themes/nobara \
         %{_datadir}/plasmalogin/wallpapers/nobara; do
    [ -d "$d" ] && find "$d" -depth -type d -empty -delete 2>/dev/null
done
# kde-nobara enabled these user units globally but never disabled them.
rm -f %{_sysconfdir}/systemd/user/default.target.wants/nobara-clean-theme-login.service \
      %{_sysconfdir}/systemd/user/shutdown.target.wants/nobara-clean-theme-logout.service
:

%files
%license LICENSE
%dir %{_datadir}/wallpapers
%{_datadir}/wallpapers/[Nn]obara-*
%{_libexecdir}/nobara-kde-theme-migrate
%{_userunitdir}/nobara-kde-theme-migrate.service
%{_datadir}/plasma/shells/org.kde.plasma.desktop/contents/updates/nobara-restore-after-layout-reset.js
%dir %{_userunitdir}/plasma-core.target.wants
%{_userunitdir}/plasma-core.target.wants/nobara-kde-theme-migrate.service

%changelog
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
