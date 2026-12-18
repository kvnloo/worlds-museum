# The Archive of Worlds

Run `python3 -m http.server 8080 --bind 127.0.0.1` from this directory. Open localhost:8080 in a WebGL2 browser. No build or CDN required. The vendor folder contains Three.js r185 and two helpers under the included MIT license.

Drag to turn, tap open floor to walk, or move with WASD / arrows. Select an exhibit to focus; Escape closes the plaque. Tour starts from the entrance. Sound is opt-in. All props, ambient audio and surfaces are generated locally. No private recipe or book contents are used.

One unit is one meter. North is −Z. The 36 m rotunda opens to aisles centered at X = ±24. Slots run north in alternating pairs in Worlds and singly in Inventions. `data/exhibits.json` controls labels, destinations, order and preview status. To integrate Tidelight, install `worlds/tidelight/miniature/tidelightArchipelago.js` exporting `create(THREE, opts)` with `{group, update(dt,t), setLOD(level), dispose()}`. Set its manifest status to live and target URL to `./worlds/tidelight/` in the same release. Preview mode uses only the original beacon model.

`?qa` disables the live clock and exposes `qa.shot(index, angleRadians)`, `qa.tick(seconds)` and `qa.stats()` for repeatable captures. The production route does not expose the harness. Keep `.dream-loop` out of any deployment.