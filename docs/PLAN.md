# Thanjavur Brihadeeswarar walkthrough

Browser walkthrough (trackpad only) of the temple as it stands today. Blender builds it, Three.js shows it.

**Status (29 Dec 2026):** steps 3 to 6 are built and live, waiting for the user's review. Known limits are in `docs/briefs/final/STATUS.md`.

## User decisions
- Browser viewer. Private, runs locally. Free tools only; ask before any paid service.
- Era: today. Keep later additions on separate layers so a 1010 CE toggle can be added later.
- Interior: everything, including walking up to the lingam. As accurate as public sources allow; inferred parts labelled "approximate".
- Sculptures: effort by importance; AI-assisted pieces labelled as interpretations.
- Only bundle media whose licence allows reuse; record attribution.
- Early-morning light, English text, no narration at first.
- Coordination: the main session (Opus) only coordinates. Sonnet subagents and Antigravity Neon sessions (opened with the superset CLI) do the research and building, in parallel; Hydrogen for small defined jobs. See `docs/HANDOFF.md`.

## Phases
| Step | Status |
|---|---|
| 1. Research | Done: geometry, history, 40 highlights, media, materials, surroundings |
| 2. Full-size greybox, whole route walkable | Done. User: "looks good overall"; asked for faster, adjustable walking (done) |
| 3. One finished area: Nandi + front of tower, with real textures and the trees, lawn and paving around them | Built and live (3a and 3b approved by the user; 3c waiting for review) |
| 4. Exterior: gates, tower, shrines, cloister, canal, trees | Built and live, waiting for review |
| 5. Interior: halls, sanctum, painted passage, dance gallery | Built and live, waiting for review |
| 6. Finish: guided tour, sound, performance, credits | Built and live, waiting for review. Sound not yet listened to |
| Later: 1010 CE toggle | Not started; objects carry `era` tags for it |

## Contract (all parts must follow)
- Units: metres. Blender axes: +X = East, +Y = North, +Z = up. Origin = centre of main vimana at courtyard ground level.
- glTF export is Y-up, so in Three.js: East = +X, North = -Z, up = +Y. The temple faces East; the visitor enters from the East walking West (-X).
- `web/public/models/temple.glb`: visible geometry. `web/public/models/collision.glb`: simplified collision only; stairs are ramps; never rendered.
- Every visible object has custom properties (exported as glTF extras -> `userData`): `era` = chola | pandya | nayaka | maratha | modern | unknown, `part` = kebab-case building id, `confidence` = measured | derived | approximate.
- `web/public/data/tour.json` (positions in BLENDER coordinates [x,y,z], viewer converts to [x,z,-y]):
  { "spawn": {"position":[x,y,z],"lookAt":[x,y,z]},
    "stops": [{"id","title","position":[feet position],"lookAt":[..],"order":n}],
    "highlights": [{"id","title","position":[marker position],"stopId","summary","body","status":"documented|debated|legend","confidence":"measured|derived|approximate","sources":[{"title","url"}]}],
    "map": {"bounds":{"minX","maxX","minY","maxY"},"footprints":[{"id","label","polygon":[[x,y],...]}]} }
- Dimensions live in `blender/dimensions.json`; scripts read them, never hard-code a sourced figure.

## Viewer limits the model must respect
- The visitor needs openings at least 1.72 m high and 0.56 m wide. Where the real opening is smaller, keep the visible model true and enlarge only the collision opening.
- `spawn.position` and stop positions are where the feet go.
- Marker occlusion is tested against `collision.glb`, so anything that should hide a marker needs collision geometry.
- The guided tour walks straight lines between stops and fades when blocked.

## Contract additions
- `highlights[].range` (optional, metres, default 18): how far away the marker is visible and clickable.
- Invisible site-boundary meshes in `collision.glb` carry `role: "bounds"` in their extras. They block the visitor but never hide markers or accept stroll clicks.
- tour.json highlights = `docs/research/highlights.json` text + `blender/highlight_positions.json` position, confidence and optional range, joined by id. The build fails on a missing or extra id.

## User additions (29 Dec 2026): start after the step 2 review
- **Real textures on all buildings:** authentic materials for this temple, not generic stone. Use openly licensed photos of the temple where the licence allows changes, and CC0 scans otherwise. Vary by building: weathered granite, stucco and brick upper gateway tiers, brick paving, Nandi, cloister plaster, fort wall, gilded finial. Real colours and sources are in `docs/research/materials.md`, which overrides earlier colour assumptions. Include weathering, soot, oil and water stains, and inscriptions on the base.
- **Natural surroundings matching the real site:** water, trees, lawns, garden and ground, placed from map data and photos. Species and positions must be evidence-based or tagged `approximate`.
- Step 3's sample area includes both: finished textures on Nandi and the front of the tower, plus the trees, lawn and paving seen from there.
- Budget: hold 60 fps on the user's M5 at full resolution. Compress textures (KTX2), instance the trees, and use simpler distant versions.

## Testing (user decision, 29 Dec 2026)
- Skip tests for now: this is for personal use. Don't write or run test suites unless the user asks. This replaces the test criteria in GREYBOX.md.
