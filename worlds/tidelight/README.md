# Tidelight
Serve this directory over HTTP (python3 -m http.server 8000). Open localhost:8000. No build or remote assets required.

Frozen contract: miniature/tidelightArchipelago.js exports create(THREE, opts = {}) → {group, update(dt,t), setLOD(level), dispose()}. Seconds, Y up, metres, 0 full detail, 1 hides palm clusters, 2 also hides beam and ray. Add group to a lit scene. No global state.

Flight: W/S throttle, A/D steer (or arrows), Space rise, Shift dive. Drag to look. E or tap the objective to interact nearby. 1–4 preview locations, M sound. Progress is earned, not granted by jumps. QA: ?manual exposes window.tide.advance(seconds), state(), warp(1..4). Seeded procedural geometry, -Z forward. First-person hillside walk.