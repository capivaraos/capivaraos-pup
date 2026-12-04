#!/bin/bash
# Full build of CapivaraOS Pup (Fedora 45 Xfce): installs the dependencies,
# builds the RPMs, sets up a local repository with them and builds the live ISO
# with livemedia-creator.
#
# Needs root (dnf install and livemedia-creator --no-virt) and network access
# (Fedora packages). Run it in an interactive terminal: it asks for the sudo
# password and takes a long time.
#
# Usage:
#   ./build-all.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR=/var/tmp/capivaraos-pup-repo
RESULT_DIR=/var/tmp/capivaraos-pup-result
ISO_NAME=CapivaraOS-Pup-2.0.1-x86_64.iso
# Name of the ISO until it passes the checks at the end.
UNVERIFIED="UNVERIFIED-${ISO_NAME}"

echo "==> 1/4: Installing dependencies (lorax, rpm-build, ImageMagick, git, createrepo_c, xorriso, squashfs-tools, python3-rpm, bubblewrap)..."
sudo dnf install -y lorax rpm-build ImageMagick git createrepo_c \
    xorriso squashfs-tools python3-rpm bubblewrap
# An ISO of an earlier run does not keep the final name while this run lasts.
if [ -e "${RESULT_DIR}/${ISO_NAME}" ]; then
    sudo mv -f "${RESULT_DIR}/${ISO_NAME}" "${RESULT_DIR}/${UNVERIFIED}"
fi

echo "==> 2/4: Building the RPMs (capivaraos-branding + capivara-central + capivaraos-repos + capivaraos-upgrade)..."
"$SCRIPT_DIR/rpm/build-rpm.sh"
"$SCRIPT_DIR/apps/capivara-central/rpm/build-rpm.sh"
"$SCRIPT_DIR/rpm/build-rpm-repos.sh"
"$SCRIPT_DIR/rpm/build-rpm-wallpapers.sh"
"$SCRIPT_DIR/rpm/build-rpm-upgrade.sh"

echo "==> 3/4: Creating the local repository in ${REPO_DIR}..."
# ~/rpmbuild/RPMS/noarch/ holds the RPMs of every spin built on this machine.
# A "capivaraos-branding-*.rpm" glob would take all of them, and dnf could then
# pick another spin's package: the highest NEVRA wins.
sudo rm -rf "$REPO_DIR"
mkdir -p -m 0755 "$REPO_DIR"
if [ -L "$REPO_DIR" ] || [ ! -O "$REPO_DIR" ] || [ -n "$(find "$REPO_DIR" -maxdepth 0 -perm /022)" ]; then
    echo "ERROR: ${REPO_DIR} must be a directory that only this user can write to." >&2
    exit 1
fi
KEYS_DIR=$(mktemp -d)
trap 'rm -rf "$KEYS_DIR"' EXIT
/usr/bin/python3 -I "$SCRIPT_DIR/tests/check-iso-packages.py" --fetch "$KEYS_DIR"
BUILT_RPMS=()
# Resolves the exact NEVRA (Version and Release) of each spec and copies only
# this spin's RPM.
for SPEC in "$SCRIPT_DIR/rpm/capivaraos-branding.spec" \
            "$SCRIPT_DIR/rpm/capivaraos-wallpapers.spec" \
            "$SCRIPT_DIR/apps/capivara-central/rpm/capivara-central.spec" \
            "$SCRIPT_DIR/rpm/capivaraos-repos.spec" \
            "$SCRIPT_DIR/rpm/capivaraos-upgrade.spec"; do
    NEVRA=$(rpmspec -q --qf '%{name}-%{version}-%{release}.%{arch}\n' "$SPEC" | head -1)
    RPM_FILE="$HOME/rpmbuild/RPMS/noarch/${NEVRA}.rpm"
    [ -f "$RPM_FILE" ] || { echo "ERROR: expected RPM not found: ${RPM_FILE}" >&2; exit 1; }
    cp -v "$RPM_FILE" "$REPO_DIR/"
    BUILT_RPMS+=("$REPO_DIR/${NEVRA}.rpm")
done
# -- COS Config Center -------------------------------------------------------
# Not built here: it comes already signed from our repository, the same package
# users get as an update. Takes the newest version of the channel and checks its
# signature against the project's public key, in an isolated rpmdb, before
# adding it to the local repository: trust comes from the signature, not the host.
# Channel: "testing", unless COS_CONFIG_CHANNEL=stable is set.
COS_CONFIG_CHANNEL="${COS_CONFIG_CHANNEL:-testing}"
COS_CONFIG_URL="https://repo.capivaraos.org/pup/f45/x86_64/${COS_CONFIG_CHANNEL}/"
echo "  downloading cos-config from ${COS_CONFIG_URL}"
_CC=$(mktemp -d)
cat > "$_CC/cos-config.repo" <<EOF
[cos-config-src]
name=cos-config-src
baseurl=${COS_CONFIG_URL}
enabled=1
gpgcheck=0
EOF
dnf -q -y --setopt=reposdir="$_CC" --setopt=cachedir="$_CC/cache" \
    --disablerepo='*' --enablerepo=cos-config-src --releasever=45 \
    download --destdir="$_CC/out" cos-config
COS_CONFIG_RPM=$(find "$_CC/out" -name 'cos-config-*.noarch.rpm' | sort -V | tail -1)
[ -n "$COS_CONFIG_RPM" ] || { echo "ERROR: could not download cos-config from ${COS_CONFIG_URL}" >&2; exit 1; }
rpm --dbpath "$_CC/db" --import "$SCRIPT_DIR/keys/RPM-GPG-KEY-capivaraos"
rpm --dbpath "$_CC/db" -K "$COS_CONFIG_RPM" | grep -q 'digests signatures OK$' \
    || { echo "ERROR: invalid signature on $(basename "$COS_CONFIG_RPM"); it is not added to the ISO." >&2; exit 1; }
rm -f "$REPO_DIR"/cos-config-*.rpm
cp -v "$COS_CONFIG_RPM" "$REPO_DIR/"
rm -rf "$_CC"
createrepo_c "$REPO_DIR"

echo "==> 4/4: Building the ISO with livemedia-creator (this can take a long time)..."
sudo rm -rf "$RESULT_DIR"

# anaconda (run through --no-virt/unshare) resolves "%include file.ks" against
# its own cwd, which is not this project's directory, so the kickstart is
# flattened into a single file first. See kickstart/ks-flatten.py.
FLAT_KS=/var/tmp/capivaraos-pup-flat.ks
sudo rm -f "$FLAT_KS"
( cd "$SCRIPT_DIR/kickstart" && python3 ks-flatten.py capivaraos-pup.ks > "$FLAT_KS" )

LIVEMEDIA_LOG="$SCRIPT_DIR/livemedia.log"

sudo livemedia-creator --ks="$FLAT_KS" \
    --no-virt --resultdir="$RESULT_DIR" \
    --logfile="$LIVEMEDIA_LOG" \
    --project="CapivaraOS Pup 2" --make-iso --iso-only \
    --iso-name="$UNVERIFIED" \
    --volid="CapivaraOS Pup 2.0.1" --variant="CapivaraOS Pup" \
    --releasever=45

# -- The ISO must contain the Fedora updates ---------------------------------
# Without this check, an ISO composed without the 'updates' repository would go
# unnoticed. Compares the kernel in the ISO with the newest one in 'updates'.
echo
echo "==> Checking that the ISO has the Fedora updates..."
ISO_KERNEL=$(grep -o "vmlinuz-[0-9][^ ']*" "$LIVEMEDIA_LOG" 2>/dev/null \
    | sed 's/vmlinuz-//; s/\.x86_64$//' | sort -V | tail -1)
_TMPREPO=$(mktemp -d)
cat > "$_TMPREPO/ucheck.repo" <<EOF
[ucheck]
name=ucheck
mirrorlist=https://mirrors.fedoraproject.org/mirrorlist?repo=updates-released-f45&arch=x86_64
enabled=1
EOF
LATEST_KERNEL=$(dnf -q --setopt=reposdir="$_TMPREPO" --disablerepo='*' --enablerepo=ucheck \
    --releasever=45 repoquery --qf '%{version}-%{release}\n' kernel-core 2>/dev/null \
    | sort -V | tail -1)
rm -rf "$_TMPREPO"

if [ -z "$ISO_KERNEL" ]; then
    echo "WARNING: could not read the ISO kernel from ${LIVEMEDIA_LOG}; check skipped." >&2
elif [ -z "$LATEST_KERNEL" ]; then
    echo "WARNING: could not query the updates repository (network?); check skipped." >&2
elif [ "$ISO_KERNEL" != "$LATEST_KERNEL" ]; then
    echo "ERROR: the ISO has kernel ${ISO_KERNEL}, but the updates repository has ${LATEST_KERNEL}." >&2
    echo "      The updates repository was not applied: the ISO is out of date." >&2
    exit 1
else
    echo "==> OK: the ISO has kernel ${ISO_KERNEL}, the same as the updates repository."
fi

echo
echo "==> Checking the package signatures of the ISO..."
if ! /usr/bin/python3 -I "$SCRIPT_DIR/tests/check-iso-packages.py" \
        "${RESULT_DIR}/${UNVERIFIED}" "$KEYS_DIR" "${BUILT_RPMS[@]}"; then
    echo "ERROR: the ISO did not pass the check and keeps the name ${UNVERIFIED}." >&2
    exit 1
fi
sudo mv "${RESULT_DIR}/${UNVERIFIED}" "${RESULT_DIR}/${ISO_NAME}" || {
    echo "ERROR: the ISO passed the check but could not be renamed from ${UNVERIFIED}." >&2
    exit 1
}

echo
echo "==> Done. ISO: ${RESULT_DIR}/${ISO_NAME}"
