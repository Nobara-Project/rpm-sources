#!/bin/bash
# Makes the Steam client snapshot that gamescope-session-steam ships as
# /usr/share/gamescope-session-plus/bootstraplinux_ubuntu12_32.tar.xz, from an
# up-to-date Steam install of game mode (the steamdeck_stable client).
#
# Usage: make-steam-bootstrap.sh [STEAM_DIR] [OUTPUT_DIR]
#   STEAM_DIR   default ~/.local/share/Steam
#   OUTPUT_DIR  default the current folder
#
# Run it on a game-mode install after Steam has finished updating, with Steam
# not running. The output is named after the client version, e.g.
# steam-bootstrap-steamdeck_stable-1792618285.tar.xz.
#
# Why not SteamOS's own snapshot (steam-jupiter-stable): the session unpacks the
# snapshot on first boot, and Steam then updates it before it starts. That
# snapshot holds no install manifest, so Steam downloads the whole client
# again, and its updater (built October 2025) shows its progress only on a
# console: the screen stays black for the whole download. This snapshot keeps
# the install manifests, so Steam starts without downloading until Valve
# releases a newer client. Its updater, too, is a recent one, which draws a
# progress window when it does download.
#
# Left out: the user's data (config, logs, caches, games), the downloaded
# update packages, and the runtimes' working copies. Steam re-creates those,
# and the working copies hold symlinks to the user's home folder.
set -euo pipefail

steam=$(realpath "${1:-$HOME/.local/share/Steam}")
out=$(realpath "${2:-.}")

die() { echo "make-steam-bootstrap: $*" >&2; exit 1; }

[ -x "$steam/steam.sh" ] || die "$steam is not a Steam install"
if [ ! -e "$steam/package/steam_client_steamdeck_stable_ubuntu12.installed" ] &&
   [ -e "$steam/package/steam_client_ubuntu12.installed" ]; then
    die "$steam holds the desktop client (stable), not the game-mode one (steamdeck_stable).
Game mode runs Steam with -steamdeck, which switches it to steamdeck_stable, so a
snapshot of this install would make the first game-mode boot download the whole
client again. Run this on a machine whose Steam has updated in game mode, with
that session stopped."
fi
for f in ubuntu12_32/steam steamrt64/steam \
         package/steam_client_steamdeck_stable_ubuntu12.installed \
         package/steam_client_steamdeck_stable_ubuntu12.manifest \
         package/steam_client_steamdeck_stable_steamrt64.installed; do
    [ -e "$steam/$f" ] || die "$steam/$f is missing: not an updated game-mode (steamdeck_stable) Steam install"
done
for pid in $(pgrep -x 'steam|steamwebhelper' || true); do
    case $(readlink "/proc/$pid/exe" 2>/dev/null) in
        "$steam"/*) die "Steam is running from $steam; quit it first" ;;
    esac
done

version=$(sed -n 's/^[[:space:]]*"version"[[:space:]]*"\([0-9]*\)".*/\1/p' \
    "$steam/package/steam_client_steamdeck_stable_ubuntu12.manifest" | head -1)
[ -n "$version" ] || die "no client version in the manifest"

excludes=(
    --exclude=./config --exclude=./logs --exclude=./appcache --exclude=./userdata
    --exclude=./steamapps --exclude=./depotcache --exclude=./dumps
    --exclude=./registry.vdf --exclude='./ssfn*' --exclude='./*.pid'
    --exclude='./package/*.zip*' --exclude=./package/steam_client_metrics.bin
    --exclude=./package/tmp
    --exclude=./ubuntu12_32/steam-runtime --exclude=./ubuntu12_32/steam-runtime.old
    --exclude=./steamrt64/pv-runtime/steam-runtime-steamrt/var
)

# An absolute symlink left after the excludes would point into this machine.
cd "$steam"
links=$(tar "${excludes[@]}" -cf - . | tar -tvf - | awk '$1 ~ /^l/ && $NF ~ /^\//' || true)
[ -z "$links" ] || die "absolute symlinks would be packed:
$links"

file=$out/steam-bootstrap-steamdeck_stable-$version.tar.xz
tar --sort=name --owner=0 --group=0 --numeric-owner "${excludes[@]}" -cf - . \
    | xz -T0 -6 > "$file.tmp"
mv "$file.tmp" "$file"
echo "$file"
