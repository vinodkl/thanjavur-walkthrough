# Handoff: Thanjavur temple walkthrough

> **Current status:** see the Status section below and `docs/briefs/final/STATUS.md`.

Written 29 December 2026, for a new coordinator session. Read this, then `docs/PLAN.md` (decisions and build contract). For the tower, read `docs/research/tower-front.md`.

## Your role: coordinator (the user's instructions)
- "You don't do any implementation work, use subagents with Sonnet for that. You are going to be the coordinator."
- Use Antigravity sessions with the **Neon** model, opened through the **superset CLI** (same program as `paradev`), for implementation or research. Share work between them and the Sonnet subagents, in parallel, as a team.
- Ask Neon whether it can use **Hydrogen** subagents for its piece. Answer so far: it cannot choose them (its subagent tool offers only `inherit`, `flash_lite`, `flash`, `pro`). Instead, open Hydrogen sessions yourself for small, well-defined jobs. The user also asked for Hydrogen on "small defined work like well scoped search or implementation".
- "Coordinate better": give each worker its own files, review results against the photos yourself, send weak work back, and pass findings between workers.
- Plain language and short messages. Skip test suites (typecheck and looking at screenshots are fine). Free tools only; ask before anything paid. Usage limits matter. The user likes progress screenshots.
- Nothing has been committed since step 2. The user has not asked for a commit.

## Status
Steps 3 to 6 are built and live in `web/public` (29 Dec 2026), waiting for the user's review. Nothing is committed. Pictures: `docs/progress/update-8/`. Build figures and known limits: `docs/briefs/final/STATUS.md`. Test suites were not run.

## Do next
1. Let the user walk it on port 5240 and collect their comments.
2. Later ideas, not agreed: GitHub hosting, a phone version, baked light, a 1010 CE switch.

## Running sessions
(From the 3a stage; these sessions may no longer exist.)

Superset workspace `04e8f5f7-139a-41e6-a29f-df8dab5fe030` (this folder). Always pass `--local --workspace <id>`.

| Session | Terminal | Antigravity conversation |
|---|---|---|
| Neon PAVILION (working) | `14d22f2a-3c36-40c5-9948-bd9cb5cd13b0` | `db41ca6c-4318-4dc5-83c8-6f023db3ffc9` |
| Neon TOWER-STUDY (finished, can take follow-ups) | `daa4c1a8-8d71-4e9c-9793-3ada96db5b2c` | `2371981d-6558-48e9-932f-40cc15e6e20a` |

The Sonnet subagents belonged to the previous session and have finished; start new ones. The user has a message of their own waiting in the PAVILION session; leave it. A Vite server for this project runs on port 5240; it was not started by the coordinator, so leave it and use another port.

## How to run Neon and Hydrogen
```
W=04e8f5f7-139a-41e6-a29f-df8dab5fe030
# start: the brief goes in a file, the prompt just points to it
superset terminals create --local --workspace $W --cwd "$PWD" --json \
  --command "agy --model gemini-4-neon-high --add-dir <scratch> -i 'You are the X worker. Read <brief path> and do it.'"
superset panes new-tab --workspace $W --terminal <id>          # show it to the user
superset agents wait --local --workspace $W --terminal <id> --until settled --timeout 110 --json
superset terminals read --local --workspace $W --terminal <id> --max-lines 80 --json
superset terminals send --local --workspace $W --terminal <id> --text "Read <review file> and make those corrections."
```
- Models: `gemini-4-neon-high`, `gemini-4-hydrogen-medium` or `-high` (`agy models` lists all). Resume with `agy --conversation <id>`.
- Run the wait in a background loop: each wait exits 1 on timeout. "Settled" can also mean it is asking a question, so read the screen.
- `agy` runs in its auto mode with its own permission checks. Do not add `--dangerously-skip-permissions`.
- `docs/briefs/` holds the briefs used so far; copy their shape: goal, files it may write, photos to study, numbers, how to check, report length, and the `SUPERSET_WORKER_DONE` block.
- All workers share this folder, so file lists must not overlap. Only the assembly worker writes `web/public/models` and `web/public/data`; the others build with `--out` to scratch.

## New since step 2
| Path | What it is |
|---|---|
| `blender/buildings/nandi_bull.py`, `nandi_pavilion.py` | Split out of `court.py` |
| `blender/sculpt/nandi.py` -> `blender/assets/nandi.npz` | Nandi generator (about 35 s) and its baked mesh (89,198 triangles) |
| `blender/lib/surface.py` | Every material's texture and weathering; tuning constants at the top. Building modules only name a material |
| `blender/lib/geom.py` | `Mesh.poly(uv=, smooth=)` and `Mesh.indexed()` for smooth sculpture |
| `blender/tools/make_textures.py`, `blender/textures/` | Texture preparation and files (CC0 scans, plus the ceiling from Mortel's CC BY photo) |
| `blender/preview.py` | Quick lit render of any GLB (does not show the viewer's block and stain effects) |
| `web/src/credits.ts` | Credits list; add every new source here |
| `reference/downloads/step3/` | Reference photos (ignored by git). `LOOK-ONLY` files must never become textures |

Commands, from the project root:
```
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup --python-exit-code 1 --python blender/build.py                                  # full build
$B -b --factory-startup --python-exit-code 1 --python blender/build.py -- --only nandi_bull --out <dir>  # one part
$B -b --factory-startup --python blender/preview.py -- <glb> <png> camx,camy,camz tx,ty,tz [lens]
cd web && npm run dev
```

## Known limits
See `docs/briefs/final/STATUS.md`.

## Housekeeping
- Steps 1 and 2 are committed on the local branch `rough-temple`. There is no remote, so nothing is backed up off this Mac.
- Don't edit `web/public/models` or `web/public/data` by hand; the build overwrites them. Don't run `npm run fixtures`.
