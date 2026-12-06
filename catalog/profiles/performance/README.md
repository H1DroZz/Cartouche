# Performance

The `performance` profile: the games it names are built with the profile in
their folder here instead of nxnative's own, aiming at the highest stable
frame rate — `fps_target` raised where the engine's frame limiter is found, the
memory pools sized to what the game measured, the graphics keys left as
nxnative registered them unless a change was measured. See
`catalog/profiles/README.md` for the layout and
`010040801A4C8000/game.tsv` for a documented example.

A game is in this profile only where `catalog/profiles.json` lists it; every
other game is built with nxnative's own profile (the default, `nxnative`).
