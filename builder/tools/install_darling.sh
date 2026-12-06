#!/usr/bin/env bash
# Install a pinned Darling host on Linux (CI container or Arch/CachyOS dev box).
#
# Ubuntu/Debian: downloads debs_<ver>.zip from the pinned GitHub release and
# installs it with dpkg. Arch/derivatives: falls back to the AUR darling-git
# package with a clear message (source build is heavy).
#
# This script NEVER downloads Xcode or the Command Line Tools: the CI smoke
# job runs without any Apple toolchain (user decision, see recon §3). Signing
# uses the native Linux ldid package instead of codesign.
#
# Idempotent: an already-installed Darling at the pinned version is a no-op.
# Usage: install_darling.sh [--version v0.1.20260608] [--prefix ~/.darling] [--dry-run] [--help]
set -euo pipefail

PINNED_VERSION="v0.1.20260608"
VERSION="$PINNED_VERSION"
PREFIX="${DPREFIX:-$HOME/.darling}"
DRY_RUN=0

log() { printf '[install_darling] %s\n' "$*"; }
die() { printf '[install_darling] ERROR: %s\n' "$*" >&2; exit 1; }

run() {
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '[install_darling] DRY-RUN: %s\n' "$*"
    else
        log "$*"
        "$@"
    fi
}

usage() {
    cat <<EOF
Usage: $(basename "$0") [--version TAG] [--prefix DIR] [--dry-run] [--help]

  --version TAG   Darling release tag to install (default: $PINNED_VERSION, pinned)
  --prefix DIR    Darling prefix (default: \$DPREFIX or ~/.darling)
  --dry-run       print what would run, change nothing
  --help          this text

Never downloads Xcode or the Command Line Tools (out of CI scope by decision).
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --version) [ $# -ge 2 ] || die "--version needs a value"; VERSION="$2"; shift 2 ;;
        --prefix)  [ $# -ge 2 ] || die "--prefix needs a value";  PREFIX="$2";  shift 2 ;;
        --dry-run) DRY_RUN=1; shift ;;
        --help|-h) usage; exit 0 ;;
        *) die "unknown argument: $1 (try --help)" ;;
    esac
done

# Asset name: v0.1.20260608 -> debs_20260608.zip
ASSET_VER="${VERSION#v}"
ASSET_VER="${ASSET_VER//./}"
DEBS_URL="https://github.com/darlinghq/darling/releases/download/${VERSION}/debs_${ASSET_VER}.zip"

detect_pkg() {
    if command -v apt-get >/dev/null 2>&1; then echo debian
    elif command -v pacman >/dev/null 2>&1; then echo arch
    else echo unknown; fi
}

sudo_prefix() {
    if [ "$(id -u)" -eq 0 ]; then echo ""
    elif command -v sudo >/dev/null 2>&1; then echo sudo
    else die "root or sudo is required to install system packages"; fi
}

install_deb() {
    local work
    work="$(mktemp -d)"
    log "downloading $DEBS_URL"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '[install_darling] DRY-RUN: curl -fL -o %s/debs.zip %s\n' "$work" "$DEBS_URL"
        printf '[install_darling] DRY-RUN: unzip -o %s/debs.zip -d %s\n' "$work" "$work"
        printf '[install_darling] DRY-RUN: %s dpkg -i %s/darling_*.deb\n' "$(sudo_prefix)" "$work"
    else
        curl -fL -o "$work/debs.zip" "$DEBS_URL"
        unzip -o "$work/debs.zip" -d "$work"
        # shellcheck disable=SC2086
        $(sudo_prefix) dpkg -i "$work"/darling_*.deb
        rm -rf "$work"
    fi
}

install_aur() {
    log "Arch/derivative detected: installing darling-git from the AUR (source build, heavy)."
    log "If no AUR helper is present: git clone https://aur.archlinux.org/darling-git.git && cd darling-git && makepkg -si"
    if command -v yay >/dev/null 2>&1; then
        run yay -S --noconfirm darling-git
    elif command -v paru >/dev/null 2>&1; then
        run paru -S --noconfirm darling-git
    else
        die "no AUR helper (yay/paru) found; install darling-git manually: https://aur.archlinux.org/packages/darling-git"
    fi
}

ensure_tool() {
    # ensure_tool <name> <debian-pkg> <arch-pkg>
    local name="$1" deb="$2" arch="$3"
    if command -v "$name" >/dev/null 2>&1; then
        log "$name already present: $(command -v "$name")"
        return 0
    fi
    case "$(detect_pkg)" in
        debian) run $(sudo_prefix) apt-get install -y "$deb" ;;
        arch)   run $(sudo_prefix) pacman -S --noconfirm "$arch" ;;
        *)      die "cannot install $name: unsupported package manager" ;;
    esac
}

darling_version_ok() {
    command -v darling >/dev/null 2>&1 || return 1
    [ "$DRY_RUN" -eq 1 ] && return 0
    darling --version 2>/dev/null | grep -q "$VERSION"
}

log "pinned Darling version: $VERSION (prefix: $PREFIX)"
export DPREFIX="$PREFIX"

if darling_version_ok; then
    log "darling $VERSION already installed: no-op"
else
    case "$(detect_pkg)" in
        debian) install_deb ;;
        arch)   install_aur ;;
        *)      die "unsupported distro (need apt-get or pacman); install Darling manually: https://docs.darlinghq.org/installing-software.html" ;;
    esac
fi

# Initialize the prefix (first `darling shell` builds ~/.darling's root).
run darling shell sw_vers

# Host tools used by the CI smoke job: ldid signs ad-hoc natively on Linux,
# zstd packs. Never Xcode/CLT here (see header comment).
ensure_tool ldid ldid ldid
ensure_tool zstd zstd zstd

log "done. Verify with: builder/tools/darling_smoke.sh"
