# Temple walkthrough viewer

A first-person walk through the temple in the browser. The contract for assets is in `../docs/PLAN.md`.

## Run

```sh
npm install
npm run fixtures   # placeholder model and tour (skip once the real files are in public/)
npm run dev        # open the printed http://127.0.0.1 address
```

| Script | Does |
| --- | --- |
| `npm run dev` | dev server, with `window.__walk` |
| `npm run build` | typecheck and build to `dist/` |
| `npm run typecheck` | TypeScript only |
| `npm test` | unit tests (coordinates, tour.json, click/drag, movement) |
| `npm run test:e2e` | all headless Chromium tests on the GPU; screenshots in `tests/screenshots/` |
| `npm run test:e2e:functional` | behaviour tests only, three in parallel |
| `npm run test:e2e:framerate` | frame-rate measurements only, one at a time |
| `npm run fixtures` | writes placeholders into `public/`; will not overwrite real files (`-- --force` to override) |

First time only, for the browser test: `npx playwright install chromium`.
`test:e2e` runs the frame-rate tests after the behaviour tests, and skips them if one of those fails.
The frame-rate tests print their numbers and check for console errors; they set no minimum.
Run them with nothing else heavy on the machine, and do not run two browser suites at once (they share a port).
The browser test builds its own fixtures in `tests/.fixtures/`, so it works whatever is in `public/`.

## Controls

| Trackpad | |
| --- | --- |
| click and drag | look around |
| two fingers up / down | walk forward / back (with macOS natural scrolling; otherwise tick "Invert scroll") |
| two fingers sideways | turn |
| click the ground | stroll there |
| pinch | zoom the field of view |
| glowing dot | open its notes (Escape closes) |
| speed control (&minus; 2x +) | walk slower or faster, 0.5x to 5x |
| Credits button | sources and licences (Escape closes) |

Keyboard, optional: W/S or up/down walk, A/D step sideways, left/right arrows turn, Shift walks faster,
`[` and `]` change the walking speed.
Speed is a multiple of the original pace (default 2x), also on a slider in Settings. It applies to swipes,
keys, click-to-stroll and the tour glide, and is remembered.
Tab reaches markers, map stops and buttons.

## Assets

The viewer reads only `public/models/temple.glb`, `public/models/collision.glb` and `public/data/tour.json`.
Replace them and reload. Meshopt and KTX2 compressed GLBs are accepted.

What the modeller needs to know about `collision.glb`:

- The visitor is 1.72 m tall (eye 1.65 m) and 0.56 m wide. Lower or narrower openings block them.
- Steps up to 0.35 m are climbed; slopes up to 50 degrees are walkable. Model stairs as ramps.
- It also decides where markers are hidden and how the view is lit: roofed and walled in is an interior,
  roofed but open to the sides (the Nandi pavilion) is shade, anything else is open air.
- A highlight marker should be on or just outside a surface, not more than 0.3 m inside it.
- Invisible site-boundary meshes need the custom property `role` = `bounds`. They still block the visitor,
  but never hide a marker, count as a roof or take a stroll click.

A highlight may set `range` (metres, above 0 and up to 400, default 18): how far away its marker is
visible and clickable. Markers beyond 18 m are drawn smaller.
- `spawn.position` and stop positions are feet positions.

The guided tour walks in a straight line when that works and fades across when it does not.

## Layout

```
index.html           page and overlay markup
src/main.ts          wiring, tour, frame loop
src/loaders.ts       the three asset paths, error messages
src/tourData.ts      tour.json types, validation, safe links
src/coords.ts        Blender <-> three.js
src/collision.ts     BVH, capsule body, straight-walk planning
src/walker.ts        look, swipe, stroll, tour movement, speeds
src/credits.ts       credit entries and the Credits panel
src/motion.ts        swipe inertia
src/input.ts         trackpad and keyboard events
src/clickDrag.ts     click versus drag
src/environment.ts   sun, sky, shadows, fog, exposure
src/markers.ts, panel.ts, minimap.ts, settings.ts, style.css
src/dev.ts           window.__walk (dev server only)
scripts/make-fixtures.ts
tests/unit, tests/e2e
```

`window.__walk` uses three.js coordinates: `position`, `teleport(stopId)`, `setPose(x, y, z, headingDegrees)`,
`simulateWheel(dx, dy, { ctrlKey })`, `moveTo(x, y, z)`, `moving`.
