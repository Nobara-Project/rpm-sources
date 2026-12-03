%global debug_package %{nil}
%global appdir %{_prefix}/lib/%{name}

Name:           bedrock-on-linux
Version:        2.3.1
Release:        1%{?dist}
Summary:        Run Minecraft Bedrock (Windows GDK) on Linux, multiplayer included
License:        MIT
URL:            https://github.com/Wyze3306/BedrockOnLinux
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/BedrockOnLinux-%{version}.tar.gz
# The launcher is the distribution's build: leave updates to dnf instead of
# replacing it with the upstream release's .rpm from "Update now".
Patch0:         0001-nobara-leave-updates-to-dnf.patch

# Minecraft for Windows and the managed engine only exist for x86-64.
ExclusiveArch:  x86_64

BuildRequires:  python3-devel
BuildRequires:  mingw64-gcc
BuildRequires:  desktop-file-utils

# The bundled wheels' metadata is not packaged here; declare deps by hand.
AutoReqProv:    no
Requires:       python3 >= 3.9
Requires:       python3-pyside6
Requires:       python3-xlib
Requires:       python3-cryptography
Requires:       tar
Requires:       zstd
Requires:       xdg-utils
Requires:       /usr/bin/xrandr
Requires:       ca-certificates
Requires:       (curl or wget)
# xodus-cli opens the Microsoft Store sign-in in an embedded webview.
Requires:       webkit2gtk4.1
Requires:       hicolor-icon-theme
Recommends:     mesa-vulkan-drivers

%description
BedrockOnLinux installs and runs the Windows (GDK) version of Minecraft
Bedrock on Linux. It downloads the game from the Microsoft Store with your
own account, sets up a managed WineGDK-based GDK-Proton prefix and starts it,
with native Microsoft/Xbox sign-in for Friends, Servers and Realms.
No game files are shipped; you supply your own.

%prep
%autosetup -n BedrockOnLinux-%{version} -p1
# Rebuilt from source below.
rm -f bol/injector.exe bol/fullscreen-nudge.exe bol/desktop-bridge.exe

%build
# Build commands from the headers of the src/*.c files.
x86_64-w64-mingw32-gcc -O2 -municode -s -Wl,--no-insert-timestamp \
    src/injector.c -o bol/injector.exe
x86_64-w64-mingw32-gcc -O2 -municode -s -Wl,--no-insert-timestamp \
    src/fullscreen-nudge.c -o bol/fullscreen-nudge.exe
x86_64-w64-mingw32-gcc -O2 -municode -s -Wl,--no-insert-timestamp \
    src/desktop-bridge.c -o bol/desktop-bridge.exe

%install
install -d %{buildroot}%{appdir}/data %{buildroot}%{_bindir}
install -m755 bedrock-on-linux %{buildroot}%{appdir}/bedrock-on-linux
cp -r bol %{buildroot}%{appdir}/bol
find %{buildroot}%{appdir} -name __pycache__ -type d -prune -exec rm -rf {} +
find %{buildroot}%{appdir}/bol -type f -exec chmod 0644 {} +
install -m644 data/icon.png %{buildroot}%{appdir}/data/icon.png
ln -s ../lib/%{name}/bedrock-on-linux %{buildroot}%{_bindir}/bedrock-on-linux
install -Dm644 data/icon.png \
    %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/%{name}.png
install -Dm644 data/%{name}.desktop \
    %{buildroot}%{_datadir}/applications/%{name}.desktop
%py_byte_compile %{python3} %{buildroot}%{appdir}/bol

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop
for exe in injector fullscreen-nudge desktop-bridge; do
    head -c2 %{buildroot}%{appdir}/bol/$exe.exe | grep -q MZ
done
PYTHONPATH=%{buildroot}%{appdir} %{python3} -c \
    'import bol.config as c; assert c.VERSION == "%{version}", c.VERSION; import bol.update'

%files
%license LICENSE
%doc README.md
%{appdir}
%{_bindir}/bedrock-on-linux
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/256x256/apps/%{name}.png

%changelog
* Tue Dec 01 2026 Tom Crider <gloriouseggroll@gmail.com> - 2.3.1-1
- Initial Nobara package of BedrockOnLinux 2.3.1
- Use system PySide6, python-xlib and cryptography instead of bundled wheels
- Rebuild the Windows helper executables from source with mingw64-gcc
- Leave launcher updates to dnf
