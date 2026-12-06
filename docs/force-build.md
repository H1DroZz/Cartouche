# Force build (« Compiler quand même »)

Strictly opt-in: a Switch 2 game whose NUP was found damaged is **not built** by default. Asked for explicitly, it is built once with nxnative's `--allow-damaged`, which packs its damaged files as they are — the game may not run well.

- The check: [`builder/cartouche_builder/checks.py`](../builder/cartouche_builder/checks.py) reads each NUP whole in the background (`scripts/pack_nup.py --verify` of the engine) and keeps its verdict in `checks.json`. See [builder/README.md](../builder/README.md#a-nup-checked-before-its-build).
- The plan: `planner.py` leaves a damaged game out, with the reason `damaged` and its warnings in the details.
- The warnings: `force.warnings_of` reads a verdict as structured warnings, of three kinds — `files` (so many of its files are not the ones its NUP says it holds, with the counts), `container` (the NUP is cut short, or its table of contents does not match it), `unknown` (the check could not tell). `api nup-warnings <title ID>` lists them, and the app's sheet shows them before asking.
- The confirmation: the app asks first (a damaged NUP's **Build anyway**), and the queue carries a one-shot `force` flag for the games asked for (`queue.py`).
- The build: `batch.py` passes `--allow-damaged` to the engine's command line only when the flag was confirmed **and** the plan found warnings **and** the engine's build script accepts the flag; `build.py` appends it once, at the end of the command.
- The words: each warning is logged with the build (`force.line_of`), the flag line says it went to nxnative (`force.flag_line`), and the batch's report lists both (`force.report_lines`, `report.py`).

## One-shot

The flag is consumed by the one build attempt it was confirmed for, success or failure, and never reaches another batch: due again, the damaged NUP is left out until the force is asked for again. A NUP never checked, or checked sound, is built as it always was, and never given `--allow-damaged` without a force confirmed on warnings.

## The words

The texts are keys in the string catalogs, in the four languages: `force.warning_files`, `force.warning_container`, `force.warning_unknown`, `force.flag` in [`builder/cartouche_builder/Engine.xcstrings`](../builder/cartouche_builder/Engine.xcstrings) (the Python), and the app's `force.*` keys in [`builder/mac/Resources/Mac.xcstrings`](../builder/mac/Resources/Mac.xcstrings) (the Swift picker and NUP card).
