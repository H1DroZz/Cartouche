"""Where a build runs: the build host.

By default a build runs where the builder runs: on a Mac (kind "macos"), or
natively on the machine the engine itself runs on (kind "native", the default
on Linux, where the engine's tests run with a simulated nxnative). Choosing
"darling" explicitly — the CARTOUCHE_BUILD_HOST environment variable, or the
build_host setting — runs the macOS tools of a build through Darling on a
Linux machine: the build's Python stays the native one (the whitelist below),
and every other tool a build calls by name is resolved through the shims of
bin/darling-shims on the builds' PATH, or wrapped by wrap() where the builder
runs one itself (toolchain.run, build.run).

Darling is never a default: without an explicit choice the behavior is
exactly as it was. An explicit host that is not there fails loudly, with what
to do about it (require()), never silently.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .i18n import t
from .paths import Paths

# The environment variable that chooses the build host, over the setting.
ENV_HOST = "CARTOUCHE_BUILD_HOST"
# The kinds select() accepts, besides "" and "auto" (the platform's default).
# A future pure-Linux host (swift + ldid, no container) adds its own kind alone.
KINDS = ("macos", "native", "darling")
DARLING = "darling"
# The shims folder, under the builder's own bin folder.
SHIMS = "darling-shims"
# The pinned Darling release (recon §3): userspace since 2022, no kernel
# module, works on a CI runner; `darling shell sw_vers` initialises ~/.darling.
DARLING_RELEASE = "v0.1.20260608"
DARLING_URL = f"https://github.com/darlinghq/darling/releases/download/{DARLING_RELEASE}/debs_20260608.zip"
DARLING_INSTALL = f"wget -O debs.zip {DARLING_URL} && unzip debs.zip && sudo dpkg -i darling_*.deb"
# The install script (builder/tools) and the docs page of a Darling build.
DARLING_INSTALL_SCRIPT = "builder/tools/install_darling.sh"
DARLING_DOCS = "docs/darling-linux-build.md"
# How long a probe of the Darling prefix may take before the host counts as
# unavailable: a wedged `darling shell` must not hang a batch's start.
PROBE_TIMEOUT = 60
# The builder's words for the host's own messages (i18n.py), named as
# force.py names its own; the catalog's entries come with them.
KEY_DARLING_METAL = "host.darling_metal"  # no Metal compiler in the prefix: no IPA under Darling
# The tools that stay native under Darling: the build's own Python
# environment, git, the packers. Everything else a build runs by name is a
# macOS tool and goes through `darling shell`.
NATIVE_TOOLS = frozenset({"python", "python3", "git", "zstd", "zip", "unzip", "tar", "dotnet"})
# The macOS tools the IPA build calls by name, each with a shim of
# bin/darling-shims that runs it in the Darling prefix (`darling shell …`).
# codesign may become the native ldid later (recon §2.2); until then the
# prefix's own codesign is used.
DARLING_TOOLS = {
    "xcrun": "/usr/bin/xcrun",
    "xcodebuild": "/usr/bin/xcodebuild",
    "xcode-select": "/usr/bin/xcode-select",
    "metal": "/usr/bin/metal",
    "metallib": "/usr/bin/metallib",
    "metal-tt": "/usr/bin/metal-tt",
    "codesign": "/usr/bin/codesign",
    "plutil": "/usr/bin/plutil",
    "sips": "/usr/bin/sips",
    "xcodegen": "/usr/bin/xcodegen",
    "actool": "/usr/bin/actool",
    "ditto": "/usr/bin/ditto",
    "sw_vers": "/usr/bin/sw_vers",
    "sysctl": "/usr/sbin/sysctl",
    "xattr": "/usr/bin/xattr",
    "hdiutil": "/usr/bin/hdiutil",
    "PlistBuddy": "/usr/libexec/PlistBuddy",
}
SHIM = '#!/bin/sh\n# A macOS tool of a build on a Darling host: run it in the prefix.\nexec darling shell {tool} "$@"\n'


class HostNotAvailable(Exception):
    """An explicitly chosen build host that is not there: actionable, never silent."""


class DarlingNotAvailable(HostNotAvailable):
    """Darling was chosen (CARTOUCHE_BUILD_HOST / build_host) but is not usable."""


class UnknownHostError(ValueError):
    """A build host kind that does not exist: the message lists the valid ones."""


def _prefix_ok() -> bool:
    """Whether `darling shell sw_vers` answers within PROBE_TIMEOUT: the
    Darling prefix works (a timeout counts as unavailable, never hangs)."""
    try:
        done = subprocess.run([DARLING, "shell", "sw_vers"], capture_output=True, text=True, errors="replace", timeout=PROBE_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return False
    return done.returncode == 0 and "ProductVersion" in done.stdout + done.stderr


def write_shims(folder: Path) -> Path:
    """The darling-shims folder, its wrappers written: each macOS tool runs in
    the Darling prefix. Written only when it changed, as the dotnet lock is."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, tool in DARLING_TOOLS.items():
        shim = folder / name
        text = SHIM.format(tool=tool)
        if not shim.exists() or shim.read_text(encoding="utf-8") != text:
            shim.write_text(text, encoding="utf-8")
            shim.chmod(0o755)
    return folder


@dataclass
class BuildHost:
    """Where a build runs. kind: "macos" (the default on a Mac), "native"
    (the default elsewhere), "darling" (explicit only). EXPLICIT: chosen by
    the environment or the settings, not by the platform's default."""

    kind: str
    explicit: bool = False
    _present: bool | None = field(default=None, repr=False, compare=False)

    # ---- The interface -----------------------------------------------------

    def present(self) -> bool:
        """Whether the host itself is there and working — a real probe, not a
        guess (Darling: on the PATH and `darling shell sw_vers` answers)."""
        return sys.platform == "darwin" if self.kind == "macos" else True

    def available(self) -> bool:
        """Whether the host can run the Apple tools a build needs right now:
        natively on a Mac, through Darling when it is there. This is the
        batch's tool gate (batch.Runner._prepare): the plain native host on
        another OS runs none, and the gate stays off there, as before."""
        if self.kind == "darling":
            return self.present()
        return sys.platform == "darwin"

    def require(self) -> None:
        """An explicitly chosen host that is not there says so, loudly and
        with what to do about it — never silently."""
        if self.explicit and not self.present():
            raise HostNotAvailable(self.hint)

    @property
    def hint(self) -> str:
        return (f'build host "{self.kind}" was chosen ({ENV_HOST} or the build_host setting) but is not usable here: '
                f'this machine is {sys.platform}; choose "darling" on Linux, or "auto" for this machine\'s own host.')

    def wrap(self, args: list[str]) -> list[str]:
        """The command as this host runs it: identity unless the host wraps
        the macOS tools (Darling: `darling shell …`)."""
        return list(args)

    def path_extra(self, paths: Paths) -> str | None:
        """A folder to put first on the builds' PATH (the darling shims), or
        None: the environment is then exactly as it was."""
        return None

    def doctor(self, paths: Paths, engine_root: Path | None, log=None) -> list:
        """The host's checks, tool by tool. LOG, when given, gets each probe's
        command and its stdout/stderr (the batch's log)."""
        from . import toolchain

        return toolchain._doctor_native(paths, engine_root)

    def records_identity(self) -> bool:
        """Whether a build records the Apple tools it was made with (identity):
        on a Mac as before, and on darling through the shell."""
        return sys.platform == "darwin" or self.kind == "darling"


class MacHost(BuildHost):
    """The Mac itself: the default on darwin. Everything as it was."""

    kind = "macos"

    def __init__(self, explicit: bool = False):
        super().__init__(self.kind, explicit)


class NativeHost(BuildHost):
    """The machine as it is, no wrapper: the default outside a Mac. The
    native host is wherever the builder runs, so it needs nothing installed
    (require() never fails for it); it runs the Apple tools only where they
    are native, on a Mac."""

    kind = "native"

    def __init__(self, explicit: bool = False):
        super().__init__(self.kind, explicit)

    def require(self) -> None:
        pass  # nothing to install: the native host is this machine


class DarlingHost(BuildHost):
    """A Linux machine running the macOS tools of a build in Darling's
    prefix: `darling shell …` for each tool, shims on the builds' PATH."""

    kind = "darling"

    def __init__(self, explicit: bool = False):
        super().__init__(self.kind, explicit)

    def present(self) -> bool:
        if self._present is None:
            self._present = shutil.which(DARLING) is not None and _prefix_ok()
        return self._present

    def available(self) -> bool:
        """A real probe with a timeout: `darling` on the PATH and
        `darling shell sw_vers` answering within PROBE_TIMEOUT seconds."""
        return self.present()

    def require(self) -> None:
        if self.explicit and not self.present():
            raise DarlingNotAvailable(self.hint)

    @property
    def hint(self) -> str:
        return (f'build host "darling" was chosen ({ENV_HOST} or the build_host setting) but darling is not usable here: '
                f"install the pinned release {DARLING_RELEASE} with {DARLING_INSTALL_SCRIPT} ({DARLING_INSTALL}; see {DARLING_DOCS}), "
                'then run "darling shell sw_vers" once to initialise the prefix (~/.darling), '
                'or choose another host ("auto" or "native").')

    def wrap(self, args: list[str]) -> list[str]:
        """Darling runs the macOS tools in its prefix; the tools of the
        whitelist (the build's Python, git, the packers…) stay native."""
        if not args:
            return list(args)
        if os.path.basename(str(args[0])) in NATIVE_TOOLS:
            return list(args)
        return [DARLING, "shell", *args]

    def path_extra(self, paths: Paths) -> str | None:
        return str(write_shims(paths.bin / SHIMS))

    def doctor(self, paths: Paths, engine_root: Path | None, log=None) -> list:
        """The checks on a Darling host: the prefix itself, the tools that
        stay native, and the Apple tools through the prefix. xcodebuild
        segfaults under Darling (darlinghq/darling#488), so the prefix is
        probed directly: sw_vers, the selected developer directory, and the
        Metal compiler (`xcrun -sdk iphoneos metal --version`). Each probe's
        command and stdout/stderr go to LOG (the batch's log) when given."""
        from . import toolchain
        from .toolchain import Check

        env = toolchain.environment(paths, host=self)
        checks: list[Check] = []
        code, out = toolchain.run(["sw_vers"], env, host=self, timeout=120, log=log)
        version = next((line.partition(":")[2].strip() for line in out.splitlines() if line.startswith("ProductVersion:")), "")
        checks.append(Check("darling", code == 0 and bool(version), version or (out.splitlines() or [""])[-1],
                            f"Install Darling {DARLING_RELEASE} and initialise its prefix: {DARLING_INSTALL}; "
                            'then run "darling shell sw_vers" once.', DARLING_INSTALL))
        checks.append(toolchain._git_check(env))
        checks += toolchain._native_tools_checks(paths, engine_root, env)
        sdk = toolchain.ios_sdk(env, host=self, log=log)
        checks.append(Check("ios_sdk", bool(sdk), sdk or "", t("fix.ios_sdk"), "xcodebuild -downloadPlatform iOS"))
        wanted = toolchain.wanted_xcode(engine_root)
        code, out = toolchain.run(["xcode-select", "-p"], env, host=self, timeout=PROBE_TIMEOUT, log=log)
        checks.append(Check("xcode", code == 0 and bool(out), out or "", t("fix.xcode", wanted=wanted),
                            "" if code == 0 else f"xcode-select --switch /Applications/Xcode-{wanted}.app"))
        metal = toolchain.metal_version(env, host=self, log=log)
        locked = toolchain.locked_metal(engine_root) if engine_root else None
        metal_ok = bool(metal) and (not locked or metal == locked)
        # Strict under Darling (no DM_ALLOW_OTHER_METAL): an IPA's shaders
        # are compiled with the one Metal compiler nxnative's chain was
        # locked with (Xcode 27.2) — a missing or different compiler blocks
        # every build, not just an NVN game's.
        checks.append(Check("metal", metal_ok, metal or "", t("fix.metal", locked=locked or f"Xcode {wanted}"),
                            f"darling shell xcodebuild -downloadComponent MetalToolchain (see {DARLING_DOCS})", blocking=True))
        return checks


_HOSTS = {cls.kind: cls for cls in (MacHost, NativeHost, DarlingHost)}


def by_kind(kind: str, explicit: bool = False) -> BuildHost:
    return _HOSTS[kind](explicit=explicit)


def select(paths: Paths, config) -> BuildHost:
    """The build host: CARTOUCHE_BUILD_HOST first, then the build_host
    setting, else the platform's default — "macos" on a Mac, "native"
    elsewhere. An unknown value raises, listing the valid ones."""
    raw = os.environ.get(ENV_HOST, "").strip()
    from_env = bool(raw)
    if not raw:
        raw = str(getattr(config, "build_host", "") or "").strip()
    value = raw.lower()
    if value in ("", "auto"):
        return by_kind("macos" if sys.platform == "darwin" else "native")
    if value not in KINDS:
        raise UnknownHostError(f'unknown build host "{raw}" ({ENV_HOST} or the build_host setting); '
                               f'valid values: "", "auto", {", ".join(repr(k) for k in KINDS)}')
    return by_kind(value, explicit=True)
