# Building on Linux with Darling

Cartouche Builder's engine is a Python program that runs anywhere, but a game's build calls macOS tools by name (`xcrun`, `metal`, `codesign`, …). On a Linux machine those tools can run inside [Darling](https://www.darlinghq.org/), a macOS compatibility layer: this page describes how the builder chooses such a **build host**, how Darling is installed, and what works and what does not on it. The scope is **iOS IPAs only**: the Mac app's builds (`ditto`, APFS clones, app signing) stay on a real Mac.

## The build host

Where a build runs is a choice of the builder, in [`builder/cartouche_builder/host.py`](../builder/cartouche_builder/host.py):

- **kinds**: `"macos"` (a Mac), `"native"` (the machine the engine itself runs on — the default on Linux), `"darling"` (macOS tools through Darling on a Linux machine).
- **selection**: the `CARTOUCHE_BUILD_HOST` environment variable wins, then the `build_host` field of `config.json` (`""`/`"auto"` = this machine's own host; config version 4). Darling is never a default: without an explicit choice the behavior is exactly what it was.
- **what changes on `darling`**: the build's own Python environment stays native (as do `git`, `zstd`, `zip`, `tar`, `dotnet` — `NATIVE_TOOLS`), and every other tool a build calls by name is a macOS tool: it is resolved through the shims of `bin/darling-shims`, which `host.write_shims()` writes as wrappers running `darling shell <tool> "$@"`, put first on the builds' PATH (`toolchain.search_path`), or wrapped where the builder runs one itself (`host.wrap`, used by `toolchain.run` and `build.run`). An explicitly chosen host that is not there fails loudly, with what to do about it (`host.require()`), never silently.

## Installing Darling

Pinned release: **`v0.1.20260608`** (`host.DARLING_RELEASE`). Since 2022 Darling is 100 % userspace (no kernel module), so it works unprivileged on a CI runner; the first `darling shell` builds the prefix at `~/.darling` (`DPREFIX`).

- **Ubuntu/Debian (CI runner, dev box)**: [`builder/tools/install_darling.sh`](../builder/tools/install_darling.sh) downloads `debs_20260608.zip` from the pinned GitHub release and installs it with `dpkg`, then initializes the prefix and ensures the native host tools (`ldid`, `zstd`):

  ```
  bash builder/tools/install_darling.sh --version v0.1.20260608
  ```

  The script is idempotent: an already-installed Darling at the pinned version is a no-op (the CI job runs it twice to prove it). It **never downloads Xcode or the Command Line Tools** — that is a decision: no Apple ID, no EULA, nothing ~12 Go in CI.
- **Arch/CachyOS**: the script falls back to the AUR `darling-git` package with a clear message; `darling shell` is then identical.

## `darling shell` and the shims

- `darling shell` opens an interactive Bash in the prefix; `darling shell <cmd> <args…>` runs one command in it; `darling <prefix>/usr/bin/<tool>` runs a tool directly. Inside the prefix the Linux filesystem is visible at `/Volumes/SystemRoot`, and the Linux home is symlinked.
- The builder writes one shim per macOS tool (`DARLING_TOOLS`) into `bin/darling-shims`: each shim is `exec darling shell /usr/bin/<tool> "$@"`, so a build's `xcrun -sdk iphoneos metal …` line is unchanged and runs in the prefix. Signing uses the **native Linux `ldid`** (`ldid -S<entitlements> …`) instead of the prefix's `codesign` — the sideloader re-signs the IPA anyway.

## The canaries

[`builder/tools/darling_smoke.sh`](../builder/tools/darling_smoke.sh) runs the smoke checks and exits non-zero if any fails, printing `FAIL <what>: <why>` — never silently:

- `darling` on PATH, `darling shell sw_vers`, `darling shell uname -m` = `x86_64`;
- native `ldid` and `zstd` present and running;
- with `--engine-root <nxnative checkout>`: `file(1)` on the pinned binaries `dmsh_xlate` and `nx_extract` (Mach-O universal x86_64+arm64 expected), `darling shell dmsh_xlate --source-sha` against `dm/gfx/tools/dmsh_chain.lock`, `darling shell nx_extract --help`.

The CI job **`darling-smoke`** (`.github/workflows/ci.yml`, runner `ubuntu-24.04`, x86_64) runs the install script twice (idempotence), checks out nxnative at `catalog/nxnative.commit`, runs these canaries, and then the builder's whole test suite (`python3 -m unittest discover -s tests -t tests`), proving the native Linux path stays green with the host installed.

## Limitations, all explicit

Nothing below fails silently: each is an explicit error with its message, or a documented exclusion.

- **No Xcode in CI.** By decision, no Apple ID and no Xcode are downloaded in CI, so the smoke job runs without any Apple toolchain. A real IPA build needs Xcode **27.2 exactly** — nxnative's shader lock is strict: any other `metal --version` is an explicit failure, not a warning (`DM_ALLOW_OTHER_METAL` exists but changes the cache keys, and the shaders would not be the tested ones). Without the Metal toolchain in the prefix, a Darling batch stops at once with `host.darling_metal`, which names Xcode 27.2 and this page.
- **`xcodebuild` segfaults under Darling** (darlinghq/darling#488, open since 2019): the iOS app build cannot go through `xcodebuild` there; the workaround is compiling with `xcrun -sdk iphoneos clang` directly, the pattern of nxnative's own CI check (`dm/ios/tools/compile_check.py`).
- **The Metal compiler under Darling is unproven** (darlinghq/darling#326, open since 2017): `metal`/`metallib` are CPU compilers, but whether they run in the prefix is the **risk n°1** — until proven, an IPA build on Linux can stop there, explicitly.
- **Xcode 27.2's tools are arm64-only, so they cannot run on an x86_64 Darling host** (verified 2026-12-07: `metal` and `xcodebuild` in the installed Xcode 27.2 are `Mach-O arm64` only; Darling x86_64 executes x86_64 slices only, and reports macOS 11.7.4 vs the 26.6 Xcode 27.2 requires). Consequence, explicit: **on an x86_64 Linux server the shader compile step (`metal`) cannot run under Darling** — the batch stops at once with `host.darling_metal` (strict lock, no `DM_ALLOW_OTHER_METAL` by decision). Routes that keep the strict 27.2 lock: an **aarch64 Linux host** (Darling's arm64 support is still partial/experimental — darlinghq/darling#642 and the 2026 dev blogs — verify before buying hardware), or a hybrid where only the shader compile runs on a Mac. Relaxing the lock to an x86_64-capable older Xcode with `DM_ALLOW_OTHER_METAL=1` was refused (untested shaders, different cache keys).
- **No GPU, so no runtime capture**: booting the Mac host `dmhost` for `vk_capture`/`gl_capture`, the Oodle decode and the heap check need Metal and a GPU; Darling has none on a headless server. Games whose profile requires a capture are **excluded from Linux builds with an explicit failure** ("capture needs a Mac with a GPU"), not skipped quietly.
- **The offline pso archive is degraded explicitly**: `metal-tt` is optional; if it fails under Darling the IPA is built without the archive (first launch on the iPhone compiles the shaders, slower), as the builder already does when `metal-tt` refuses a GPU.
- **Performance**: Darling emulates the syscalls and is slow; a build that takes minutes on a Mac can take hours, especially the shader compile. Fine for nightly builds, not for waiting.
- **`prod.keys` on a Linux server**: the file the player chose is kept with rights **600** (`chmod 600`), never in a log, a report or the repository; at rest keep it encrypted or on an encrypted volume, as on a Mac.

## Going further: a real IPA build from Linux

The smoke job proves the host; a real IPA needs the iOS SDK and the Metal toolchain, which only a full Xcode brings (the Command Line Tools do not have them). Two documented routes:

1. **CI job `darling-xcode`** (ubuntu-24.04): downloads the Xcode 27.2 `.xip` with `xcodeinstall download` using the `APPLE_ID` + `APPLE_APP_SPECIFIC_PASSWORD` Actions secrets (never printed, `persist-credentials: false`), mounts it with `hdiutil` inside `darling shell`, installs `Xcode.app` into the prefix's `/Applications`, `xcode-select --switch`, then the blocking canary: `xcrun -sdk iphoneos metal --version` must answer 27.2. Set the two secrets on the repo (Settings → Secrets and variables → Actions); the app-specific password comes from appleid.apple.com → App-Specific Passwords. Risk: Apple may flag automated Apple-ID use; never commit the `.xip` or the secrets anywhere.
2. A privately hosted, versioned toolchain (iOS SDK + `MetalToolchain` component) installed in the prefix with `installer -pkg` — same licensing decision to make.

Until one of those is decided, `CARTOUCHE_BUILD_HOST=darling` on Linux covers the native canaries (extraction, shader translation, packing, `ldid` signing) and fails explicitly at the Metal step.

## Adding a build host

A future pure-Linux host (swift + ldid, no container) adds its own kind alone, in `host.py`: one entry in `KINDS`, one `BuildHost` subclass with `wrap()` (how a command runs on it), `path_extra()` (what goes first on the builds' PATH), `available()`/`require()` (loud when missing) and `doctor()` (its probes), plus its keys in `Engine.xcstrings` under `host.*`. `config.py` accepts the new kind because it validates against `HOST_KINDS`, and `batch.py` treats any available host alike — no other file changes.
