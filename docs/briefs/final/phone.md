# Phones and GitHub Pages: shared rules and owners

Goal: the walkthrough opens from a GitHub Pages address on a laptop and on a phone, and a phone visitor can walk, look, tap story dots and run the tour. The laptop version must look and behave exactly as before.

Rules for everyone: edit only your own files; re-read a file right before editing it. No commits, no pushes, no test suites (typecheck, production build and looking at screenshots are fine). Do not edit the temple itself (blender/). Do not write web/public/models/temple.glb, collision.glb or web/public/data. Free tools only, nothing new installed without asking the coordinator. Stop your servers when done. Look at your own screenshots before reporting. Say plainly what was not checked: an emulated phone is not a real phone.

## HOSTING
Files: `web/vite.config.ts`, `.github/workflows/pages.yml`, root `README.md`.
- The site is served from a sub-folder, `/<repository>/`. Use a relative base so that it works there and locally. Check that index.html, scripts, styles, `inscription.jpg`, models and tour.json all load from a sub-folder.
- Workflow: on push to `main` that touches `web/**` or the workflow, and by hand; `npm ci` and `npm run build` in `web/`, then the official Pages actions. Least permissions, pinned major versions, no secrets.
- README: what it is, a link placeholder, how to run it locally, how to walk (trackpad and phone), sources and photo credits (from `web/src/credits.ts`), and that it is a likeness, not a survey. Plain words, short.

## CONTROLS
Files: `web/src/input.ts`, `main.ts`, `hint.ts`, `settings.ts`, `style.css`, `web/index.html`, new `web/src/touch.ts`.
- Left thumb: a joystick (appears only on touch devices) that walks at a speed that follows how far it is pushed. Right side or anywhere else: drag to look. Both at once must work, so track each finger by pointerId. A tap still opens a dot. Two-finger pinch may zoom as the trackpad pinch does.
- Laptop trackpad, mouse and keyboard stay unchanged. A laptop with a touch screen shows the joystick only after its first touch.
- Layout for 360x640, 390x844, 844x390 (sideways) and 768x1024: targets at least 44 px, safe-area insets for notches, nothing overlapping the joystick, small map, story and credits panels as bottom sheets that scroll. Use `dvh`, not `vh`.
- The first-visit hint shows touch wording on touch devices.
- Sound must start on the first tap on iOS. Handle going to the background and back.
- A lost graphics context must show a short message with a reload button, not a frozen picture.

## LIGHT
Files: `web/src/environment.ts`, `web/src/loaders.ts`, new `web/src/quality.ts`, `web/scripts/compress.mjs`, and the new file `web/public/models/temple-light.glb` only.
- `quality.ts` picks `full` or `light` once at start: light for phones and tablets (coarse pointer without hover, or low `deviceMemory`), full otherwise; `?quality=full|light` overrides. `loaders.ts` and `environment.ts` import it themselves, so that `main.ts` needs no change.
- Light: `temple-light.glb` made from the same model by the compress script. Target about 12 MB or less and at most half the graphics memory: smaller textures (the paintings and inscriptions keep most of their detail), simplified far or tiny ornament if it does not look broken, fewer background trees, a 1024 to 2048 shadow map, pixel ratio capped near 1.5, fewer live lamps if needed. Same collision, tour and dots.
- Full quality must be byte-for-byte the same model and look the same.
- Report file size, estimated texture and geometry memory for both, triangles, draw calls, and side-by-side pictures at gate, courtyard, hall, sanctum, painted passage, gallery and cloister at 390x844.
