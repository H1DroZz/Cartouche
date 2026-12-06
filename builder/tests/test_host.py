"""The build host (host.py): how it is chosen, what it wraps, and that an
explicit host that is not there fails loudly. Darling is only ever chosen
explicitly; without a choice, the behavior is byte-identical to before (the
macos/native hosts wrap nothing and add no shims)."""

import io
import os
import subprocess
import sys
import unittest
from unittest import mock

from cartouche_builder import batch, build, host, toolchain
from cartouche_builder import config as configs
from cartouche_builder.paths import Paths

from support import Home


class Selection(Home):
    def test_the_default_is_the_platforms_own(self):
        paths = Paths.default()
        with mock.patch.dict(os.environ):
            os.environ.pop(host.ENV_HOST, None)
            chosen = host.select(paths, configs.Config())
            self.assertEqual(chosen.kind, "macos" if sys.platform == "darwin" else "native")
            self.assertFalse(chosen.explicit)
            with mock.patch.object(host.sys, "platform", "darwin"):
                self.assertEqual(host.select(paths, configs.Config()).kind, "macos")
            with mock.patch.object(host.sys, "platform", "linux"):
                self.assertEqual(host.select(paths, configs.Config()).kind, "native")

    def test_the_env_wins_over_the_setting(self):
        paths = Paths.default()
        with mock.patch.dict(os.environ, {host.ENV_HOST: "darling"}):
            chosen = host.select(paths, configs.Config(build_host="native"))
            self.assertEqual((chosen.kind, chosen.explicit), ("darling", True))
        with mock.patch.dict(os.environ, {host.ENV_HOST: "auto"}):
            chosen = host.select(paths, configs.Config(build_host="darling"))
            self.assertEqual((chosen.kind, chosen.explicit), ("macos" if sys.platform == "darwin" else "native", False))
        with mock.patch.dict(os.environ):
            os.environ.pop(host.ENV_HOST, None)
            chosen = host.select(paths, configs.Config(build_host="Darling"))
            self.assertEqual((chosen.kind, chosen.explicit), ("darling", True))

    def test_an_unknown_value_is_refused_with_the_valid_ones(self):
        paths = Paths.default()
        with mock.patch.dict(os.environ, {host.ENV_HOST: "amiga"}):
            with self.assertRaises(ValueError) as caught:
                host.select(paths, configs.Config())
        self.assertIn('"amiga"', str(caught.exception))
        for kind in host.KINDS:
            self.assertIn(kind, str(caught.exception))
        with mock.patch.dict(os.environ):
            os.environ.pop(host.ENV_HOST, None)
            with self.assertRaises(ValueError):
                host.select(paths, configs.Config(build_host="amiga"))

    def test_the_context_host_follows_the_env(self):
        with mock.patch.dict(os.environ, {host.ENV_HOST: "darling"}):
            ctx = batch.context()
            self.assertEqual((ctx.host.kind, ctx.host.explicit), ("darling", True))


class Wrap(Home):
    def test_darling_wraps_the_macos_tools_and_keeps_the_native_ones(self):
        darling = host.by_kind("darling", explicit=True)
        self.assertEqual(darling.wrap(["xcrun", "--version"]), ["darling", "shell", "xcrun", "--version"])
        self.assertEqual(darling.wrap(["xcodebuild", "-version"]), ["darling", "shell", "xcodebuild", "-version"])
        self.assertEqual(darling.wrap(["metal", "--version"]), ["darling", "shell", "metal", "--version"])
        # The build's own Python environment, git, the packers: native.
        python = str(self.tmp / "python" / "bin" / "python3")
        self.assertEqual(darling.wrap([python, "build_ipa_from_nsp.py"]), [python, "build_ipa_from_nsp.py"])
        for tool in ("git", "zstd", "zip", "unzip", "tar", "dotnet"):
            self.assertEqual(darling.wrap([tool, "x"]), [tool, "x"])
        self.assertEqual(darling.wrap([]), [])

    def test_the_default_hosts_wrap_nothing(self):
        for kind in ("macos", "native"):
            with self.subTest(kind=kind):
                plain = host.by_kind(kind)
                self.assertEqual(plain.wrap(["xcrun", "--version"]), ["xcrun", "--version"])
                self.assertEqual(plain.wrap(["/venv/bin/python3", "s.py"]), ["/venv/bin/python3", "s.py"])


class Available(Home):
    def test_darling_absent(self):
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(host.shutil, "which", return_value=None):
            self.assertFalse(darling.present())
            self.assertFalse(darling.available())

    def test_darling_present(self):
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(host.shutil, "which", return_value="/usr/bin/darling"), mock.patch.object(host, "_prefix_ok", return_value=True):
            self.assertTrue(darling.present())
            self.assertTrue(darling.available())

    def test_darling_binary_there_but_the_prefix_broken(self):
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(host.shutil, "which", return_value="/usr/bin/darling"), mock.patch.object(host, "_prefix_ok", return_value=False):
            self.assertFalse(darling.present())
            self.assertFalse(darling.available())

    def test_the_default_hosts(self):
        native = host.by_kind("native")
        self.assertTrue(native.present())  # the native host is wherever the builder runs
        with mock.patch.object(host.sys, "platform", "linux"):
            # No Apple tools natively: the batch's tool gate stays off, as before.
            self.assertFalse(native.available())
        with mock.patch.object(host.sys, "platform", "darwin"):
            self.assertTrue(native.available())
        mac = host.by_kind("macos")
        with mock.patch.object(host.sys, "platform", "darwin"):
            self.assertTrue(mac.present())
            self.assertTrue(mac.available())
        with mock.patch.object(host.sys, "platform", "linux"):
            self.assertFalse(mac.present())
            self.assertFalse(mac.available())

    def test_an_explicit_host_that_is_not_there_fails_loudly_and_actionably(self):
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(host.shutil, "which", return_value=None):
            with self.assertRaises(host.DarlingNotAvailable) as caught:
                darling.require()
        message = str(caught.exception)
        self.assertIn(host.DARLING_RELEASE, message)
        self.assertIn(host.DARLING_URL, message)
        self.assertIn('"darling shell sw_vers"', message)
        self.assertIn(host.ENV_HOST, message)
        # Not chosen explicitly, nothing to require (the default hosts never raise).
        host.by_kind("darling").require()
        host.by_kind("native", explicit=True).require()
        mac = host.by_kind("macos", explicit=True)
        with mock.patch.object(host.sys, "platform", "linux"):
            with self.assertRaises(host.HostNotAvailable):
                mac.require()

    def test_a_batch_refuses_an_explicit_darling_that_is_not_there(self):
        with mock.patch.dict(os.environ, {host.ENV_HOST: "darling"}), mock.patch.object(host.shutil, "which", return_value=None):
            ctx = batch.context()
            runner = batch.Runner(ctx, mock.Mock(head="0" * 40), [], check_tools=True)
            with self.assertRaises(batch.Blocked) as caught:
                runner._prepare()
        self.assertIn(host.DARLING_RELEASE, str(caught.exception))


class Environment(Home):
    def test_darling_prefixes_the_shims_on_the_path(self):
        paths = Paths.default()
        env = toolchain.environment(paths, host.by_kind("darling", explicit=True))
        shims = paths.bin / host.SHIMS
        self.assertTrue(env["PATH"].startswith(str(shims) + os.pathsep))
        self.assertIn('exec darling shell /usr/bin/xcrun "$@"', (shims / "xcrun").read_text(encoding="utf-8"))
        self.assertIn('exec darling shell /usr/bin/metal "$@"', (shims / "metal").read_text(encoding="utf-8"))
        self.assertIn('exec darling shell /usr/libexec/PlistBuddy "$@"', (shims / "PlistBuddy").read_text(encoding="utf-8"))
        self.assertTrue((shims / "xcrun").stat().st_mode & 0o111)
        # The whitelisted native tools get no shim: they stay native.
        for tool in host.NATIVE_TOOLS:
            self.assertFalse((shims / tool).exists())

    def test_the_default_hosts_leave_the_environment_byte_identical(self):
        paths = Paths.default()
        plain = toolchain.environment(paths)
        for kind in ("macos", "native"):
            with self.subTest(kind=kind):
                self.assertEqual(toolchain.environment(paths, host.by_kind(kind)), plain)
        self.assertFalse((paths.bin / host.SHIMS).exists())


class Doctor(Home):
    def test_the_default_hosts_doctor_is_the_one_there_always_was(self):
        paths = Paths.default()
        for kind in ("macos", "native"):
            with self.subTest(kind=kind):
                self.assertEqual(host.by_kind(kind).doctor(paths, None), toolchain._doctor_native(paths, None))
        # Without a host given, the public doctor picks the configured one.
        self.assertEqual(toolchain.doctor(paths, None), toolchain._doctor_native(paths, None))

    def test_darling_doctor_with_a_false_prefix(self):
        paths = Paths.default()
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(host.shutil, "which", return_value=None):
            checks = {c.key: c for c in darling.doctor(paths, None)}
        # No darling on this machine: the prefix probe fails, loudly, with the
        # pinned install command.
        self.assertIn("darling", checks)
        self.assertFalse(checks["darling"].ok)
        self.assertIn(host.DARLING_RELEASE, checks["darling"].command)
        self.assertIn("darling", [c.key for c in toolchain.blocking(list(checks.values()))])

    def test_darling_doctor_with_a_working_prefix(self):
        paths = Paths.default()
        darling = host.by_kind("darling", explicit=True)

        def fake_run(command, env=None, timeout=60, host=None, log=None):
            wrapped = host.wrap(command) if host is not None else command
            if wrapped[:3] == ["darling", "shell", "sw_vers"]:
                return 0, "ProductName:\tmacOS\nProductVersion:\t26.6\nBuildVersion:\t25G77\n"
            if "xcode-select" in wrapped:
                return 0, "/Applications/Xcode.app/Contents/Developer"
            return 127, "not in the prefix"

        with mock.patch.object(toolchain, "run", side_effect=fake_run), \
                mock.patch.object(toolchain, "ios_sdk", return_value="26.2"), \
                mock.patch.object(toolchain, "metal_version", return_value="Apple metal version 32023.404 (metalfe-32023.404.2)"):
            checks = {c.key: c for c in darling.doctor(paths, None)}
        self.assertTrue(checks["darling"].ok)
        self.assertEqual(checks["darling"].found, "26.6")
        self.assertTrue(checks["xcode"].ok)
        self.assertEqual(checks["xcode"].found, "/Applications/Xcode.app/Contents/Developer")
        self.assertTrue(checks["ios_sdk"].ok)
        self.assertTrue(checks["metal"].ok)


class Run(Home):
    def test_run_wraps_the_command_for_the_host(self):
        calls = []

        def fake_run(command, **kwargs):
            calls.append(list(command))

            class Done:
                returncode = 0
                stdout = "ok"
                stderr = ""
            return Done()

        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(toolchain.subprocess, "run", side_effect=fake_run):
            toolchain.run(["xcrun", "--version"], host=darling)
            toolchain.run(["/venv/bin/python3", "-c", "1"], host=darling)
            toolchain.run(["xcrun", "--version"], host=host.by_kind("native"))
            toolchain.run(["xcrun", "--version"])
        self.assertEqual(calls, [
            ["darling", "shell", "xcrun", "--version"],
            ["/venv/bin/python3", "-c", "1"],
            ["xcrun", "--version"],
            ["xcrun", "--version"],
        ])

    def test_build_run_wraps_the_command_for_the_host(self):
        seen = []

        class FakePopen:
            def __init__(self, args, **kwargs):
                seen.append(list(args))
                self.stdout = io.StringIO("")
                self.stderr = io.StringIO("")
                self.returncode = 0

            def wait(self):
                return 0

        log = self.tmp / "logs" / "build.log"
        darling = host.by_kind("darling", explicit=True)
        python = str(self.tmp / "python" / "bin" / "python3")
        with mock.patch.object(build.subprocess, "Popen", FakePopen):
            build.run([python, "script.py"], self.tmp, dict(os.environ), log, host=darling)
            build.run(["xcrun", "metal", "--version"], self.tmp, dict(os.environ), log, host=darling)
            build.run(["xcrun", "metal", "--version"], self.tmp, dict(os.environ), log, host=host.by_kind("native"))
            build.run(["xcrun", "metal", "--version"], self.tmp, dict(os.environ), log)
        # The build's Python (whitelisted) stays native even on darling; the
        # macOS tools go through the shell; without a host, nothing changes.
        self.assertEqual(seen, [
            [python, "script.py"],
            ["darling", "shell", "xcrun", "metal", "--version"],
            ["xcrun", "metal", "--version"],
            ["xcrun", "metal", "--version"],
        ])



class Robustness(Home):
    """The probe's timeout and actionable errors, the darling doctor's prefix
    probes, the batch's immediate Blocked, and the probes' captured logs."""

    def test_the_prefix_probe_is_bounded_and_a_timeout_counts_as_unavailable(self):
        darling = host.by_kind("darling", explicit=True)
        seen = {}

        def fake_run(command, **kwargs):
            seen.update(kwargs)

            class Done:
                returncode = 0
                stdout = "ProductVersion:\t26.6\n"
                stderr = ""
            return Done()

        with mock.patch.object(host.shutil, "which", return_value="/usr/bin/darling"), \
                mock.patch.object(host.subprocess, "run", side_effect=fake_run):
            self.assertTrue(darling.available())
        self.assertEqual(seen.get("timeout"), host.PROBE_TIMEOUT)

        # A wedged `darling shell` (timeout) is unavailable, and the explicit
        # choice says so, actionably: pinned release, install script, docs.
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(host.shutil, "which", return_value="/usr/bin/darling"), \
                mock.patch.object(host.subprocess, "run", side_effect=subprocess.TimeoutExpired("darling", host.PROBE_TIMEOUT)):
            self.assertFalse(darling.present())
            self.assertFalse(darling.available())
            with self.assertRaises(host.DarlingNotAvailable) as caught:
                darling.require()
        message = str(caught.exception)
        self.assertIn(host.DARLING_RELEASE, message)
        self.assertIn(host.DARLING_URL, message)
        self.assertIn(host.DARLING_INSTALL_SCRIPT, message)
        self.assertIn(host.DARLING_DOCS, message)

    def test_an_unknown_host_kind_is_refused_listing_the_valid_ones(self):
        paths = Paths.default()
        with mock.patch.dict(os.environ, {host.ENV_HOST: "amiga"}):
            with self.assertRaises(host.UnknownHostError) as caught:
                host.select(paths, configs.Config())
        self.assertIsInstance(caught.exception, ValueError)  # the app gets a clear message, not a bare exception
        self.assertIn('"amiga"', str(caught.exception))
        for kind in host.KINDS:
            self.assertIn(kind, str(caught.exception))
        # Through the batch's context it is a Blocked, as the other host errors.
        with mock.patch.dict(os.environ, {host.ENV_HOST: "amiga"}):
            with self.assertRaises(batch.Blocked) as blocked:
                batch.context().host
        self.assertIn('"amiga"', str(blocked.exception))

    def test_darling_doctor_probes_the_prefix_and_blocks_without_metal(self):
        paths = Paths.default()
        darling = host.by_kind("darling", explicit=True)

        def fake_run(command, env=None, timeout=60, host=None, log=None):
            wrapped = host.wrap(command) if host is not None else command
            if wrapped[:3] == ["darling", "shell", "sw_vers"]:
                return 0, "ProductName:\tmacOS\nProductVersion:\t26.6\n"
            if "xcode-select" in wrapped:
                return 0, "/Applications/Xcode.app/Contents/Developer"
            return 127, "not in the prefix"

        with mock.patch.object(toolchain, "run", side_effect=fake_run), \
                mock.patch.object(toolchain, "_git_check", return_value=toolchain.Check("git", True, "")), \
                mock.patch.object(toolchain, "_native_tools_checks", return_value=[]), \
                mock.patch.object(toolchain, "ios_sdk", return_value="26.2"), \
                mock.patch.object(toolchain, "metal_version", return_value=None):
            checks = {c.key: c for c in darling.doctor(paths, None)}
        # The prefix probes, not the Mac host's checks (macos version,
        # Rosetta) nor xcodebuild (segfaults under Darling, #488).
        self.assertNotIn("macos", checks)
        self.assertNotIn("rosetta", checks)
        self.assertTrue(checks["darling"].ok)
        metal = checks["metal"]
        self.assertFalse(metal.ok)
        self.assertTrue(metal.blocking)  # strict: no metal in the prefix, no IPA
        self.assertIn("metal", [c.key for c in toolchain.blocking(list(checks.values()))])
        self.assertIn(host.DARLING_DOCS, metal.command)

    def test_darling_doctor_refuses_a_metal_other_than_the_locked_one(self):
        paths = Paths.default()
        engine = self.tmp / "engine"
        (engine / "dm" / "gfx" / "tools").mkdir(parents=True)
        (engine / "dm" / "gfx" / "tools" / "dmsh_chain.lock").write_text("metal_iphoneos\tApple metal version 32023.404 (metalfe-32023.404.2)\n")
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(toolchain, "run", return_value=(0, "ProductVersion:\t26.6")), \
                mock.patch.object(toolchain, "_git_check", return_value=toolchain.Check("git", True, "")), \
                mock.patch.object(toolchain, "_native_tools_checks", return_value=[]), \
                mock.patch.object(toolchain, "ios_sdk", return_value="26.2"), \
                mock.patch.object(toolchain, "metal_version", return_value="Apple metal version 99999.1 (other)"):
            checks = {c.key: c for c in darling.doctor(paths, engine)}
        self.assertFalse(checks["metal"].ok)  # a different compiler than the locked one…
        self.assertTrue(checks["metal"].blocking)  # …blocks too, strictly (no DM_ALLOW_OTHER_METAL)

    def test_a_batch_starts_blocked_at_once_when_darling_is_not_there(self):
        with mock.patch.dict(os.environ, {host.ENV_HOST: "darling"}), \
                mock.patch.object(host.shutil, "which", return_value=None):
            ctx = batch.context()
            runner = batch.Runner(ctx, mock.Mock(head="0" * 40), [], check_tools=True)
            with self.assertRaises(batch.Blocked) as caught:
                runner._prepare()
        message = str(caught.exception)
        self.assertIn(host.DARLING_RELEASE, message)
        self.assertIn(host.DARLING_INSTALL_SCRIPT, message)
        self.assertIn(host.DARLING_DOCS, message)

    def test_a_batch_on_darling_without_the_prefixs_metal_is_blocked_with_the_docs(self):
        with mock.patch.dict(os.environ, {host.ENV_HOST: "darling"}), \
                mock.patch.object(host.shutil, "which", return_value="/usr/bin/darling"), \
                mock.patch.object(host, "_prefix_ok", return_value=True), \
                mock.patch.object(toolchain, "doctor", return_value=[toolchain.Check("metal", False, "", "fix", "cmd")]) as doctor_mock:
            ctx = batch.context()
            runner = batch.Runner(ctx, mock.Mock(head="0" * 40), [], check_tools=True)

            def fake_t(key, **params):
                return " ".join([key, *(f"{name}={value}" for name, value in params.items())])

            with mock.patch.object(batch, "t", side_effect=fake_t):
                with self.assertRaises(batch.Blocked) as caught:
                    runner._prepare()
        message = str(caught.exception)
        self.assertIn(host.KEY_DARLING_METAL, message)
        self.assertIn(f"docs={host.DARLING_DOCS}", message)
        self.assertIn("wanted=27.2", message)
        # The doctor ran with the batch's log, so the probes' stdout/stderr land in it.
        self.assertEqual(doctor_mock.call_args.kwargs.get("log"), runner.log)

    def test_run_logs_the_wrapped_command_and_its_output(self):
        lines = []

        class Done:
            returncode = 0
            stdout = "Apple metal version 32023.404\n"
            stderr = "warning: something\n"

        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(toolchain.subprocess, "run", return_value=Done()):
            code, out = toolchain.run(["xcrun", "-sdk", "iphoneos", "metal", "--version"], {}, host=darling, log=lines.append)
        self.assertEqual(code, 0)
        self.assertIn("$ darling shell xcrun -sdk iphoneos metal --version", lines)
        self.assertIn("Apple metal version 32023.404", lines)
        self.assertIn("warning: something", lines)

    def test_the_metal_probe_logs_too(self):
        lines = []

        class Done:
            returncode = 0
            stdout = "Apple metal version 32023.404\n"
            stderr = ""

        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(toolchain.subprocess, "run", return_value=Done()):
            metal = toolchain.metal_version({}, host=darling, log=lines.append)
        self.assertEqual(metal, "Apple metal version 32023.404")
        self.assertIn("$ darling shell xcrun -sdk iphoneos metal --version", lines)

    def test_a_wrapped_builds_stderr_lands_in_its_log(self):
        class FakePopen:
            def __init__(self, args, **kwargs):
                self.args = list(args)
                self.stdout = io.StringIO("")
                self.stderr = io.StringIO("darling: prefix not initialised\n")
                self.returncode = 0

            def wait(self):
                return 0

        log = self.tmp / "logs" / "build.log"
        darling = host.by_kind("darling", explicit=True)
        with mock.patch.object(build.subprocess, "Popen", FakePopen):
            build.run(["xcrun", "metal", "--version"], self.tmp, dict(os.environ), log, host=darling)
        text = log.read_text(encoding="utf-8")
        self.assertIn("darling shell xcrun metal --version", text)  # the wrapped command
        self.assertIn("stderr: darling: prefix not initialised", text)  # its stderr, in the log

if __name__ == "__main__":
    unittest.main()
