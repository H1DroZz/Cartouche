# Performance profiles

One folder per profile: `catalog/profiles/<profile id>/`. A profile is an
**overlay** of nxnative's own game profiles, for the best performance in the
games it names.

nxnative's build script reads extra profile folders from the environment:
`DM_GAMES_DIR`, a list of folders separated by the path separator, each holding
`<title ID>/game.tsv` (and optionally `patches.py`), and `DM_GAMES_FIRST=1`
searches them **before** the repository's own `dm/games/` (nxnative's
`dm/games/game.py: find_dir`; `scripts/build_ipa_from_nsp.py` composes the two
variables for its provisional profiles and also loads every `*/patches.py` of
`DM_GAMES_DIR`). The builder composes them for a game from its profile
(`cartouche_builder/profiles.py: build_env`), so:

- an overlay folder that holds a game's `game.tsv` **replaces nxnative's whole
  profile for that game** — the lookup takes the first folder that has it, it
  does not merge keys. An overlay `game.tsv` must therefore be complete:
  identity, versions, files, memory, graphics and shader split, with the
  performance keys changed.
- an overlay folder without the game's `game.tsv` changes nothing for that
  game: nxnative falls back to its own profile.

`catalog/profiles.json` (schema: `../schema/profiles.schema.json`, checked by
`../tools/profiles_catalog.py`) says which profile builds which game. A game
with no entry is built with the default profile, `nxnative`, which is **no
overlay at all**: the game is built from nxnative's own profile, exactly as
before this layer existed.

## Layout

```
catalog/profiles/<profile id>/README.md              what the profile is for
catalog/profiles/<profile id>/<title ID>/game.tsv    the game's profile, overlaying nxnative's
catalog/profiles/<profile id>/<title ID>/patches.py  optional: the rewriter's patches of the game's builds
```

## Which keys aim at performance

`game.tsv` is nxnative's own format: one `key<TAB>value` row each, comments on
their own lines (`dm/games/README.md` in nxnative's checkout). The keys that
change how fast the game runs:

- `fps_target`: the frame rate the host writes into the engine's own frame
  limiter (nxnative's `dm/host/hle_fpslock.c`), with the present cap at the
  same rate; `DM_FPS_TARGET` overrides it at run time, 0 leaves the game's own
  limit. See `catalog/profiles/performance/010040801A4C8000/game.tsv`.
- `present_interval`: how presents follow the display (`display`), or how many
  vsyncs a frame is held for.
- `pso_mtl4` / `pso_gpu`: the Metal 4 pipeline path and the GPU architectures
  its archives are made for (`pso/applegpu_<GPU>.mtl4a` in the IPA).
- Memory: `sys_resource`, `mem_reserve`, `mem_alias`, `mem_stack`, `app_pool`,
  `stdalloc_cap` — the NPDM's system resource and the pools the game's heap
  draws from.
- `depth_mode`, `shader_groups` and the other graphics and shader-split keys:
  what the split builds for the game.

Nothing here says where to get a game: an overlay holds nxnative profile
constants only.
