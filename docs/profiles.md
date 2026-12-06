# Performance profiles

A **profile** tunes how a game is built, per game: a layer over nxnative's own game profiles (`dm/games/<title ID>/game.tsv` in its checkout), for the best performance in the games a profile names.

- The table: [`catalog/profiles.json`](../catalog/profiles.json), title ID → profile id, schema [`catalog/schema/profiles.schema.json`](../catalog/schema/profiles.schema.json), checked by [`catalog/tools/profiles_catalog.py`](../catalog/tools/profiles_catalog.py) (which also refuses a game's profile the register does not list) and by the publish guard on every run of main.
- The overlays: [`catalog/profiles/<profile id>/<title ID>/game.tsv`](../catalog/profiles) (and optionally `patches.py`), laid out in [`catalog/profiles/README.md`](../catalog/profiles/README.md).
- The app: `api profiles` lists the register, `api profiles <title ID>` answers one game, `api profiles --set <title ID> <profile id>` keeps a choice in `catalog/profiles.json`; the Mac app's picker (`mac/Sources/CartoucheBuilder/ProfilePickerView.swift`) and each game's sheet show it.

## How a build gets its profile

nxnative's build script reads extra profile folders from the environment: `DM_GAMES_DIR`, a list of folders separated by the path separator, each holding `<title ID>/game.tsv`, and `DM_GAMES_FIRST=1` to search them **before** the repository's own `dm/games/` (`dm/games/game.py: find_dir`). `profiles.build_env` composes them for a game (`batch.py` passes the result as the build's environment):

- `DM_GAMES_DIR` gets the profile's overlay folder first, then any folder the environment already had;
- `DM_GAMES_FIRST` is set to `1` when the overlay applies.

The default profile, `"nxnative"`, is **no overlay at all**: `overlay_dirs` is empty, `build_env` changes no environment, and the game is built from nxnative's own profile, exactly as before this layer existed. Without `catalog/profiles.json`, `resolve_for` answers `"nxnative"` for every game. `modcode.py` pops `DM_GAMES_DIR` before running the rewriter on a mod: the overlay reaches the build, not a mod's preparation.

## The risks of a mismatch

The lookup takes the **first folder that has the game's `game.tsv`, whole — keys are not merged**. So:

- an overlay `game.tsv` **replaces nxnative's whole profile for that game**: it must be complete — identity, versions, files, memory, graphics and shader split — with the performance keys changed. A partial one builds the game with nxnative's keys missing, which nxnative refuses or builds wrong;
- an overlay folder without the game's `game.tsv` changes nothing for that game: nxnative falls back to its own profile (`profiles.overlay_applies` says so, and `api profiles <title ID>` notes it).

`profiles.describe` also carries the warning of a table entry left out because its profile is not in the register: the game is built with the default profile, never silently.

## How to add a profile

1. A folder `catalog/profiles/<id>/` with each game's complete `game.tsv` under its title ID (copy nxnative's own at the pinned commit and change the performance keys), and an entry `{"id": ..., "label": ...}` in the `profiles` register of `catalog/profiles.json`.
2. Optionally, `{"titleId": ..., "profile": ...}` entries to send games to it, or let the player choose in the app's picker. Run `catalog/tools/profiles_catalog.py` on the file to check it.

The contract of the functions the rest of the builder calls (`profiles.py`): `load_table`/`ProfileTable`/`resolve_for` (a game's profile id), `list_profiles`/`describe` (`api profiles`), `overlay_dirs`/`overlay_applies`, `build_env`, `set_game`/`save_table` (the `--set` choice).
