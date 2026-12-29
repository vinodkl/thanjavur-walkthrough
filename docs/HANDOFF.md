# Handoff: Thanjavur temple walkthrough

Written 29 December 2026. Read this, then `docs/PLAN.md` (decisions and the build contract).

## Where things stand
Steps 1 (research) and 2 (rough full-size temple) are built. The user can walk from the outer gate to the lingam, through both passages, and round the tower and shrines, with 40 clickable stories.

**The user has not yet given feedback on step 2.** Ask for it (scale, route, trackpad feel, places they got stuck), or get a clear "go", before starting step 3.

## Run it
```
cd ~/ai-dev/thanjavur-walkthrough/web && npm run dev      # open the printed address
```
Rebuild the temple from the project root (about 2 seconds), then refresh the page:
```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python blender/build.py
```

## How the user wants to work
- Beginner in Blender; senior software engineer. Explain in plain language.
- **Skip tests** (personal use). Don't write or run test suites unless asked.
- Opus for planning and research; Sonnet subagents for building.
- Usage limits matter to them: work in small pieces they can stop after.
- They like progress screenshots. Free tools only; ask before anything paid.
- Stop for their review after step 3.

## Next: step 3, in three pieces
Show screenshots after each piece.

**3a. Nandi and its pavilion**
- Model a recognisable seated bull to replace the blocks: 5.94 m long, 3.66 m high, 2.59 m wide, facing west, with collar, bells and hump. This is the first real test of sculpture quality. Label it an interpretation.
- Nandi is dark grey with a soft sheen (`#454441`, roughness 0.35-0.55), not black.
- Pavilion: granite beams and pillars, and the painted blue ceiling from Mortel's photo.

**3b. Front of the tower**
- East and south faces: base mouldings, pilasters, niches with figures, tiers, dome and finial.
- Block-by-block colour variation matters more than grain. Add dark staining under ledges.
- Do not repeat the inscription photo as if it were the real text of every wall.

**3c. What you see around them**
- Brick courtyard, granite path, patchy lawn, the neem by the Amman shrine, the old vanni tree leaning on masonry pillars, and the palm row above the south cloister.

**Technical work step 3 needs:** UVs, texture loading in the Blender build and GLB export, KTX2 compression, instanced trees with simpler distant versions, and a credits panel. The viewer has a KTX2 loader wired up, but it has never been tried with a textured model.

## Colour correction
The temple is **warm brown**, not grey. `granite` is currently `#a39c92` and `granite-dark` is `#6b6660`; both are too grey. Use the "Suggested base" column in `docs/research/materials.md` (vimana walls `#8f735f`, tiers `#9a7a5c`). The viewer's lighting was tuned with the grey values, so recheck it afterwards. The cloister is stained cream plaster and the fort wall is dark red-brown, probably laterite.

## Surroundings
- The water beside the temple is the **Grand Anaicut Canal**, not a river. It is seasonal; the default is to show it full, with the water level as one setting.
- The model currently has water where the real site has none: the **east moat is a dry, scrubby ditch**. The west moat is mostly covered by plants.
- Positions are in `docs/research/surroundings.json` (68 trees, many approximate).

## Files
| Path | What it is |
|---|---|
| `blender/dimensions.json` | Every measurement, with source and confidence |
| `blender/buildings/*.py` | One script per building; replace one at a time |
| `blender/lib/` | Shared shapes, tagging, export, tour merge |
| `blender/tour_base.json` | Spawn point and 15 stops |
| `blender/highlight_positions.json` | Marker positions; joined by id with `docs/research/highlights.json` |
| `web/src/` | Viewer; lighting is in `environment.ts` |
| `docs/research/` | Geometry, history, highlights, media, materials, surroundings |
| `docs/progress/` | Screenshots so far |

Don't edit `web/public/models` or `web/public/data`: the build overwrites them. Don't run `npm run fixtures`; those are test placeholders.

## Known limits
- **Tower height is uncertain:** 63.4 m is used; it could be nearer 60 m. It is one setting.
- **Inferred:** the stair to the dance gallery, and the sanctum being open to the hollow tower.
- **Approximate:** 28 of the 40 marker positions, and the Varahi shrine's position (about 15 m).
- **Tight spots:** the gallery stair is 0.75 m wide; the lower passage narrows beside its sculptures. The Nandi pavilion can't be climbed.
- **Nandi stop:** the bull is seen nearly head-on, so its body is mostly hidden.
- **Last checks:** the full-route browser run passed (24 of 24) before the final Nandi viewpoint change. Frame rate was about 60 fps, but was not re-measured on the final model; textures and trees will add load.
- **History text:** about 25 specific claims were checked against sources, not every sentence.

## Gaps and licences
- No usable 3D scan of the temple. No openly licensed photos of the dance carvings, painted passage or sanctum walls. The user's own photos would help most there.
- Pichard's "Tanjavur Brhadisvara: An Architectural Study" would settle several estimates; no copy was found online.
- Prefer CC BY photos (xiquinhosilva, Richard Mortel) and CC0 scans. Fort-wall photos are CC BY-SA: look, don't bundle.
- **Credits are not shown in the viewer yet.** OpenStreetMap (ODbL) credit is needed before sharing, plus one for each CC BY photo or model used.
- Check Esri's imagery terms before publishing; about 60 tree positions were estimated from it.

## Housekeeping
- Steps 1 and 2 are committed on the local branch `rough-temple`. There is no remote, so nothing is backed up off this Mac. `main` holds only an empty first commit.
- `reference/downloads/` holds preview images for looking at only; git ignores it.
