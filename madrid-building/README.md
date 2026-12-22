# Mirador de Alcalá

An interactive, fictional apartment building on the Plaza de la Independencia in Madrid. `site/` is the page, `build/` holds the generators for everything it shows.

## Build

Python 3.13 with `bpy`, `numpy`, `scipy`, `Pillow`, `fast_simplification`; Node with `three`, `@gltf-transform/core|extensions|functions`, `meshoptimizer`. Run from `build/`.

Before the steps below, fetch the photographed sources from Poly Haven (CC0): `scans.py <cache> <tex>` (materials, model textures), `sky.py <cache> <tex>` (three skies), `twigs.py <cache> <tex>` (leaf atlas), `models.py <cache> models.npz` (decimated furniture). `bake.py` and `city.py` read `$MODELS`, `$TEX` and `$SKY` (`<cache>/sky_day.npy`).

1. `textures.py <tex> a|b|c|d|e` paints the tiling textures.
2. `people.py <city>` bakes the walking pedestrians.
3. `city.py <city>` writes the city (`strips 0..3 <tex>` renders the distant façades).
4. `bake.py <s1|p0|p1|ra|rb|p7|p8> <out> <quality>` builds one floor and bakes its light with Cycles. 0.18 was used for the published version.
5. `node compress.mjs in.glb out.glb` for each GLB.
6. `cams.py <assets> [floor…]` picks the starting viewpoint in every room.

The page expects the results in `site/assets/` (`*.glb`, `*.json`, `*_d.webp`, `*_l.webp`) and `site/assets/tex/`. They are generated, so they are not in the repository.

`build/assets/` (or `$ASSETS`) must hold the third-party source models: the Khronos glTF Sample Assets named in the help panel and the MakeHuman base mesh with its targets and skeleton. They are not in the repository.

Third-party models used by the generators are credited in the page's help panel.

## Technical view

`site/js/frame.js` is a 2D frame solver (direct stiffness method), `site/js/walls.js` holds the four wall models with their loads, `site/js/checks.js` derives everything that is shown as a number (load take-down, Eurocode 3 checks per beam, bolted joints, base plates, sway, uplift, steel weight and hand calculations), `site/js/tech.js` draws the steel and the forces, and `site/js/sheet.js` is the side panel with the four tabs, the beam sheets and the guided explanation. `node test/frame.test.mjs [truss|core|cant|earth]` checks the solver against closed-form solutions and the equilibrium of every wall, and prints the member forces. It also compares the hand calculations with the solver and checks that a removed or changed beam still leaves the wall in balance.
