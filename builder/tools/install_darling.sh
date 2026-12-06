#!/usr/bin/env bash
# Install a pinned Darling host on Linux (CI container or Arch/CachyOS dev box).
#
# Ubuntu/Debian: downloads debs_<ver>.zip from the pinned GitHub release and
# installs it with dpkg. Arch/derivatives: installs the prebuilt AUR darling-bin
# at the pinned version (darling-git source build as fallback), and the prebuilt
# ldid linux x86_64 binary from the pinned Procursus release (the AUR ldid source
# build fails against OpenSSL 4).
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
    log "Arch/derivative detected: installing the prebuilt darling-bin (pinned $VERSION) from the AUR."
    if command -v yay >/dev/null 2>&1; then
        run yay -S --noconfirm darling-bin || run yay -S --noconfirm darling-git
    elif command -v paru >/dev/null 2>&1; then
        run paru -S --noconfirm darling-bin || run paru -S --noconfirm darling-git
    else
        die "no AUR helper (yay/paru) found; install darling-bin manually: https://aur.archlinux.org/packages/darling-bin"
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

install_ldid() {
    # The native Linux ad-hoc signer. Debian/Ubuntu ship ldid in universe; on
    # Arch the AUR source build fails against OpenSSL 4, so use the prebuilt
    # binary of the pinned Procursus release.
    local url="https://github.com/ProcursusTeam/ldid/releases/download/v2.1.5-procursus8/ldid_linux_x86_64"
    if command -v ldid >/dev/null 2>&1; then
        log "ldid already present: $(command -v ldid)"
        return 0
    fi
    case "$(detect_pkg)" in
        debian) run $(sudo_prefix) apt-get install -y ldid ;;
        arch)
            local dir="$HOME/.local/bin"
            log "Arch: installing the prebuilt ldid from $url"
            if [ "$DRY_RUN" -eq 1 ]; then
                printf '[install_darling] DRY-RUN: curl -fL -o %s/ldid %s && chmod +x %s/ldid\n' "$dir" "$url" "$dir"
                return 0
            fi
            mkdir -p "$dir"
            curl -fL -o "$dir/ldid" "$url"
            chmod +x "$dir/ldid"
            ;;
        *) die "cannot install ldid: unsupported package manager" ;;
    esac
}

darling_version_ok() {
    command -v darling >/dev/null 2>&1 || return 1
    [ "$DRY_RUN" -eq 1 ] && return 0
    # darling-bin/darling-git report the package version, not `darling --version` (which prints "HEAD @ …").
    if command -v pacman >/dev/null 2>&1; then
        # one package per query: pacman exits 1 on a missing one and pipefail would poison the pipe
        pacman -Q darling-bin 2>/dev/null | grep -q "${VERSION#v}" && return 0
        pacman -Q darling-git 2>/dev/null | grep -q "$VERSION" && return 0
        return 1
    fi
    if command -v dpkg >/dev/null 2>&1; then
        dpkg -l darling 2>/dev/null | grep -q "$VERSION"
        return
    fi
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

# Darling's binary must be setuid root: it creates the mount/PID namespaces
# the prefix needs (doctor's check.darling fails otherwise).
if [ "$DRY_RUN" -eq 0 ] && [ -f /usr/bin/darling ] && [ ! -u /usr/bin/darling ]; then
    log "setting setuid on /usr/bin/darling (mandatory for namespaces)"
    $(sudo_prefix) chmod u+s /usr/bin/darling
fi
# Initialize the prefix (first `darling shell` builds ~/.darling's root; the
# timeout guards against the dserver -111 shutdown hang on some kernels).
run timeout 120 darling shell sw_vers

# Host tools used by the CI smoke job: ldid signs ad-hoc natively on Linux,
# zstd packs. Never Xcode/CLT here (see header comment).
# Note: `darling shell` may print dserver_rpc_interrupt_enter -111 noise on
# exit on some kernels; the command's output and exit code are what count.
install_ldid
ensure_tool zstd zstd zstd

log "done. Verify with: builder/tools/darling_smoke.sh"
