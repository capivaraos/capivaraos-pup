# capivaraos-branding: visual identity of CapivaraOS Pup (Fedora, Xfce)
#
# Xfce counterpart of the KDE spin's capivaraos-branding.spec: "About" icons,
# Plymouth boot theme, LightDM background, /etc/os-release, /etc/issue,
# default avatar and default Xfce wallpaper.
#
# Main differences from the KDE version (a light spin, with no third-party
# theme such as WhiteSur):
#   - No Plasma-style wallpaper packages: Xfce has no such mechanism, and the
#     files in /usr/share/backgrounds/capivaraos/ already show up in the
#     xfdesktop wallpaper picker.
#   - Login screen: LightDM (lightdm-gtk-greeter), not SDDM.
#   - Keeps the default Fedora Xfce GTK and icon themes (Greybird/Adwaita),
#     with no third-party decoration.

Name:           capivaraos-branding
Version:        2.0.1
# The ".pup" suffix: all three spins build a package with this same Name and
# share ~/rpmbuild, so without it two spins at the same Version-Release produce
# identical file names. With the suffix a collision is impossible.
#
# 2.x pre-releases follow the Fedora scheme "0.N.alphaN.<dist>.pup"
# (0.1.alpha1, 0.2.alpha2, ...). NEVRA 2.0.0-0.1.alpha1 < 2.0.0-1, so dnf
# never updates backwards. Development builds are labelled "preview".
Release:        3%{?dist}.pup
# Pre-release label (alphaN) in os-release, issue, issue.net and VARIANT. The
# strings below use the conditional %%{?cos_label}: when the cos_label macro is
# defined they read "Pup 2.0.0 (<value>, preview)"; otherwise "Pup 2.0.0".
# fastfetch and About read os-release, so the label must match the ISO name.
# For a preview build, define the macro on a line right below Release, outside
# a comment (rpm processes the directive even in a commented line), e.g.:
# %%global cos_label alphaN
Summary:        Identidade visual, wallpapers e branding padrão do CapivaraOS Pup 2.0.1%{?cos_label: (preview)}

License:        GPL-3.0-or-later AND LicenseRef-CapivaraOS-Trademark
URL:            https://capivaraos.org
BuildArch:      noarch

Source0:        %{name}-%{version}.tar.gz

BuildRequires:  ImageMagick
# /usr/bin/convert or /usr/bin/magick
Requires:       plymouth
Requires:       lightdm-gtk
# libnotify: notify-send for the new-version notice (capivaraos-update-notify).
# Its user timer and service are in this package.
Requires:       libnotify
# The wallpapers come from capivaraos-wallpapers, which has its own Version.
# This dependency is not optional: DEFAULT_WP (install section) points to
# /usr/share/backgrounds/capivaraos/, which that package provides. The version
# is deliberately loose (>=, not =) so this package can move to a new version
# without the images.
Requires:       capivaraos-wallpapers >= 2.0.0

# No "Conflicts: desktop-backgrounds-compat": xfdesktop and lightdm-gtk require
# that package, so conflicting with it would make Xfce uninstallable alongside
# this one. It stays installed (only Fedora's default wallpapers), and the
# active wallpaper is set through posttrans and /etc/skel instead.

%description
Pacote de identidade visual do CapivaraOS Pup 2.0.1%{?cos_label: (preview)}: o conjunto de
wallpapers da marca do CapivaraOS 2.x (moonlight/sunset/dev/comics/abstract),
compartilhado com as demais spins (Marsh e Snout), padrão "Luar" (moonlight);
conjunto de ícones "capivaraos-logo" e "capivaraos-full-logo", tema Plymouth de
boot, tela de login LightDM, /etc/os-release, /etc/issue e wallpaper padrão do
Xfce. Os wallpapers padrão adicionais continuam vindo do pacote f45-backgrounds-xfce
da base.

%prep
%setup -q

%build
set -e
CONVERT=convert
command -v convert >/dev/null 2>&1 || CONVERT=magick

# ── 1. hicolor icons "capivaraos-logo" (capybara only, no text) ───────────────
mkdir -p build/icons
for SIZE in 16 22 24 32 48 64 96 128 256 512; do
    mkdir -p "build/icons/hicolor/${SIZE}x${SIZE}/apps"
    "$CONVERT" icons/capivaraos-logo.png -resize "${SIZE}x${SIZE}" \
        "build/icons/hicolor/${SIZE}x${SIZE}/apps/capivaraos-logo.png"
done

# ── 2. hicolor icons "capivaraos-full-logo" (capybara + "CapivaraOS") ─────────
for SIZE in 16 22 24 32 48 64 96 128 256 512; do
    mkdir -p "build/icons/hicolor/${SIZE}x${SIZE}/apps"
    "$CONVERT" backgrounds/CapivaraOS_Logo.png -background none -gravity center \
        -extent 1536x1536 -resize "${SIZE}x${SIZE}" \
        "build/icons/hicolor/${SIZE}x${SIZE}/apps/capivaraos-full-logo.png"
done

# ── 3. White icon for desktop launchers ("Instalar CapivaraOS" etc.) ──────────
mkdir -p build/pixmaps
"$CONVERT" icons/capivaraos-logo.png -fill white -colorize 100% \
    -resize 256x256 build/pixmaps/capivaraos-white.png

# ── 4. Default avatar (.face): white capybara on navy ─────────────────────────
# White capybara on navy #1E2F4E (the logo's navy), as in Marsh and Snout. The
# greeter shows it in a circle, which the navy square fills. Built from the
# versioned square icon icons/capivaraos-logo.png (no text, with alpha),
# coloured white with the alpha kept, on a navy square: not a fixed-coordinate
# -crop of the master logo (see 4b).
"$CONVERT" icons/capivaraos-logo.png -colorspace sRGB -fill white -colorize 100% \
    -gravity center -background '#1E2F4E' -extent 900x900 -flatten \
    -resize 256x256 build/pixmaps/capivaraos-face.png

# ── 4b. Square logo (capybara head) for Cockpit / Anaconda WebUI ──────────────
# Cockpit (used by Anaconda WebUI, the live ISO's graphical installer) picks
# /usr/share/cockpit/branding/<ID> from ID= in /etc/os-release, falling back to
# ID_LIKE= ("fedora" here) when no folder matches ID. Without this, the
# installer shows the Fedora logo.
#
# It uses the capybara's head, not the whole body: the body is a wide ~2.5:1
# silhouette that shrinks to a thin strip inside the CSS's small square box
# (".logo", 2rem x 2rem), however much the padding is reduced. A roughly
# square head crop fills the box.
mkdir -p build/cockpit
# The head comes from icons/capivaraos-head.png (460x460, square canvas,
# transparent background), a versioned asset, not a fixed-coordinate -crop of
# the master logo: such a crop breaks silently whenever the artwork changes.
"$CONVERT" icons/capivaraos-head.png \
    -resize 256x256 build/cockpit/logo.png
"$CONVERT" build/cockpit/logo.png -resize 32x32 build/cockpit/favicon.ico

# ── 5. White logo for the Plymouth splash (boot and shutdown) ─────────────────
mkdir -p build/plymouth
"$CONVERT" backgrounds/CapivaraOS_Logo.png -fill white -colorize 100% \
    -resize 320x320 build/plymouth/logo.png

# White spinner (rotating arc) shown just below the logo on the splash.
mkdir -p build/plymouth/spinner
"$CONVERT" -size 64x64 xc:none -stroke white -strokewidth 5 \
    -fill none -draw "stroke-linecap round arc 12,12 52,52 0,300" \
    build/plymouth/spinner-base.png
for i in $(seq 0 29); do
    ANG=$(( i * 12 ))
    "$CONVERT" build/plymouth/spinner-base.png -background none \
        -distort SRT ${ANG} +repage "build/plymouth/spinner/${i}.png"
done

# Password prompt for an encrypted disk (LUKS), pre-rendered as PNG. The prompt
# runs in the initramfs, which ships no libpango/libcairo, so Plymouth's
# Image.Text() draws nothing there (only images such as the logo and spinner
# show up), and a text prompt is invisible: the boot looks frozen.
# Font: pick an installed sans; skip the variable font (its path contains
# [wght], which ImageMagick mishandles), fall back to Liberation (always
# present), and finally to ImageMagick's own default with no -font.
PWFONT=$(fc-match -f '%%{file}' sans-serif 2>/dev/null || true)
case "$PWFONT" in *'['*|'') PWFONT= ;; esac
[ -n "$PWFONT" ] && [ -f "$PWFONT" ] || PWFONT=/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf
[ -f "$PWFONT" ] || PWFONT=
PWFONTOPT=""
[ -n "$PWFONT" ] && PWFONTOPT="-font $PWFONT"
"$CONVERT" -background none -fill white $PWFONTOPT -pointsize 26 \
    label:"Type password to unlock disk" \
    build/plymouth/password_prompt.png
# Password field: rounded rectangle (translucent border, light fill) so it
# reads as a place to type. The bullets are drawn inside it.
"$CONVERT" -size 360x48 xc:none \
    -stroke 'rgba(255,255,255,0.55)' -strokewidth 2 \
    -fill 'rgba(255,255,255,0.07)' \
    -draw "roundrectangle 1,1 358,46 12,12" \
    build/plymouth/password_field.png
# White bullet: the script draws one per typed character.
"$CONVERT" -size 18x18 xc:none -fill white -draw "circle 9,9 9,2" \
    build/plymouth/bullet.png

%install
set -e
DEFAULT_WP=%{_datadir}/backgrounds/capivaraos/capivaraos-wp-rio.png

# ── Pixmaps ──────────────────────────────────────────────────────────────────
install -d %{buildroot}%{_datadir}/pixmaps
install -m 0644 icons/capivaraos.png %{buildroot}%{_datadir}/pixmaps/capivaraos.png
install -m 0644 icons/capivaraos-logo.png %{buildroot}%{_datadir}/pixmaps/capivaraos-logo.png
install -m 0644 build/pixmaps/capivaraos-white.png %{buildroot}%{_datadir}/pixmaps/capivaraos-white.png

# ── hicolor icons ─────────────────────────────────────────────────────────────
for SIZE in 16 22 24 32 48 64 96 128 256 512; do
    install -d %{buildroot}%{_datadir}/icons/hicolor/${SIZE}x${SIZE}/apps
    install -m 0644 "build/icons/hicolor/${SIZE}x${SIZE}/apps/capivaraos-logo.png" \
        %{buildroot}%{_datadir}/icons/hicolor/${SIZE}x${SIZE}/apps/
    install -m 0644 "build/icons/hicolor/${SIZE}x${SIZE}/apps/capivaraos-full-logo.png" \
        %{buildroot}%{_datadir}/icons/hicolor/${SIZE}x${SIZE}/apps/
done

# ── Plymouth theme ────────────────────────────────────────────────────────────
install -d %{buildroot}%{_datadir}/plymouth/themes/capivaraos
install -m 0644 build/plymouth/logo.png \
    %{buildroot}%{_datadir}/plymouth/themes/capivaraos/logo.png

install -d %{buildroot}%{_datadir}/plymouth/themes/capivaraos/spinner
install -m 0644 build/plymouth/spinner/*.png \
    %{buildroot}%{_datadir}/plymouth/themes/capivaraos/spinner/
install -m 0644 build/plymouth/password_prompt.png \
    %{buildroot}%{_datadir}/plymouth/themes/capivaraos/password_prompt.png
install -m 0644 build/plymouth/password_field.png \
    %{buildroot}%{_datadir}/plymouth/themes/capivaraos/password_field.png
install -m 0644 build/plymouth/bullet.png \
    %{buildroot}%{_datadir}/plymouth/themes/capivaraos/bullet.png

cat > %{buildroot}%{_datadir}/plymouth/themes/capivaraos/capivaraos.plymouth << 'EOF'
[Plymouth Theme]
Name=CapivaraOS
Description=CapivaraOS boot splash
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/capivaraos
ScriptFile=/usr/share/plymouth/themes/capivaraos/capivaraos.script
EOF

cat > %{buildroot}%{_datadir}/plymouth/themes/capivaraos/capivaraos.script << 'EOF'
Window.SetBackgroundTopColor(0.07, 0.09, 0.13);
Window.SetBackgroundBottomColor(0.07, 0.09, 0.13);

# ── White logo (above the spinner) ────────────────────────────────────────────
logo.image = Image("logo.png");
logo.sprite = Sprite(logo.image);
logo.x = Window.GetWidth() / 2 - logo.image.GetWidth() / 2;
logo.y = Window.GetHeight() / 2 - logo.image.GetHeight() / 2 - 80;
logo.sprite.SetPosition(logo.x, logo.y, 1);

# ── Spinner (rotating white arc, just below the logo) ─────────────────────────
spinner_frame_count = 30;
for (i = 0; i < spinner_frame_count; i++)
    spinner_image[i] = Image("spinner/" + i + ".png");

spinner.sprite = Sprite();
spinner.cx = Window.GetWidth() / 2;
spinner.cy = logo.y + logo.image.GetHeight() + 50;
spinner.frame = 0;

# ── Message (below the spinner) ───────────────────────────────────────────────
is_updates = (Plymouth.GetMode() == "updates" || Plymouth.GetMode() == "system-upgrade");

if (Plymouth.GetMode() == "shutdown" || Plymouth.GetMode() == "reboot") {
    message_text = "Shutting down CapivaraOS";
} else if (is_updates) {
    message_text = "Installing updates";
} else {
    message_text = "Starting CapivaraOS";
}

message.image = Image.Text(message_text, 1, 1, 1, 1, "Sans 14");
message.sprite = Sprite(message.image);
message.sprite.SetPosition(Window.GetWidth() / 2 - message.image.GetWidth() / 2,
                            spinner.cy + 70, 1);

if (is_updates) {
    warning.image = Image.Text("Don't turn off your computer", 0.8, 0.8, 0.8, 1, "Sans 11");
    warning.sprite = Sprite(warning.image);
    warning.sprite.SetPosition(Window.GetWidth() / 2 - warning.image.GetWidth() / 2,
                                spinner.cy + 95, 1);

    fun system_update_callback(progress) {
        percent.image = Image.Text(Math.Int(progress) + "%", 1, 1, 1, 1, "Sans 11");
        if (percent.sprite)
            percent.sprite.SetImage(percent.image);
        else
            percent.sprite = Sprite(percent.image);
        percent.sprite.SetPosition(Window.GetWidth() / 2 - percent.image.GetWidth() / 2,
                                    spinner.cy + 118, 1);
    }
    Plymouth.SetSystemUpdateFunction(system_update_callback);
}

fun refresh_callback() {
    spinner.frame++;
    if (spinner.frame >= spinner_frame_count * 3)
        spinner.frame = 0;
    idx = Math.Int(spinner.frame / 3);
    img = spinner_image[idx];
    spinner.sprite.SetImage(img);
    spinner.sprite.SetX(spinner.cx - img.GetWidth() / 2);
    spinner.sprite.SetY(spinner.cy - img.GetHeight() / 2);
}
Plymouth.SetRefreshFunction(refresh_callback);

# ── Encrypted disk (LUKS) password field ──────────────────────────────────────
# Without SetDisplayPasswordFunction, Plymouth draws no field for LUKS and the
# boot looks frozen (the prompt only shows as text, through ESC).
# This callback runs in the initramfs, which has no libpango/libcairo, so
# Image.Text() renders nothing there. The prompt, field and bullets are PNGs
# pre-rendered at build time and drawn as images, like the logo and spinner.
# While the user types nothing is loading, so the spinner is hidden and a
# field is shown ("Type password to unlock disk" + one bullet per character).
# The spinner and the "Starting CapivaraOS" message come back once the
# password is accepted (display_normal).
pw_prompt.image = Image("password_prompt.png");
pw_field.image  = Image("password_field.png");
pw_bullet.image = Image("bullet.png");
pw_bullet_gap = 10;   # horizontal gap between bullets
pw_bullet_max = 64;   # maximum number of bullets drawn

fun display_password_callback(prompt_string, bullets) {
    # hide the normal state: the user is typing, nothing is loading
    message.sprite.SetOpacity(0);
    spinner.sprite.SetOpacity(0);

    # "Type password to unlock disk" text (above the field)
    if (!pw_prompt.sprite) pw_prompt.sprite = Sprite(pw_prompt.image);
    pw_prompt.sprite.SetPosition(Window.GetWidth() / 2 - pw_prompt.image.GetWidth() / 2,
                                 spinner.cy - 36, 10);
    pw_prompt.sprite.SetOpacity(1);

    # Field (rounded rectangle)
    if (!pw_field.sprite) pw_field.sprite = Sprite(pw_field.image);
    field_top = spinner.cy + 6;
    pw_field.sprite.SetPosition(Window.GetWidth() / 2 - pw_field.image.GetWidth() / 2,
                                field_top, 9);
    pw_field.sprite.SetOpacity(1);

    # One bullet per character, centred inside the field
    bw = pw_bullet.image.GetWidth();
    total = bullets * bw + (bullets - 1) * pw_bullet_gap;
    if (bullets < 1) total = 0;
    start_x = Window.GetWidth() / 2 - total / 2;
    by = field_top + (pw_field.image.GetHeight() - pw_bullet.image.GetHeight()) / 2;
    for (i = 0; i < bullets && i < pw_bullet_max; i++) {
        if (!pw_bullet[i].sprite) pw_bullet[i].sprite = Sprite(pw_bullet.image);
        pw_bullet[i].sprite.SetPosition(start_x + i * (bw + pw_bullet_gap), by, 11);
        pw_bullet[i].sprite.SetOpacity(1);
    }
    # hide leftover bullets (when the user deletes characters)
    for (i = bullets; i < pw_bullet_max; i++)
        if (pw_bullet[i].sprite) pw_bullet[i].sprite.SetOpacity(0);
}
Plymouth.SetDisplayPasswordFunction(display_password_callback);

fun display_normal_callback() {
    # password accepted: bring back the message and spinner (now loading)
    message.sprite.SetOpacity(1);
    spinner.sprite.SetOpacity(1);
    if (pw_prompt.sprite) pw_prompt.sprite.SetOpacity(0);
    if (pw_field.sprite) pw_field.sprite.SetOpacity(0);
    for (i = 0; i < pw_bullet_max; i++)
        if (pw_bullet[i].sprite) pw_bullet[i].sprite.SetOpacity(0);
}
Plymouth.SetDisplayNormalFunction(display_normal_callback);
EOF

# /etc/os-release, /etc/issue and /etc/issue.net are not created in the
# buildroot: fedora-release-common owns those paths, and listing them in the
# files section makes dnf report a file conflict during install. posttrans
# (below) writes them on the installed system after the whole transaction, so
# this content wins.

# ── /etc/skel: default Xfce wallpaper ─────────────────────────────────────────
# Only xfce4-desktop.xml goes into /etc/skel. The live-session hook in
# kickstart/capivaraos-post-branding.ks writes xfce4-screensaver.xml,
# xfce4-power-manager.xml and xfce4-session.xml for liveuser and skips any that
# already exists; shipping one of them here overrides the hook for that file.
install -d %{buildroot}%{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml
install -m 0644 skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml \
    %{buildroot}%{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml

# ── Default avatar (.face) for new users ──────────────────────────────────────
install -m 0644 build/pixmaps/capivaraos-face.png %{buildroot}%{_sysconfdir}/skel/.face
ln -sf .face %{buildroot}%{_sysconfdir}/skel/.face.icon

# ── Cockpit branding (Anaconda WebUI) ─────────────────────────────────────────
install -d %{buildroot}%{_datadir}/cockpit/branding/capivaraos
install -m 0644 build/cockpit/logo.png %{buildroot}%{_datadir}/cockpit/branding/capivaraos/logo.png
install -m 0644 build/cockpit/logo.png %{buildroot}%{_datadir}/cockpit/branding/capivaraos/apple-touch-icon.png
install -m 0644 build/cockpit/favicon.ico %{buildroot}%{_datadir}/cockpit/branding/capivaraos/favicon.ico
cat > %{buildroot}%{_datadir}/cockpit/branding/capivaraos/branding.css << 'EOF'
/* SPDX-License-Identifier: LGPL-2.1-or-later */
#badge {
    inline-size: 225px;
    block-size: 80px;
    background-image: url("logo.png");
    background-size: contain;
    background-repeat: no-repeat;
}

#brand::before {
    content: "${NAME} <b>${VARIANT}</b>";
}

.anaconda {
    /* CapivaraOS brand palette (green) */
    --brand-default-light: #66bb6a;
    --brand-default: #2e7d32;
    --brand-default-dark: #1b5e20;

    .logo {
        background-image: url("logo.png");
        /* Cockpit's default (index.css) is 2rem x 2rem; enlarged to match
           the size of the title text next to it. */
        width: 2.5rem;
        height: 2.5rem;
    }
}

:not(.pf-v6-theme-dark) .anaconda {
    --pf-t--global--color--brand--default: var(--brand-default);
    --pf-t--global--color--brand--hover: var(--brand-default-dark);
}

.pf-v6-theme-dark .anaconda {
    --pf-t--global--color--brand--default: var(--brand-default-light);
    --pf-t--global--color--brand--hover: var(--brand-default);
}

/* Hide the feedback/QR block on the installer's final screen. anaconda-webui
 * (src/components/installation/Feedback.jsx) renders a QR code and a fixed
 * link to https://discussion.fedoraproject.org/tag/anaconda, which is not the
 * place for this remix's users, and the URL cannot be changed without
 * patching the package. The component's container is .feedback-section. */
.feedback-section {
    display: none !important;
}
EOF

# ── First-login wallpaper script ──────────────────────────────────────────────
# xfdesktop creates "backdrop/screen0/monitor<REAL-NAME>/..." at run time, using
# the monitor name it detects through RandR, which is unknown at build time.
# The xfce4-desktop.xml in /etc/skel covers the common "monitor0" case; this
# script covers any other monitor name by overwriting every
# "image-path"/"last-image" property xfdesktop has already created.
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/capivaraos-set-wallpaper << EOF
#!/bin/bash
# Own log for debugging (visible even without a graphical-session journal).
LOG="\$HOME/.config/.capivaraos-wallpaper.log"
MARKER="\$HOME/.config/.capivaraos-wallpaper-applied"
mkdir -p "\$HOME/.config"
exec >>"\$LOG" 2>&1
echo "== \$(date) =="
[ -f "\$MARKER" ] && { echo "marcador já existe, saindo"; exit 0; }

WP="${DEFAULT_WP}"
STYLE=3
# Style 3 = Stretched: fills the screen without cropping (5, Zoomed, crops the
# image).

for i in \$(seq 1 40); do
    pgrep -x xfdesktop >/dev/null 2>&1 && break
    sleep 1
done
echo "xfdesktop pgrep: \$(pgrep -x xfdesktop || echo 'NAO ENCONTRADO')"
sleep 3

if ! command -v xfconf-query >/dev/null 2>&1; then
    echo "xfconf-query nao encontrado, abortando"
    exit 1
fi

# Without this property, xfdesktop runs its config "migration" on a profile's
# first start and overwrites last-image/image-path with Fedora's built-in
# default. /etc/skel already sets it; this is a second layer in case skel was
# not applied.
xfconf-query -c xfce4-desktop -p /last-settings-migration-version -n -t uint -s 1 2>>"\$LOG" || \\
xfconf-query -c xfce4-desktop -p /last-settings-migration-version -s 1 2>>"\$LOG"

# The monitor name xfdesktop renders with varies by environment: "0" on some,
# "Virtual-1" on GNOME Boxes/QXL, "eDP-1"/"HDMI-1" on real hardware.
# Connected monitors are read from /sys/class/drm (sysfs), which does not
# depend on xrandr: xrandr is not installed in the image and, even when it is,
# does not work early in the login. Handled: the monitors already in xfconf,
# those from sysfs, and "0" as a fallback ("0", not "monitor0": the
# "monitor" prefix is added below).
EXISTING_MONITORS="\$(xfconf-query -c xfce4-desktop -l 2>/dev/null | sed -n 's#^/backdrop/screen0/monitor\\([^/]*\\)/.*#\\1#p' | sort -u)"
DRM_MONITORS=""
for st in /sys/class/drm/*/status; do
    [ -f "\$st" ] || continue
    [ "\$(cat "\$st" 2>/dev/null)" = "connected" ] || continue
    # The directory basename is "cardN-<CONNECTOR>", e.g. card0-Virtual-1;
    # strip the "cardN-" prefix to get the connector name.
    conn="\$(basename "\$(dirname "\$st")")"
    DRM_MONITORS="\$DRM_MONITORS \${conn#*-}"
done
ALL_MONITORS="\$(printf '%s\\n%s\\n0\\n' "\$EXISTING_MONITORS" "\$DRM_MONITORS" | tr ' ' '\\n' | sort -u | grep -v '^\$')"
echo "monitores conhecidos (xfconf): \${EXISTING_MONITORS:-<nenhum>}"
echo "monitores sysfs (drm): \${DRM_MONITORS:-<nenhum>}"
echo "monitores a tratar: \${ALL_MONITORS:-<nenhum>}"

NEED_RESTART=0
for MON in \$ALL_MONITORS; do
    [ -z "\$MON" ] && continue

    # Fix any existing last-image/image-path (with or without "workspace0")
    # that is not ours.
    for SUFFIX in workspace0/last-image workspace0/image-path last-image image-path; do
        PROP="/backdrop/screen0/monitor\${MON}/\${SUFFIX}"
        CUR="\$(xfconf-query -c xfce4-desktop -p "\$PROP" 2>/dev/null)"
        if [ -n "\$CUR" ] && [ "\$CUR" != "\$WP" ]; then
            echo "corrigindo \$PROP (era: \$CUR)"
            xfconf-query -c xfce4-desktop -p "\$PROP" -s "\$WP" 2>>"\$LOG"
            NEED_RESTART=1
        fi
    done

    # Make sure workspace0/last-image and workspace0/image-path exist even if
    # xfdesktop has not created them for this monitor yet.
    for SUFFIX in workspace0/last-image workspace0/image-path; do
        PROP="/backdrop/screen0/monitor\${MON}/\${SUFFIX}"
        CUR="\$(xfconf-query -c xfce4-desktop -p "\$PROP" 2>/dev/null)"
        if [ -z "\$CUR" ]; then
            xfconf-query -c xfce4-desktop -p "\$PROP" -n -t string -s "\$WP" 2>>"\$LOG"
            NEED_RESTART=1
        fi
    done

    # Force the Stretched style on every monitor handled here.
    STYLE_PROP="/backdrop/screen0/monitor\${MON}/workspace0/image-style"
    CUR_STYLE="\$(xfconf-query -c xfce4-desktop -p "\$STYLE_PROP" 2>/dev/null)"
    if [ "\$CUR_STYLE" != "\$STYLE" ]; then
        echo "corrigindo estilo de \$STYLE_PROP (era: \${CUR_STYLE:-<nao definido>})"
        xfconf-query -c xfce4-desktop -p "\$STYLE_PROP" -n -t int -s "\$STYLE" 2>>"\$LOG" || \\
        xfconf-query -c xfce4-desktop -p "\$STYLE_PROP" -s "\$STYLE" 2>>"\$LOG"
        NEED_RESTART=1
    fi
done

if [ "\$NEED_RESTART" = "1" ]; then
    # "xfdesktop --reload" and SIGHUP do not always make xfdesktop redraw the
    # backdrop. Kill and restart it: it rereads the (now correct) xfconf values
    # on start. This only runs when something needed fixing, so the black
    # flash happens only on a real change.
    echo "reiniciando xfdesktop para aplicar o wallpaper"
    pkill -x xfdesktop >/dev/null 2>&1 || true
    for i in \$(seq 1 10); do
        pgrep -x xfdesktop >/dev/null 2>&1 || break
        sleep 0.5
    done
    setsid xfdesktop >/dev/null 2>&1 &
    disown
    sleep 1
    echo "xfdesktop pgrep pos-restart: \$(pgrep -x xfdesktop || echo 'NAO ENCONTRADO')"
else
    echo "já estava tudo correto, nada a fazer"
fi

echo "concluido"
touch "\$MARKER"
EOF
chmod 0755 %{buildroot}%{_bindir}/capivaraos-set-wallpaper

install -d %{buildroot}%{_sysconfdir}/xdg/autostart
cat > %{buildroot}%{_sysconfdir}/xdg/autostart/capivaraos-wallpaper.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=CapivaraOS Wallpaper
Exec=/usr/bin/capivaraos-set-wallpaper
NoDisplay=true
X-GNOME-Autostart-Phase=Applications
OnlyShowIn=XFCE;
EOF

# ── Wallpaper on the first frame, without a flash ─────────────────────────────
# The autostart above fixes the wallpaper after xfdesktop has drawn: while the
# real monitor's image-style is still "None", the first frame shows a plain
# background for ~3s until the script sets it and restarts xfdesktop.
# This hook runs at the start of the Xfce session, before xfce4-session
# launches xfdesktop (startxfce4 sources /etc/xdg/xfce4/xinitrc.d/* first). It
# writes the user's xfce4-desktop.xml with the real name of each monitor found
# through sysfs, already with image-style=3 (Stretched) and our last-image, so
# xfdesktop starts on the right background, with no flash or restart and no
# need for xfconfd or D-Bus (the file is written before xfconfd reads it).
install -d %{buildroot}%{_sysconfdir}/xdg/xfce4/xinitrc.d
cat > %{buildroot}%{_sysconfdir}/xdg/xfce4/xinitrc.d/50-capivaraos-wallpaper.sh << 'EOF'
#!/bin/sh
# Writes the xfdesktop backdrop for the connected monitors before xfdesktop
# starts, so the CapivaraOS wallpaper shows on the first frame. See
# capivaraos-branding.spec.
WP=/usr/share/backgrounds/capivaraos/capivaraos-wp-rio.png
CFG="$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
XML="$CFG/xfce4-desktop.xml"

# Leave it alone once the wallpaper has been applied (respects a later choice).
[ -f "$HOME/.config/.capivaraos-wallpaper-applied" ] && exit 0
[ -f "$WP" ] || exit 0

mkdir -p "$CFG"
{
  echo '<?xml version="1.0" encoding="UTF-8"?>'
  echo ''
  echo '<channel name="xfce4-desktop" version="1.0">'
  echo '  <property name="last-settings-migration-version" type="uint" value="1"/>'
  echo '  <property name="backdrop" type="empty">'
  echo '    <property name="screen0" type="empty">'
  _any=0
  for st in /sys/class/drm/*/status; do
    [ "$(cat "$st" 2>/dev/null)" = connected ] || continue
    conn=$(basename "$(dirname "$st")")
    mon=${conn#*-}
    _any=1
    echo "      <property name=\"monitor${mon}\" type=\"empty\">"
    echo '        <property name="workspace0" type="empty">'
    echo '          <property name="color-style" type="int" value="0"/>'
    echo '          <property name="image-style" type="int" value="3"/>'
    echo "          <property name=\"last-image\" type=\"string\" value=\"${WP}\"/>"
    echo "          <property name=\"image-path\" type=\"string\" value=\"${WP}\"/>"
    echo '        </property>'
    echo '      </property>'
  done
  # Fallback: if sysfs found nothing, cover at least "monitor0".
  if [ "$_any" = 0 ]; then
    echo '      <property name="monitor0" type="empty">'
    echo '        <property name="workspace0" type="empty">'
    echo '          <property name="color-style" type="int" value="0"/>'
    echo '          <property name="image-style" type="int" value="3"/>'
    echo "          <property name=\"last-image\" type=\"string\" value=\"${WP}\"/>"
    echo "          <property name=\"image-path\" type=\"string\" value=\"${WP}\"/>"
    echo '        </property>'
    echo '      </property>'
  fi
  echo '    </property>'
  echo '  </property>'
  echo '</channel>'
} > "$XML"
EOF
chmod 0755 %{buildroot}%{_sysconfdir}/xdg/xfce4/xinitrc.d/50-capivaraos-wallpaper.sh

# ── Anaconda profile: make the installer recognise CapivaraOS ─────────────────
# Anaconda matches the install profile on os_id from /etc/os-release. With ID
# "capivaraos" no profile matches, and the installer falls back to
# /etc/anaconda/anaconda.conf, which sets efi_dir=default. On UEFI,
# gen_grub_cfgstub then writes the stub to /boot/efi/EFI/default, which does
# not exist (shim/grub2-efi install to /EFI/fedora), and the install fails at
# the bootloader step with "gen_grub_cfgstub script failed". BIOS/legacy boots
# never take the EFI path. With base_profile=fedora, CapivaraOS reuses
# efi_dir=fedora, the BTRFS scheme and Fedora's other settings.
install -d %{buildroot}%{_sysconfdir}/anaconda/profile.d
cat > %{buildroot}%{_sysconfdir}/anaconda/profile.d/capivaraos.conf << 'EOF'
[Profile]
profile_id = capivaraos
base_profile = fedora

[Profile Detection]
os_id = capivaraos
EOF

# ── Pre-upgrade snapshots: snapper 'root' config created on first boot ────────
# capivaraos-upgrade only takes an automatic snapshot before an in-place
# upgrade if the root is btrfs and a snapper 'root' config exists. The snapper
# package (in the kickstart's package list) does not create that config, and
# the Xfce installer (Anaconda) does not set it up, so a first-boot oneshot
# creates it on the installed system (on the live system the root is not
# btrfs and the script exits without doing anything). ConditionPathExists=!...
# makes systemd skip it once the config exists.
install -d %{buildroot}%{_libexecdir}/capivaraos
cat > %{buildroot}%{_libexecdir}/capivaraos/snapper-firstboot << 'EOF'
#!/bin/bash
# Create the snapper 'root' config if the root is btrfs and it does not exist
# yet. Idempotent; meant to run once, on the installed system's first boot.
set -e
[ "$(findmnt -no FSTYPE /)" = btrfs ] || exit 0
command -v snapper >/dev/null 2>&1 || exit 0
snapper list-configs 2>/dev/null | grep -qw root && exit 0
snapper -c root create-config /
# Conservative limits: no automatic timeline (do not fill the disk); keep the
# numbered snapshots (pre/post transaction and capivaraos-upgrade's).
snapper -c root set-config TIMELINE_CREATE=no NUMBER_CLEANUP=yes NUMBER_LIMIT=10 NUMBER_LIMIT_IMPORTANT=10 || true
systemctl enable --now snapper-cleanup.timer >/dev/null 2>&1 || true
EOF
chmod 0755 %{buildroot}%{_libexecdir}/capivaraos/snapper-firstboot

install -d %{buildroot}%{_unitdir}
cat > %{buildroot}%{_unitdir}/capivaraos-snapper-setup.service << 'EOF'
[Unit]
Description=CapivaraOS: cria a configuracao snapper 'root' no 1o boot (btrfs)
Documentation=https://capivaraos.org
# Skipped once the config exists (no stamp file); btrfs root only.
ConditionPathExists=!/etc/snapper/configs/root
After=local-fs.target
Before=multi-user.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/libexec/capivaraos/snapper-firstboot

[Install]
WantedBy=multi-user.target
EOF

# ── Lightweight "new version" notice: script plus user timer and service ──────
# Xfce has no GNOME Software, so this is a lightweight notice of our own. It
# runs from a user timer (systemd --user), with no persistent daemon, and does
# nothing while capivaraos-upgrade is not installed.
install -Dm0755 update-notify/update-notify \
    %{buildroot}%{_libexecdir}/capivaraos/update-notify
install -Dm0644 update-notify/capivaraos-update-notify.service \
    %{buildroot}%{_userunitdir}/capivaraos-update-notify.service
install -Dm0644 update-notify/capivaraos-update-notify.timer \
    %{buildroot}%{_userunitdir}/capivaraos-update-notify.timer

# ── fastfetch logo ────────────────────────────────────────────────────────────
# fastfetch shows Fedora's ASCII logo (picked by ID_LIKE in os-release); this
# replaces it with the brand's capybara head and "CapivaraOS" in green. The art
# goes in /usr/share/capivaraos/fastfetch/, and config.jsonc (the logo plus the
# default module list, declared explicitly, or fastfetch 2.69 shows only the
# logo) goes in /etc/skel and /etc/xdg, the latter for the live session
# (fastfetch reads XDG_CONFIG_DIRS=/etc/xdg). There is no auto-run: the logo
# only shows when `fastfetch` is run.
install -d %{buildroot}%{_datadir}/capivaraos/fastfetch
install -m 0644 fastfetch/capivara.txt %{buildroot}%{_datadir}/capivaraos/fastfetch/capivara.txt
for FDIR in %{buildroot}%{_sysconfdir}/skel/.config %{buildroot}%{_sysconfdir}/xdg; do
    install -d "$FDIR/fastfetch"
    install -m 0644 fastfetch/config.jsonc "$FDIR/fastfetch/config.jsonc"
done

# ── Brand hostname: keep NetworkManager from overwriting it ───────────────────
# With hostname-mode=default, NetworkManager sets a transient hostname from the
# DHCP lease when the static /etc/hostname is empty, which leaves the installed
# system named "localhost-live". hostname-mode=none leaves the hostname alone,
# so capivaraos (DEFAULT_HOSTNAME in os-release) applies. The conf.d directory
# belongs to NetworkManager (always installed), so only the file is packaged,
# not the directory.
install -d %{buildroot}%{_sysconfdir}/NetworkManager/conf.d
cat > %{buildroot}%{_sysconfdir}/NetworkManager/conf.d/00-capivaraos-hostname.conf << 'EOF'
# CapivaraOS: keep NetworkManager from overwriting the brand hostname
# (capivaraos, from DEFAULT_HOSTNAME in os-release) with the DHCP lease name.
[main]
hostname-mode=none
EOF

%post
# Splash de boot CapivaraOS
plymouth-set-default-theme capivaraos >/dev/null 2>&1 || true

# ── Tela de login LightDM (lightdm-gtk-greeter) com wallpaper CapivaraOS ────
# user-background=false: sem isso, o greeter mostra o fundo de tela do
# ÚLTIMO usuário logado em vez do nosso, já que essa opção fica "true" por
# padrão no lightdm-gtk-greeter. lightdm-gtk-greeter não tem um mecanismo de
# "*.conf.d"/"theme.conf.user" como o SDDM da spin KDE — editamos direto o
# /etc/lightdm/lightdm-gtk-greeter.conf (arquivo %config do pacote
# lightdm-gtk; o dnf preserva edições locais em atualizações futuras do
# pacote, marcado noreplace).
install -d %{_sysconfdir}/lightdm
if [ -f %{_sysconfdir}/lightdm/lightdm-gtk-greeter.conf ]; then
    sed -i \
        -e '/^background=/d' \
        -e '/^user-background=/d' \
        -e '/^\[greeter\]/a background=%{_datadir}/backgrounds/capivaraos/capivaraos-wp-rio.png\nuser-background=false' \
        %{_sysconfdir}/lightdm/lightdm-gtk-greeter.conf
else
    cat > %{_sysconfdir}/lightdm/lightdm-gtk-greeter.conf << EOF
[greeter]
background=%{_datadir}/backgrounds/capivaraos/capivaraos-wp-rio.png
user-background=false
EOF
fi

# GRUB_DISTRIBUTOR -> "CapivaraOS"
if [ -f %{_sysconfdir}/default/grub ]; then
    if grep -q '^GRUB_DISTRIBUTOR=' %{_sysconfdir}/default/grub; then
        sed -i 's/^GRUB_DISTRIBUTOR=.*/GRUB_DISTRIBUTOR="CapivaraOS"/' %{_sysconfdir}/default/grub
    else
        echo 'GRUB_DISTRIBUTOR="CapivaraOS"' >> %{_sysconfdir}/default/grub
    fi
fi

gtk-update-icon-cache -f %{_datadir}/icons/hicolor >/dev/null 2>&1 || true

%postun
if [ "$1" -eq 0 ]; then
    gtk-update-icon-cache -f %{_datadir}/icons/hicolor >/dev/null 2>&1 || true
fi

%posttrans
# Tema padrao do Plymouth (boot/desligamento): escrito direto aqui (ver
# justificativa detalhada no spec da spin KDE, idêntica para esta spin).
install -d %{_sysconfdir}/plymouth
cat > %{_sysconfdir}/plymouth/plymouthd.conf << 'EOF'
[Daemon]
Theme=capivaraos
EOF
plymouth-set-default-theme capivaraos >/dev/null 2>&1 || true

# Habilita o oneshot que cria a config 'root' do snapper no 1o boot (PROD-121).
# %posttrans roda com systemd/snapper ja instalados; o enable offline apenas cria
# o symlink WantedBy — o servico so age no 1o boot do sistema instalado (btrfs).
systemctl enable capivaraos-snapper-setup.service >/dev/null 2>&1 || true

# Habilita, para todos os usuarios, o timer do aviso leve de nova versao
# (PROD-123). --global cria o symlink em /etc/systemd/user; o servico so age
# quando ha nova versao E o capivaraos-upgrade esta presente (no-op ate la).
systemctl --global enable capivaraos-update-notify.timer >/dev/null 2>&1 || true

# ── Wallpaper padrão do xfdesktop (BUG-35) ───────────────────────────────────
# ATÉ a série 1.x, gravávamos o nosso PNG por cima dos defaults do Xfce
# (/usr/share/backgrounds/xfce/xfce-verticals|stripes|teal.png) como rede de
# segurança contra o fallback do xfdesktop no 1º login. Na série 2.x isso foi
# REMOVIDO: a comunidade quer os wallpapers padrão do Xfce disponíveis no seletor
# (pacote f45-backgrounds-xfce entra no %packages), então NÃO os sobrescrevemos. O
# padrão "Luar" continua garantido pela config de backdrop — /etc/skel
# (xfce4-desktop.xml, monitor0) + o xinitrc.d 50-capivaraos-wallpaper.sh, que
# grava o backdrop do(s) monitor(es) REAIS (via sysfs) ANTES do xfdesktop subir
# — que é a correção definitiva do BUG-35 (o clobber era só um extra).

# /etc/os-release, /etc/issue, /etc/issue.net (fedora-release-common):
# escritos aqui (em vez de %files) para evitar conflito de arquivo no dnf.
cat > %{_sysconfdir}/os-release << 'EOF'
NAME="CapivaraOS"
VERSION="Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}"
RELEASE_TYPE=stable
ID=capivaraos
ID_LIKE=fedora
VERSION_ID=45
VERSION_CODENAME=pup
PLATFORM_ID="platform:f45"
PRETTY_NAME="CapivaraOS Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}"
ANSI_COLOR="0;32"
LOGO=capivaraos-full-logo
CPE_NAME="cpe:/o:capivaraos:capivaraos:45"
DEFAULT_HOSTNAME=capivaraos
HOME_URL="https://capivaraos.org"
DOCUMENTATION_URL="https://capivaraos.org"
SUPPORT_URL="https://capivaraos.org"
BUG_REPORT_URL="https://capivaraos.org"
REDHAT_BUGZILLA_PRODUCT="Fedora"
REDHAT_BUGZILLA_PRODUCT_VERSION=45
REDHAT_SUPPORT_PRODUCT="Fedora"
REDHAT_SUPPORT_PRODUCT_VERSION=45
VARIANT="Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}"
VARIANT_ID=pup
EOF

cat > %{_sysconfdir}/issue << 'EOF'
CapivaraOS Pup 2.0.1%{?cos_label: (%{cos_label}, preview)} \n \l

EOF

cat > %{_sysconfdir}/issue.net << 'EOF'
CapivaraOS Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}
EOF

# Put the new version in the boot menu titles. kernel-install takes each
# entry's title from os-release when that kernel is installed, so a kernel
# installed earlier in the same update keeps the previous version. Only the
# text after "(<kernel>) " in our own titles changes: the options line, the
# default entry and the initramfs files are left as they are.
(
    . %{_sysconfdir}/os-release || exit 0
    v=${VERSION//\\/\\\\}; v=${v//&/\\&}; v=${v//|/\\|}
    for f in /boot/loader/entries/*.conf; do
        [ -f "$f" ] || continue
        sed -i "s|^\\(title CapivaraOS ([^)]*)\\) .*|\\1 ${v}|" "$f"
    done
) || true

# ── Reaplica os-release apos qualquer atualizacao futura do sistema ────────
# Ver justificativa detalhada no spec da spin KDE (mesmo mecanismo: garante
# que o titulo GRUB/BLS de kernels novos nao volte a "Fedora Linux").
#
# ATENCAO -- NAO troque o prefixo abaixo por um caminho de arquivo exato
# (ex.: /etc/os-release). Verificado empiricamente em container fedora:44
# (2026-07-17, spin Marsh): o %transfiletriggerin casa APENAS com prefixos de
# DIRETORIO e NUNCA com caminhos de arquivo exatos. Ate a 1.0.0 este gatilho
# era "-- %{_sysconfdir}/os-release" -- codigo morto: nunca disparou uma
# unica vez, e o bug que ele deveria corrigir seguia acontecendo em silencio.
#
# Por isso vigiamos o diretorio /usr/lib (dirname do arquivo que importa:
# /usr/lib/os-release, que pertence ao fedora-release-identity-basic; o
# /etc/os-release e apenas um symlink para ele). Esse prefixo dispara em
# quase toda transacao, entao a guarda logo abaixo faz o caso comum sair de
# imediato; so pagamos o kernel-install quando o os-release foi revertido.
%transfiletriggerin -- %{_prefix}/lib
# Caso comum: nosso os-release intacto, nada a fazer.
grep -q '^NAME="CapivaraOS"' %{_prefix}/lib/os-release 2>/dev/null && exit 0
cat > %{_sysconfdir}/os-release << 'EOF'
NAME="CapivaraOS"
VERSION="Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}"
RELEASE_TYPE=stable
ID=capivaraos
ID_LIKE=fedora
VERSION_ID=45
VERSION_CODENAME=pup
PLATFORM_ID="platform:f45"
PRETTY_NAME="CapivaraOS Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}"
ANSI_COLOR="0;32"
LOGO=capivaraos-full-logo
CPE_NAME="cpe:/o:capivaraos:capivaraos:45"
DEFAULT_HOSTNAME=capivaraos
HOME_URL="https://capivaraos.org"
DOCUMENTATION_URL="https://capivaraos.org"
SUPPORT_URL="https://capivaraos.org"
BUG_REPORT_URL="https://capivaraos.org"
REDHAT_BUGZILLA_PRODUCT="Fedora"
REDHAT_BUGZILLA_PRODUCT_VERSION=45
REDHAT_SUPPORT_PRODUCT="Fedora"
REDHAT_SUPPORT_PRODUCT_VERSION=45
VARIANT="Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}"
VARIANT_ID=pup
EOF

cat > %{_sysconfdir}/issue << 'EOF'
CapivaraOS Pup 2.0.1%{?cos_label: (%{cos_label}, preview)} \n \l

EOF

cat > %{_sysconfdir}/issue.net << 'EOF'
CapivaraOS Pup 2.0.1%{?cos_label: (%{cos_label}, preview)}
EOF

for kver in $(ls /lib/modules 2>/dev/null); do
    [ -f "/lib/modules/${kver}/vmlinuz" ] && \
        kernel-install add "${kver}" "/lib/modules/${kver}/vmlinuz" >/dev/null 2>&1 || true
done

%files
%{_datadir}/pixmaps/capivaraos.png
%{_datadir}/pixmaps/capivaraos-logo.png
%{_datadir}/pixmaps/capivaraos-white.png
%{_datadir}/icons/hicolor/*/apps/capivaraos-logo.png
%{_datadir}/icons/hicolor/*/apps/capivaraos-full-logo.png
%{_datadir}/plymouth/themes/capivaraos/
%{_bindir}/capivaraos-set-wallpaper
%{_sysconfdir}/xdg/autostart/capivaraos-wallpaper.desktop
%{_sysconfdir}/xdg/xfce4/xinitrc.d/50-capivaraos-wallpaper.sh
%{_sysconfdir}/anaconda/profile.d/capivaraos.conf
%{_sysconfdir}/NetworkManager/conf.d/00-capivaraos-hostname.conf
%dir %{_datadir}/capivaraos
%{_datadir}/capivaraos/fastfetch/
%{_sysconfdir}/skel/.config/fastfetch/
%{_sysconfdir}/xdg/fastfetch/
%{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
%{_sysconfdir}/skel/.face
%{_sysconfdir}/skel/.face.icon
%{_datadir}/cockpit/branding/capivaraos/
%{_libexecdir}/capivaraos/snapper-firstboot
%{_unitdir}/capivaraos-snapper-setup.service
%{_libexecdir}/capivaraos/update-notify
%{_userunitdir}/capivaraos-update-notify.service
%{_userunitdir}/capivaraos-update-notify.timer

%changelog
* Sat Dec 05 2026 CapivaraOS <contato@capivaraos.org> - 2.0.1-3.pup
- Put the new version in the boot menu titles at the end of an update.
  Before, they kept the previous version until the next kernel update.

* Thu Dec 03 2026 CapivaraOS <contato@capivaraos.org> - 2.0.1-2.pup
- Set the system version to 2.0.1 in os-release and issue.

* Mon Nov 09 2026 CapivaraOS <contato@capivaraos.org> - 2.0.1-1.pup
- Move the wallpapers to the capivaraos-wallpapers package.
- Nothing changes on the desktop: same wallpapers, same paths, unchanged
  images. dnf installs both packages in the same transaction.

* Tue Nov 04 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-1
- Corte de RELEASE ESTAVEL do 2.0 (PROD-182): os-release/issue/issue.net/VARIANT
  e Summary/description agora "CapivaraOS Pup 2.0.0" limpo -- o rotulo de
  preview virou condicional %%{?cos_label} e o macro cos_label foi desativado
  (sem alphaN). Release 0.14.alpha14 -> 1. (reference osrelease_alpha_label.)
- Hostname da marca: drop-in /etc/NetworkManager/conf.d/00-capivaraos-hostname.conf
  com hostname-mode=none. O sistema instalado nascia "localhost-live" porque o
  NetworkManager sobrescrevia o DEFAULT_HOSTNAME=capivaraos com o reverse-DNS do
  lease DHCP; com hostname-mode=none o NM nao mexe no hostname. E bug do NM, nao
  do desktop -- mesmo fix do Marsh/Snout, vale igual no Xfce.
- capivaraos-repos + capivaraos-upgrade embarcados na ISO (kickstart + build),
  habilitando o update in-place assinado e o upgrade de versao sem reformatar.

* Sun Oct 25 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.14.alpha14
- Boot com disco CRIPTOGRAFADO (LUKS): o tema Plymouth da capivara nao desenhava
  o pedido de senha -- com disco cifrado o boot mostrava so o splash e NENHUM
  campo de senha -> parecia travado (o prompt "Please enter passphrase" so saia
  em modo texto, via ESC). Adicionado o SetDisplayPasswordFunction, mas com os
  textos PRE-RENDERIZADOS em PNG (prompt + campo + bolinha): o pedido de senha
  roda no INITRAMFS, que nao tem libpango/libcairo, entao Image.Text() nao
  renderiza texto ali -- so imagens aparecem. Enquanto digita, o spinner e a
  mensagem somem e aparece o campo "Type password to unlock disk" + 1 bolinha por
  caractere; ao aceitar a senha, o spinner e a mensagem voltam. Splash passou a
  INGLES (globalizacao da serie 2.x): "Starting/Shutting down CapivaraOS",
  "Installing updates", "Don't turn off your computer". Paridade com Snout (BUG-45);
  no Pup e o BUG-46 (o fix anterior com Image.Text nunca chegou a entrar na ISO).
  Este bump marca o rotulo preview (alpha13 -> alpha14) porque a ISO mudou.

* Sat Oct 24 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.13.alpha13
- Instalador (Anaconda WebUI): esconde o bloco "Send us feedback" com QR + link
  FIXO para o Ask Fedora que aparece na tela final. A URL e hardcoded no pacote
  anaconda-webui (Feedback.jsx), sem config p/ trocar -- escondemos via CSS do
  branding do Cockpit (`.feedback-section { display: none !important; }`), no
  mesmo branding.css onde ja estilizamos `.anaconda`. Nao repontamos o link (isso
  exigiria patchar o pacote); a nossa pesquisa fica numa superficie propria
  (boas-vindas / COS Dev Center). Somos remix e o anaconda-webui e GPL. (FEAT-145)
  Este bump marca o rotulo preview (alpha12 -> alpha13) porque a ISO mudou.

* Wed Oct 14 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.12.alpha12
- fastfetch: o config.jsonc do Pup estava SO com "logo" (sem a lista de modulos),
  entao o `fastfetch` imprimia so a capivara, sem as infos do sistema (OS/host/
  kernel/...). Declarada a lista de modulos padrao explicitamente -- igual Marsh/
  Snout (os 3 desktops ficam com o mesmo config). Cor da marca mantida (verde
  #15B22C). Provado no fastfetch 2.69: "logo" sozinho = so o logo. (FEAT-137)
  Este bump marca o rotulo preview (alpha11 -> alpha12) porque a ISO mudou.

* Mon Oct 12 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.11.alpha11
- Correcao de posicionamento do wallpaper "rio": a logo branca do CapivaraOS
  foi para o canto inferior DIREITO (no alpha10 saiu a esquerda), na mesma
  altura (180) e margens (direita 210 / inferior 280) dos demais wallpapers, e
  ganhou uma sombra leve ao redor para nao sumir sobre areas claras (agua).
- Menu de boot da ISO passa a carregar a versao do CapivaraOS: build-all.sh usa
  --project="CapivaraOS Pup 2" -> "Start CapivaraOS Pup 2 45" (2 = geracao
  CapivaraOS, 45 = Fedora, fixo pelo template @PRODUCT@ @VERSION@ do lorax).
  Este bump marca o rotulo preview (alpha10 -> alpha11) porque a ISO mudou.

* Fri Oct 09 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.10.alpha10
- Novo wallpaper "rio" (capivaras no rio) passa a ser o papel de parede PADRAO
  do Pup (capivaraos-wp-rio.png), com a logo branca do CapivaraOS. Os wallpapers
  antigos (moonlight, sunset etc.) continuam disponiveis como opcao no seletor.
  Decisao da comunidade: este wallpaper e exclusivo do Pup. Os PNGs de wallpaper
  tiveram a metainformacao removida (mogrify -strip) por higiene -- auditoria
  confirmou que nao havia vazamento (sem GPS/autor/conta/host).
  Este bump marca o rotulo preview (alpha9 -> alpha10) porque a ISO mudou.

* Fri Oct 09 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.9.alpha9
- A ISO passa a incluir o COS Config Center (pacote cos-config 0.11.1, central
  de configuracao do CapivaraOS; PROD-141/PROD-5). O pacote vem do canal testing
  assinado do repo da spin, baixado e conferido (gpgcheck) no passo 3 do
  build-all.sh; entra pelo %packages do kickstart (PR #2 ja mesclado). Este bump
  so marca o rotulo preview (alpha8 -> alpha9) porque o conteudo da ISO mudou.
  PACKAGES.md: secao de apps proprios (cos-config + capivara-central).

* Wed Sep 30 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.8.alpha8
- Avatar padrao (.face) do usuario/greeter LightDM: troca a capivara MARROM sobre
  branco pela capivara BRANCA sobre navy #1E2F4E (igual Marsh/Snout, decisao
  "de-green" 2026-09-23). Colorize branco preservando o alfa do icone quadrado
  versionado (capivaraos-logo.png) sobre quadrado navy -- sem -crop de coordenada
  fixa. Demais logos (plymouth branca, icones de app, cockpit) inalteradas. NAO
  toca em nada de update in-place.

* Tue Sep 29 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.7.alpha7
- PROD-133 (BLOCKER de boot) espelhado do Marsh: o %post do post-branding remove
  o /etc/kernel/cmdline "fantasma" (e /usr/lib/kernel/cmdline) que nasce no build
  da live e era arrastado pro alvo pelo liveimg (UUID de raiz do build + sem
  rootflags=subvol=root) -> o 1o update de kernel gerava BLS quebrada -> dracut
  emergency mode. Sem o arquivo, o kernel-install deriva a cmdline do /proc/cmdline
  REAL do sistema instalado. Ver PROD-133. FALTA validar
  num install limpo em VM (instalar -> 1 update de kernel -> conferir boot).

* Thu Sep 24 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.6.alpha6
- Logo próprio do CapivaraOS no fastfetch (FEAT-137/FEAT-50): substitui o logo ASCII
  do Fedora pela capivara + "CapivaraOS" (verde #15B22C). Arte em
  /usr/share/capivaraos/fastfetch/capivara.txt + config.jsonc (só o logo) em
  /etc/skel/.config/fastfetch e /etc/xdg/fastfetch. Portado do Marsh (FEAT-136); sem
  auto-run (terminal limpo) — aparece ao rodar `fastfetch`.

* Sun Sep 20 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.5.alpha5
- Novo wallpaper da marca "serie2" (capivaraos-wp-serie2.png, 3840x2160, 8-bit)
  somado ao conjunto — o hero verde da Série 2. Também vai p/ Marsh/Snout 2.x.
- Wallpapers PADRÃO do Xfce agora disponíveis no seletor: pacote f45-backgrounds-xfce
  no %packages do kickstart e REMOVIDO o clobber do %posttrans que sobrescrevia os
  3 defaults do Xfce (xfce-verticals/stripes/teal) com o nosso PNG. O padrão
  "Luar" segue garantido por /etc/skel + o xinitrc.d 50-capivaraos-wallpaper.sh
  (correção definitiva do BUG-35; o clobber era só rede de segurança extra).

* Sat Sep 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.4.alpha4
- Notificador de atualizacao leve no Xfce (PROD-123): como o Xfce nao tem GNOME
  Software, este e o aviso proprio de "nova versao". Sem daemon: um timer de
  USUARIO (systemd --user, ~3min apos login + 1x/dia) roda
  /usr/libexec/capivaraos/update-notify, que faz `capivaraos-upgrade check`
  (read-only) e, havendo nova versao, mostra UMA notificacao (notify-send) com o
  botao "Atualizar agora" -> abre `sudo capivaraos-upgrade run` num xfce4-terminal.
  No-op silencioso enquanto o capivaraos-upgrade/repo assinado nao estiverem
  presentes (guardrail FEAT-111 intacto). Timer habilitado p/ todos por
  `systemctl --global enable`. Requires: libnotify.

* Sat Sep 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.3.alpha3
- COS Dev Center MÍNIMO no Pup (PROD-122): a ISO passa a incluir o app
  capivara-central (pacote próprio, versão enxuta — 3 cards: IA local, dev, gh).
  Entra pelo %packages do kickstart e pelo repo local do build-all (2 RPMs).
  Esta build de branding só bumpa o rótulo preview (alpha2 -> alpha3) p/ marcar a
  ISO "tudo junto" (rebase + wallpapers + in-place/snapper + COS Dev). O botão de
  "nova versão" no Xfce fica com o notificador próprio leve (PROD-123).

* Sat Sep 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.2.alpha2
- Atualizacao in-place (FEAT-111 / PROD-121): porta o motor do repo assinado +
  dnf5 system-upgrade (capivaraos-upgrade, capivaraos-repos, build/publish/tests,
  chave GPG publica, docs) do capivaraos-snout-next/marsh-next, adaptado ao Pup
  (baseurl pup/, Release .pup, publish-repo SPIN=pup). O botao "nova versao" no
  Xfce fica com um notificador proprio leve (PROD-123).
- Snapshots "atualize sem medo" (PROD-121): o Pup 2.x cria a config 'root' do
  snapper no 1o boot (oneshot capivaraos-snapper-setup.service +
  /usr/libexec/capivaraos/snapper-firstboot), em raiz btrfs. Sem isso o
  capivaraos-upgrade nao tira snapshot automatico antes do upgrade in-place.
  Na sessao live e no-op. Pacotes snapper + btrfs-assistant entram pelo
  %packages do kickstart. Falta validar em VM instalada.

* Sat Sep 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 2.0.0-0.1.alpha1
- Primeira build da serie 2.x do Pup: rebase para Fedora 45 (base do 2.0) — PROD-119.
  O F45 Beta saiu (2026-09-18). Repo novo capivaraos-pup-next (clonado do
  capivaraos-pup-fedora p/ preservar a base Xfce), branch rebase-f45. Repoint do
  compose: build-all.sh --releasever=45, base do kickstart f44 -> f45
  (fedora-45/updates-released-f45), trava de updates em 45. os-release/issue ->
  Fedora 45 + "Pup 2.0.0 (alpha1, preview)". Pup CONTINUA Xfce (leve).
  Versionamento pre-release "0.N.alphaN.pup"; "2.0.0-1.pup" reservado p/ o
  lancamento publico conjunto das 3 spins (PROD-61). SMOKE BUILD p/ levantar
  quebras (Xfce/LightDM no F45, Anaconda 45) — NAO cortar ISO publica do F45 antes do GA.
- Wallpapers da marca 2.x (PROD-120): adota o conjunto da marca compartilhado
  com Marsh/Snout (moonlight/sunset/dev/comics/abstract-1..4), padrao "Luar"
  (moonlight) no desktop e no LightDM. REMOVE o conjunto proprio do 1.x (fotos
  de capivaras CC BY-SA do Wikimedia + variantes de cor solida + CREDITOS.txt +
  os scripts regen-*-wallpapers.sh); tags CC-BY-SA saem da License. Os
  wallpapers padrao extras seguem vindo do f45-backgrounds-xfce da base.

* Mon Aug 17 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.8-1
- Corrige a FALHA de instalacao em UEFI no passo do bootloader (BUG-38):
  "org.fedoraproject.Anaconda.BootloaderInstallationError: gen_grub_cfgstub
  script failed". Causa raiz: o Anaconda casa o perfil pelo os_id do os-release;
  com ID=capivaraos nenhum perfil casava e ele caia no default (efi_dir=default),
  entao o gen_grub_cfgstub tentava gravar em /boot/efi/EFI/default (inexistente:
  shim/grub2-efi vivem em /EFI/fedora). So afetava UEFI real (VMs em BIOS/legacy
  passavam). Fix: empacota /etc/anaconda/profile.d/capivaraos.conf herdando
  base_profile=fedora (reusa efi_dir=fedora, esquema BTRFS etc.).
* Sat Aug 15 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.7-1
- Release publica 1.1.7 (numero unico entre as spins: 1.1.3 e do Marsh,
  1.1.4-1.1.6 do Snout; 1.1.2 -> 1.1.7).
- Wallpaper CapivaraOS agora aplica AUTOMATICAMENTE no 1o login (live e
  instalado), sem precisar trocar na mao (BUG-35). O capivaraos-set-wallpaper
  passa a detectar o monitor via /sys/class/drm (o xrandr nao esta na imagem,
  causa raiz do bug) e corrige o no lixo "monitormonitor0"; o %posttrans grava
  o nosso PNG sobre os defaults do xfdesktop; um hook em xinitrc.d pre-configura
  o backdrop no inicio da sessao.
- CONHECIDO (deferido): no 1o boot ainda ha ~3s com o fundo antigo antes de
  virar o nosso (flash cosmetico). O wallpaper aplica de forma confiavel; falta
  so eliminar essa janela inicial -- rastreado para correcao definitiva futura.
- Consolida tambem a reconciliacao de licenca/marca (LEG-4) e ajustes
  acumulados desde a 1.1.2 (ver entradas abaixo).
* Sat Aug 15 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.2-4
- Wallpaper CapivaraOS agora aparece ja no PRIMEIRO frame, sem o flash de ~3s
  de fundo liso (BUG-35). O -3 fazia o wallpaper aplicar, mas so depois do
  script rodar (o image-style do monitor real nascia "Nenhuma", entao o
  xfdesktop nao desenhava imagem ate o script setar e reiniciar). Novo hook
  /etc/xdg/xfce4/xinitrc.d/50-capivaraos-wallpaper.sh gera o xfce4-desktop.xml
  do usuario com o nome real do(s) monitor(es) (via sysfs) ANTES do xfdesktop
  subir -> primeiro frame ja nasce com image-style=3 e o nosso last-image, sem
  flash nem restart, sem depender de xrandr/xfconfd em runtime.
* Sat Aug 15 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.2-3
- Wallpaper do CapivaraOS agora aparece ja no PRIMEIRO login (live e instalado)
  -- BUG-35. Causa raiz: sem config de backdrop para o nome real do monitor, o
  xfdesktop caia no arquivo default compilado (xfce-verticals/stripes/teal.png),
  que nem existiam como .png -> aparecia o fundo do Fedora ate o usuario trocar
  na mao uma vez. Correcoes:
  . %posttrans grava o nosso PNG por cima desses tres arquivos default do
    xfdesktop (nao existem/nao sao de nenhum pacote -> sem conflito de dnf).
    Assim o 1o boot ja nasce com o fundo certo, sem depender de runtime.
  . capivaraos-set-wallpaper: detecta monitores via /sys/class/drm (sysfs) em
    vez de xrandr, que NAO esta instalado na imagem -- por isso o script nunca
    descobria o monitor ativo. Corrige tambem o no lixo "monitormonitor0"
    (fallback era "monitor0", concatenado depois de "monitor"; agora e "0").
* Fri Aug 14 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.2-2
- Reconciliacao de licenca/marca (LEG-4): corrige o metadado License: do RPM.
  Antes "CC-BY-SA-4.0 AND MIT" -- (a) marcava MIT sem nada MIT no pacote (codigo
  e config do projeto sao GPLv3, como o LICENSE de topo), (b) varria a identidade
  visual sob CC-BY-SA (contradiz a marca) e (c) omitia CC-BY-SA-3.0 de uma das
  fotos embarcadas. Agora: GPL-3.0-or-later AND LicenseRef-CapivaraOS-Trademark
  AND CC-BY-SA-3.0 AND CC-BY-SA-4.0. Correcao de metadado apenas; a atribuicao
  exigida (CREDITOS.txt + creditos gravados nas imagens) ja estava correta (LEG-3).
- Adiciona TRADEMARK.md: nome/logo CapivaraOS sao marca do projeto (direitos
  reservados); codigo GPLv3; wallpapers fotograficos de terceiros CC BY-SA
  creditados em backgrounds/CREDITOS.txt.

* Tue Jul 21 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.2-1
- A arte-mestre backgrounds/CapivaraOS_Logo.png deixa de ser instalada como
  papel de parede. Ela mora na pasta backgrounds/ apenas por ser a FONTE da
  qual os wallpapers sao derivados, mas o %install usava um glob "*.png" e a
  levava junto -- ela aparecia no seletor do xfdesktop como uma opcao
  escolhivel e, aplicada, saia com a logo gigante e cortada pelo painel
  (visto em captura da 1.1.1). Agora o loop de instalacao a pula.

* Tue Jul 21 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.1-1
- Zona segura nos wallpapers de foto: a logo e o credito de autoria sairam de
  40px/24px das laterais para 250px. Numa tela 4:3 exibindo um wallpaper 16:9
  em "Ampliado"/zoom, o corte e de 240px de CADA lado -- logo e credito caiam
  inteiros na faixa cortada. Confirmado em VM 4:3, onde o credito aparecia
  truncado como "...ann - CC BY-SA 4.0". As fotos sao CC BY-SA e a licenca
  EXIGE atribuicao, entao um credito cortado e um problema de licenciamento,
  nao so de layout. O estilo padrao da spin continua "Esticado" (que nao
  corta); a zona segura protege tambem quem trocar o estilo pelo seletor.
- Sufixo ".pup" no Release: as tres spins constroem um pacote com o mesmo Name
  e compartilham ~/rpmbuild, entao versoes iguais entre spins geravam nomes de
  arquivo identicos. Com o sufixo a colisao e impossivel por construcao, em
  vez de depender de escolher versoes livres na mao.
- Versao 1.1.0 -> 1.1.1 tambem resolve a duplicata com a Marsh 1.1.0.

* Tue Jul 21 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.1.0-1
- Rebrand: nova logo do CapivaraOS (capivara andando) em todo o branding.
  A logo anterior (capivara sentada) era derivada de um desenho de banco de
  imagens e apresentava risco de similaridade substancial; a nova arte e
  original. Ver DOC-6.
  . backgrounds/CapivaraOS_Logo.png trocada pela arte nova (mesmo canvas
    1536x1024), e icons/capivaraos-logo.png pela capivara sem texto.
  . 7 wallpapers de cor solida e o icone quadrado icons/capivaraos.png
    regerados por branding/regen-solid-wallpapers.sh (script novo aqui,
    trazido da spin Marsh -- offline, nao precisa de rede).
  . 6 wallpapers fotograficos regerados por regen-photo-wallpapers.sh, para
    que a marca d'agua e os creditos saiam com a logo nova.
- Assets derivados deixam de sair de -crop com coordenadas fixas sobre a
  logo-mestre e passam a vir de arquivos versionados:
  . logo do Cockpit/Anaconda WebUI: agora icons/capivaraos-head.png (asset
    novo). O recorte antigo, "-crop 360x300+480+90", fora calibrado para a
    capivara sentada; com a logo nova ele recortava o LOMBO do animal, sem
    falhar o build -- o instalador sairia com uma mancha marrom no lugar da
    logo.
  . avatar padrao (.face): agora icons/capivaraos-logo.png achatada sobre
    branco, no lugar de "-crop 1536x600+0+0".
- Corrige o file trigger de os-release, que era codigo morto: o gatilho era
  "%transfiletriggerin -- /etc/os-release", um caminho de ARQUIVO exato, e o
  %transfiletriggerin casa apenas com prefixos de DIRETORIO. Ele nunca
  disparou uma unica vez desde a 1.0.0. Agora vigia /usr/lib (com guarda de
  saida rapida), como na spin Marsh. Sem isso, uma atualizacao futura do
  fedora-release reverteria o os-release e o titulo GRUB/BLS de kernels
  novos voltaria a "Fedora Linux".

* Fri Jun 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.0.0-6
- Corrige causa raiz REAL do wallpaper Xfce nao aplicar por padrao: o nome
  do "monitor" usado pelo xfdesktop pra renderizar varia por ambiente
  ("monitor0" em alguns, "monitorVirtual-1" em GNOME Boxes/QXL, confirmado
  em teste real). O script anterior so verificava/corrigia "monitor0" e,
  como esse (nao usado para renderizacao) ja estava certo, pulava a
  correcao do monitor de fato ativo. Agora trata TODOS os monitores
  conhecidos (existentes no xfconf + detectados via xrandr + monitor0
  como fallback).
- Estilo padrao do wallpaper trocado de "Ampliado"/Zoomed (5, cortava a
  imagem) para "Esticado"/Stretched (3), a pedido.

* Fri Jun 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.0.0-5
- Corrige causa raiz do wallpaper Xfce: adiciona
  last-settings-migration-version=1 ao /etc/skel/.config/xfce4/.../
  xfce4-desktop.xml. Sem essa propriedade, o xfdesktop roda uma rotina de
  "migracao" no primeiro start de cada novo perfil (live ISO a cada boot,
  E o primeiro login real apos instalar) que sobrescreve last-image/
  image-path com o padrao compilado do Fedora -- confirmado via pesquisa
  (forums.xfce.org) e por teste real (o roxo aparecia certo no LightDM,
  mas era resetado assim que o xfdesktop subia pela primeira vez para o
  usuario). Script de runtime agora so reinicia o xfdesktop (causando o
  "flash" preto reportado) quando o valor atual realmente esta errado.
- Logo do Cockpit/Anaconda WebUI: troca o recorte do corpo inteiro da
  capivara (silhueta larga ~2.5:1, que "achatava" dentro da caixa quadrada
  pequena do CSS) por um recorte da cabeça (proporcao ~quadrada, preenche
  a caixa corretamente) e aumenta a caixa de 2rem para 2.5rem via
  branding.css (pedido: logo do mesmo tamanho do texto do titulo ao lado).

* Fri Jun 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.0.0-4
- Adiciona branding do Cockpit/Anaconda WebUI
  (/usr/share/cockpit/branding/capivaraos/): o instalador grafico da ISO
  live (tela "Instalacao CapivaraOS") roda sobre Cockpit, que escolhe a
  pasta de branding pelo ID= do os-release, caindo para ID_LIKE=fedora
  (logo do Fedora) quando nao existe uma pasta com o ID da propria
  distro. Confirmado via strings do binario cockpit-ws
  ("/usr/share/cockpit/branding/%s" + leitura de ID_LIKE do os-release).

* Fri Jun 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.0.0-3
- Converte os 7 wallpapers de cor solida (reaproveitados da Marsh) de
  PNG 16-bit/canal para 8-bit/canal. Causa raiz real do wallpaper nao
  aparecer: confirmado em teste real (GNOME Boxes) que o xfdesktop
  carrega normalmente PNGs 8-bit (os fotograficos funcionavam) mas falha
  silenciosamente com PNG 16-bit (mantem a ultima imagem valida na tela,
  sem erro visivel) -- os 16-bit nunca tinham sido testados no Xfce, só
  no Plasma da spin Marsh, que tolera o formato.

* Fri Jun 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.0.0-2
- Wallpaper padrao trocado para o roxo com logo branca
  (capivaraos-desktop-roxo-branco.png), conforme pedido
- Corrige aplicacao do wallpaper: "xfdesktop --reload"/SIGHUP nao forcavam
  releitura visual do backdrop em teste real (GNOME Boxes/QXL); agora o
  processo xfdesktop e reiniciado para reler o xfconf
- Script de aplicacao do wallpaper agora descobre o nome real do monitor
  via xrandr, alem do fallback "monitor0" (confirmado como o nome usado
  neste ambiente de teste)

* Fri Jun 19 2026 CapivaraOS Project <capivaraos-bot@users.noreply.github.com> - 1.0.0-1
- Versao inicial do CapivaraOS Pup (Fedora 44, Xfce)
