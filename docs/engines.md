# Build engines

What builds a game on the player's Mac: an **engine**, an upstream of nxnative. The default is nxnative itself; another engine is a fork of nxnative with its own repository, checked out beside the builder's folder, with its own build folders and outputs, so its builds never mix with nxnative's.

- The registry: [`builder/cartouche_builder/engines.py`](../builder/cartouche_builder/engines.py), `ENGINES`, one `EngineSpec` per engine.
- The catalog's table: [`catalog/engines.json`](../catalog/engines.json), title ID → engine id, schema [`catalog/schema/engines.schema.json`](../catalog/schema/engines.schema.json), checked by [`catalog/tools/engines_catalog.py`](../catalog/tools/engines_catalog.py) and by the publish guard on every run of main ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)).
- The settings: the `engine` field of the builder's `config.json`, `"auto"` or an engine's id, and per game through `cartouche-builder api config`.
- The app: `api engines` lists the registry, the engine picker in the Mac app (`mac/Sources/CartoucheBuilder/EnginePickerView.swift`) follows it, and each game's sheet shows the engine that built it.

## Which engine builds a game

`engines.resolve_for(title_id, config, table)`, in this order:

1. the `engine` setting, when it names an engine (not `"auto"`);
2. the game's entry in `catalog/engines.json`;
3. the table's `default`;
4. the default engine, `nxnative`.

With the setting `"auto"` and no table entry, the default engine builds the game, exactly as before engines existed. An entry or a default naming an engine the registry does not know falls back to the default engine with a warning in the log (`engines.unknown_engine_entry`), never silently. The table is read leniently (`EngineTable.from_json`): a file or an entry that does not parse is left out with a warning, never an error.

The catalog file never names a repository: an engine id names an entry of the registry, and the repositories stay there — the schemas have no URL field, and the publish guard refuses one in catalog files.

## How a build uses the engine

`batch.py` resolves the game's engine from the plan (`planner.Entry.engine`):

- **Checkout.** The default engine's checkout is the builder's own (`paths.engine`, `engine.py`). Another engine's goes under `upstreams/<id>/` beside the builder's folder (`engines.upstream_dir`); when its build script is not there, the build falls back to nxnative and the batch's log says so.
- **Build folder.** `"<title ID><work_dir_suffix>_build"` (`""` for the default engine, whose folders stay `"<title ID>_build"`).
- **Outputs.** `output_suffix` is appended to the Mac app's name before the extension.
- **Command.** `build.py` appends the engine's `build_extra_args` to the shared command line, after `--allow-damaged` when a build was forced (see [force-build.md](force-build.md)).
- **Platforms.** `supports_platform(engine_id, "mac")`: an iOS-only engine (kid-with-sword) has its game's Mac app built by nxnative, with a line in the batch's log.
- **NUP checks.** `supports_validate`: whether the engine can check a NUP whole before building it (`checks.py`).

## How to add an engine

1. One entry in `ENGINES` in `engines.py`: its `id` (as the table and the settings name it), `label` (the picker and badges show it), `upstream_url` and `branch`, and optionally `platforms`, `work_dir_suffix`, `output_suffix`, `build_extra_args`, `supports_validate`. Nothing else: the API, the settings, the catalog's schema and the app's picker all follow the registry.
2. Optionally, entries in `catalog/engines.json` (or the `engine` setting) to send games to it. Run `catalog/tools/engines_catalog.py` on the file to check it; the guard's tests validate it against the schema.

The contract of the functions the rest of the builder calls: `resolve` (an `EngineSpec`, `UnknownEngine` naming the known ids), `list_engines` (`api engines`), `load_table`/`EngineTable`/`for_title_id`/`resolve_for`, `build_extra_args`, `supports_validate`, `supports_platform`, `work_dir_suffix`, `output_suffix`, `upstream_dir`.

kid-with-sword is registered this way: a remake of nxnative whose builds target iOS only, with `kidwithsword` build folders and `Kid with Sword` outputs; `catalog/engines.json` sends one game to it.
