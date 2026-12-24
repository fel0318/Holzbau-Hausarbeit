# Mirador de Alcalá

An interactive, fictional apartment building on the Plaza de la Independencia in Madrid. `site/` is the page, `build/` holds the generators for everything it shows.

## Build

Python 3.13 with `bpy`, `numpy`, `scipy`, `Pillow`, `fast_simplification`; Node with `three`, `@gltf-transform/core|extensions|functions`, `meshoptimizer`. Run from `build/`.

Before the steps below, fetch the photographed sources from Poly Haven (CC0): `scans.py <cache> <tex>` (materials, model textures), `sky.py <cache> <tex>` (three skies), `twigs.py <cache> <tex>` (leaf atlas), `models.py <cache> models.npz` (decimated furniture). `bake.py` and `city.py` read `$MODELS`, `$TEX` and `$SKY` (`<cache>/sky_day.npy`).

1. `textures.py <tex> a|b|c|d|e` paints the tiling textures.
2. `people.py <city>` bakes the walking pedestrians.
3. `softs.py softs.npz` runs a cloth simulation for pillows, cushions, duvets and throws (`$SOFTS`, read by `furn.py`).
4. `gate_scans.py` reduces three Poly Haven scans (lion_head, gothic_statue, kite_shield) for the ornaments of the Puerta de Alcalá (`$GATE`; it expects one folder per model with its 1k glTF). `gate.py shade <city>/gate_lit.npz` builds the gate and bakes its sky light. `gate.py <dir> <view…>` renders a preview.
5. The real neighbourhood comes from Overture Maps (release 2026-12-16.0, which contains OpenStreetMap data, ODbL). Needs `pyarrow`, `shapely`, `pyproj`. In an empty folder run `fetch.py buildings building -3.752,40.374,-3.625,40.486`, then `buildings building_part`, `base land_use`, `base water` with the same box and `transportation segment -3.706,40.408,-3.668,40.433`. `realcity.py <folder> real.pkl` turns that into blocks, heights, streets, parks, trees and parking spaces around the plaza (`$REAL`). The map is bent by a few degrees so that its streets meet the straight axes of the scene; beyond 3.3 km distances are compressed.
   `city.py <city> strips 0..5 <tex>` renders the six façade styles as textures for the houses further away, `patio.py <tex>` makes the courtyard walls from them.
   `city.py <city>` writes the city. It reads `$REAL`, `$MODELS`, `$GATE` and `<city>/gate_lit.npz` (or `$GATE_LIT`). The cars come from `carbody.py`: five bodies, three levels of detail each.
6. `bake.py <s1|p0|p1|ra|rb|p7|p8> <out> <quality>` builds one floor and bakes its light with Cycles. 0.26 to 0.4 was used for the published version.
7. `node compress.mjs in.glb out.glb` for each GLB.
8. Phone files: `node mobile.mjs assets/x.glb assets/m/x.glb` for each GLB, then `python mobile_tex.py assets assets/m`. Phones and small tablets load these (`SMALL` in `site/js/data.js`; `?lite=1` or `?lite=0` forces it). The sizes in `FILES` in `main.js` drive the loading bar.
8. `cams.py <assets> [floor…]` picks the starting viewpoint in every room.

The page expects the results in `site/assets/` (`*.glb`, `*.json`, `*_d.webp`, `*_l.webp`) and `site/assets/tex/`. They are generated, so they are not in the repository.

`build/assets/` (or `$ASSETS`) must hold the third-party source models: the Khronos glTF Sample Assets named in the help panel and the MakeHuman base mesh with its targets and skeleton. They are not in the repository.

Third-party models and the map data used by the generators are credited in the page's help panel.

## Technical view

`site/js/frame.js` is a 2D frame solver (direct stiffness method), `site/js/walls.js` holds the four wall models with their loads, `site/js/checks.js` derives everything that is shown as a number (load take-down, Eurocode 3 checks per beam, bolted joints, base plates, sway, uplift, steel weight and hand calculations), `site/js/tech.js` draws the steel and the forces, and `site/js/sheet.js` is the side panel with the four tabs, the beam sheets and the guided explanation. `node test/frame.test.mjs [truss|core|cant|earth]` checks the solver against closed-form solutions and the equilibrium of every wall, and prints the member forces. It also compares the hand calculations with the solver and checks that a removed or changed beam still leaves the wall in balance.

## Traffic and people

`site/js/traffic.js` holds the vehicles without any drawing: lanes, following distance, giving way at the roundabout, traffic lights with a clearance phase. `site/js/city.js` draws them, the pedestrians and the grass around the visitor. `node test/traffic.test.mjs` drives three random days of 20 minutes each and fails when cars overlap, stand for too long or the city slows down.

`test/gate_closed.py` looks at the gate from thousands of directions and fails when a ray meets the back of a face, which is how an open spot shows.
