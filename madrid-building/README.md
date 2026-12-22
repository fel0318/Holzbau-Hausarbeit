# Mirador de Alcalá

An interactive, fictional apartment building on the Plaza de la Independencia in Madrid. `site/` is the page, `build/` holds the generators for everything it shows.

## Build

Python 3.13 with `bpy`, `numpy`, `scipy`, `Pillow`, `fast_simplification`; Node with `three`, `@gltf-transform/core|extensions|functions`, `meshoptimizer`. Run from `build/`.

1. `textures.py <tex> a|b|c|d|e` paints the tiling textures.
2. `people.py <city>` bakes the walking pedestrians.
3. `city.py <city>` writes the city (`strips 0..3 <tex>` renders the distant façades).
4. `bake.py <s1|p0|p1|ra|rb|p7|p8> <out> <quality>` builds one floor and bakes its light with Cycles. 0.25 was used for the published version.
5. `node compress.mjs in.glb out.glb` for each GLB.
6. `cams.py <assets> [floor…]` picks the starting viewpoint in every room.

The page expects the results in `site/assets/` (`*.glb`, `*.json`, `*_d.webp`, `*_l.webp`) and `site/assets/tex/`. They are generated, so they are not in the repository.

`build/assets/` (or `$ASSETS`) must hold the third-party source models: the Khronos glTF Sample Assets named in the help panel and the MakeHuman base mesh with its targets and skeleton. They are not in the repository.

Third-party models used by the generators are credited in the page's help panel.
