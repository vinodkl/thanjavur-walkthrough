# Courtyard Today: Paving, Lawns, Trees, and Modern Fixtures

Checked 29 Dec 2026 against dated photos (2018–Nov 2026) and Jul 2025 satellite imagery (`sat18o.png`). Axes: `+X` temple east, `+Y` temple north, `z = 0` courtyard floor, origin `(0, 0)` vimana centre (`dimensions.json`). Labels: `measured` (published), `derived` (OSM/plan/known spans), `approximate` (unmeasured photo/satellite guess).

## 1. Paving

- **Brick vs stone:** Flat clay brick covers most of the courtyard (`x -54..173, y -54..54`), **including the tops of the raised platform (`x 72..142.5`) and Kuravanji platform (`x 147.4..151.7`)** (`approximate`, `[YE25]`, `[YE38]`, `[YE42]`). `court.py` wrongly puts a granite strip on the raised platform and makes Kuravanji all-granite.
- **Raised platform height:** South retaining wall has 3–4 granite courses reaching waist height (`~0.85–0.95 m`, `approximate`, `[NM18]`, `[YE42]`), not `0.45 m` (`dimensions.json`).
- **Granite flagstone walkways** (`derived`/`approximate`, `sat18o.png`):

|Strip|Line (m)|Width (m)|Confidence & photo|
|---|---|---|---|
|East axial|`y = 0`, `x = 142.5..169` (gate to raised platform)|`4.0–4.4`|`derived` (`4.3 m` gate, `[YE38]`)|
|South E–W|`y ≈ -22`, `x ≈ -45..169` (south of platform & hall)|`3.0–3.5`|`approximate` (`[NM18]`, `[YE47]`, `[YE51]`)|
|North cloister|`y ≈ 51..54.5`, along north cloister plinth|`3.0–3.5`|`approximate` (`[YE60]`)|
|Cross-strips|Hall steps (`x ≈ 68..71`), Chandikeshwara E, Amman portico|`2.5–3.5`|`approximate` (`[YE23]`, `[YE24]`, `[YE44]`)|

- **Pattern, sizes & edging (`approximate`):** Clay bricks **`~22 × 11 cm`** (7 stretchers span the `~1.55 m` small-Nandi plinth, `[YE39]`), laid **flat in running bond** (half-brick offset, not herringbone), `5–8 mm` sandy/lime joints (`[YE39]`, `[YE64]`, `[TP25]`). Granite flags `~0.6–1.4 × 0.35–0.65 m` laid transversely (`[YE23]`, `[YE60]`). Paving-to-lawn edge: low dressed **granite kerbs** (`15–20 × 50–80 cm`, flush to `+8 cm`; `[TP25]`, `[YE50]`, `[YE61]`).
- **Dry vs after-rain sRGB medians (`approximate`):**

|Surface|Dry|After rain / wet|Evidence|
|---|---|---|---|
|Brick|`#967768`–`#a98776` (overcast), `#78695e` (shade), `#c8a289` (sun); rough `~0.85`|`#5e4935`–`#897363` (deep chocolate-terracotta); rough `~0.25–0.40`|Dry `[YE39]`, `[YE64]`, `[TP25]`; wet `[VN162]`, `[S15]`|
|Granite|`#968375`–`#9d8875` (pale warm-grey); rough `~0.70`|`#776b65` (dark damp grey, sky reflections in puddles)|Dry `[YE23]`, `[YE60]`; wet `[YE24]`|

## 2. Lawns

- **Where (`derived`, OSM):** `lawn-north` (`x 24.8..82.7, y 21.5..42.7`), `lawn-south` (`x -54.0..173.6, y -53.5..-36.5`), plus two watered lawns between the east gates (`x 192..238`).
- **Patchiness (`approximate`):** North lawn swings from lush green (`#5e6e42`, Feb 2025 `[TP25]`) to `~30–40%` straw (`#7b6a47`) and worn edges beside green turf (`#586133`, Aug 2022 `[PR22]`, Nov 2026 `[YE61]`). South lawn is patchier (`~30–50%` bare red-tan earth `#9c826d` around doors, trunks, benches, SE queue; green `#515935` Nov 2026 `[YE50]`, `[YE55]`; dry straw Mar 2020 `[NW20]`). The "low sheds at `x 10–65`" (`surroundings.md`) are mainly the permanent **barrel-vaulted heritage hall (`yagasalai`)** (`[YE55]`) plus a small SE bay shelter (`[YE115]`).
- **Edging & fence:** Low granite kerbs, **no perimeter fence** on either inner lawn (`[TP25]`, `[YE51]`, `[YE61]`). Exceptions: stainless-steel queue rails cross a small SE patch to Varahi shrine (`[VN259]`), and the **outer lawns between east gates** have permanent `~1.0 m` beige spear-head iron fences (`[YE10]`, `[YE19]`).

## 3. Courtyard Trees and Plants

Audit of all 9 `surroundings.json` courtyard entries plus additions/removals (OSM coords `derived`; heights/crowns `approximate`):

|Tree / ID|Species|Pos (`x, y`)|H / crown (m)|Status & notes|Photo|
|---|---|---|---|---|---|
|`court-neem-amman`|Neem (*A. indica*)|`114.6, 22.0`|`12–14 / 15–17`|**Confirmed** — dense round crown E of Amman; pinnate leaves|`[YE21]`, `[YE44]`|
|`court-karuvurar`|Prob. Neem|`-44.6, 17.3`|`13 / 15–16`|**Confirmed** — broad airy crown behind Karuvurar / NW cloister|`[PR22]`, `[YE100]`|
|`court-south-west-large`|Broadleaf|`-25.7, -47.6`|`13–15 / 17–19`|**Confirmed** — huge dark-green round crown in SW corner|`[YE22]`, `[YE51]`|
|`court-south-west-small`|Broadleaf|`-33, -38`|`5–6 / 6–7`|**Confirmed** (shorter than JSON `7 m`) — compact dome before SW cloister|`[YE22]`, `[YE51]`|
|`court-prosopis`|Vanni (*P. cineraria*)|`126.5, -40.0`|`8–9 / 12–13`|**Not visible** Nov 2026; **confirmed** 2018–Jul 2025 — leaning trunk on 2 masonry props, feathery crown|`[NM18]`, iNat `147157807`, `sat18o.png`|
|`court-cassia`|Golden shower (*C. fistula*)|`107.2, -47.4`|`7 / 7`|**Confirmed** (no longer a guess) — split trunk & pods before Chola Nandi / Varahi bay|`[YE51]`, `[VN259]`, iNat `147157965`|
|`court-guettarda`|Beach gardenia (*G. speciosa*)|`149, -43`|`5 / 6`|**Not visible** Nov 2026; **confirmed** 2023–Jul 2025 — low dense dome at SE cloister|iNat `147157649`, `sat18o.png`|
|`court-couroupita`|Cannonball (*C. guianensis*)|`157.2, -46.4`|`9 / 8–9`|**Not visible** Nov 2026; **confirmed** 2023–Jul 2025 — upright pruned tree by SE room|iNat `147157688`, `sat18o.png`|
|`court-lawn-shrub`|Broadleaf|`49, -43.5`|`6–7 / 5–6`|**Confirmed, taller** — upright medium tree E of barrel-vaulted hall (not `4 m` shrub)|`[YE39]`, `[YE51]`|
|**NEW:** north-lawn tree|Young broadleaf|`~51, 32`|`~5 / 5–6`|**Missing from JSON** — upright airy tree centred in `lawn-north`|`[YE61]`, `sat18o.png`|
|**NEW:** south-lawn umbrella|Ornamental broadleaf|`~76, -39`|`~2.5 / 2.5`|**Missing from JSON** — short leaning umbrella on south kerb (+ `1.2 m` shrub near `court-cassia`)|`[YE51]`|
|**GONE:** twin south palms|Slender palms|`~45, -45`|—|**Gone** — stood E of barrel-vaulted hall in 2011; absent 2025–2026|`[YE51]`, `[YE55]`|

**South skyline:** Dense multi-rank row of tall **coconut palms** (*Cocos nucifera*) outside the south cloister is **confirmed** (`[YE25]`, `[YE51]`, `[RH19]`).

## 4. Fixed Modern Things (Permanent vs Temporary; sizes `approximate` guesses)

|Type|Permanent|Temporary (omit by default)|Photo|
|---|---|---|---|
|**Railings & props**|Red-brown spear-head Nandi fence; brown steel mahamandapa south queue corral & stair rails; black north-flank rail; stainless-steel Nandi-step & Varahi rails; beige outer-lawn fences; brown `4×8` mesh window grilles; **yellow BHEL abhishekam platform** by Nandi (2018–2026); steel-pipe prop under cracked south porch eave (2023–2026)|Conservation scaffolds (ardhamandapa Feb 2025; NE corner shrine Nov 2026); loose aluminium ladders; portable barricades; green shade-cloth fencing (Dec 2023, gone Nov 2026)|`[YE10]`, `[YE22]`, `[YE25]`, `[YE42]`, `[YE47]`, `[YE57]`, `[ND18]`, `[VN109]`, `[VN162]`, `[VN203]`, `[VN239]`, `[VN259]`, `[TP25]`|
|**Lamps & utilities**|Linear white/grey LED uplight bars (`0.5–1.0 m`) every `~2 m` along shrine/cloister plinths; white cloister cornice LED floods; hanging black cloister downlights; 4-head lamp posts between gates; PVC conduits, Nandi–Amman overhead wires, CCTV on Nandi pillar, twin PA horns on Chandikeshwara, stilted electrical boxes, split-AC units on Amman E wall|Garden hoses, portable sprinklers|`[YE10]`, `[YE19]`, `[YE21]`, `[YE24]`, `[YE25]`, `[YE32]`, `[YE60]`, `[YE64]`, `[RH19]`, `[RH32]`, `[VN203]`|
|**Signs**|Inclined steel **ASI lectern plaques** on concrete posts (Tamil/Hindi/English) at shrines; upright granite ASI lawn plaques; **"சிவ சிவ"** Nandi lintel board; blue directional signs|Vinyl festival banners|`[YE24]`, `[YE25]`, `[YE30]`, `[YE38]`, `[YE50]`, `[YE100]`|
|**Drains, ramps, furniture**|Sunken concrete-kerbed perimeter drain (`~0.5 m` wide) at mahamandapa base; flush square drain covers on raised platform; stone wall spouts; low granite benches & concrete twin trash-bin boxes; SE tin-roofed counter. **Ramps:** none seen on raised platform, Nandi, or hall steps (east gates are level for wheelchairs)|**Orange-tan & dark-brown coir/rubber heat runner mats** on brick; plastic bins|`[YE19]`, `[YE22]`, `[YE32]`, `[YE42]`, `[YE50]`, `[YE51]`, `[YE60]`, `[YE115]`, `[VN162]`|

## 5. Five Most Important Plants (CC0 or Low-Tri Build)

Poly Haven's CC0 library (`api.polyhaven.com/assets?t=models`, 29 Dec 2026) has **no coconut palm** and its broadleaf trees (`island_tree_01..03`, `tree_small_02`, `jacaranda_tree`) are `312k–4.7M` polys. Build instanced leaf-card assets:

|Plant|Free CC0 model|Low-tri Blender recipe|
|---|---|---|
|1. **Coconut palm**|[Low-Poly Strange Coconut Trees](https://opengameart.org/content/low-poly-strange-coconut-trees) (FabinhoSC, CC0, stylized); Quaternius Nature Pack (CC0, stylized)|**`280–420` tris:** 6-sided curved trunk (`80`, CC0 `palm_tree_bark`) + `14–16` arched 3-seg frond cards (`90`) + 4 coconuts (`60`); 3 variants|
|2. **Neem** (Amman, Karuvurar, SW & north-lawn)|None at WebGL budget|**`600–1,000` tris:** 6–8-sided trunk + 5 boughs (`220`) + `45–65` crossed pinnate-sprig alpha cards (`512²` atlas, radial normals)|
|3. **Leaning Vanni** (*P. cineraria*)|None (unique propped form)|**`500–850` tris:** gnarled horizontal trunk (`150`) on 2 masonry pillars (`24`) + upright stem (`80`) + `35–55` drooping pale-olive feathery cards|
|4. **Golden shower** (*C. fistula*)|None at WebGL budget|**`450–700` tris:** forked leaning trunk + airy branches (`150`) + `30–45` oval-leaflet cards (+ optional 15–20 yellow raceme cards, Apr–Jun)|
|5. **Clipped shrub / umbrella**|Poly Haven [`shrub_03`](https://polyhaven.com/a/shrub_03) (`16,955` polys, CC0) or [`shrub_02`](https://polyhaven.com/a/shrub_02) (`52,317`, CC0) — decimate to `~1k`|**`150–300` tris:** short forked stem (`40`) + `18–30` dense small-leaf alpha cards forming a tidy dome/umbrella|

## 6. Corrections Needed (`surroundings.md`, `surroundings.json`, `court.py`)

1. **Paving (`court.py`, `dimensions.json`):** Remove granite axial strip from raised platform top (`x 72..142.5` is brick); make Kuravanji top brick; add `3.0–3.5 m` circumambulatory granite walkways (`y ≈ -22` south E–W, `y ≈ 51..54.5` north cloister, cross-strips).
2. **Raised platform (`dimensions.json`):** Raise `top_z` from `0.45 m` to `~0.85–0.95 m` (`approximate`).
3. **Add 2 trees (`surroundings.json`):** North-lawn tree (`~51, 32`, `5 m`) and south-lawn kerb umbrella (`~76, -39`, `2.5 m`).
4. **Update 3 trees (`surroundings.json`, `surroundings.md`):** Raise `court-lawn-shrub` (`49, -43.5`) from `4 m` shrub to `6–7 m` tree; trim `court-south-west-small` to `5–6 m`; mark `court-cassia` (`107.2, -47.4`) position **confirmed**.
5. **South lawn sheds (`surroundings.md`, `surroundings.json`):** Note "low sheds at `x 10–65`" is the permanent barrel-vaulted heritage hall (`yagasalai`) plus a small SE counter shelter.

## 7. Photo Log & Licence Audit

|Ref|Commons File / Source|Date|Author|Licence|Texture?|
|---|---|---|---|---|---|
|`[YE10..115]`|`File:Brihadisvara Temple-{10,19,21,22,23,24,25,30,32,38,39,42,44,47,50,51,55,57,60,61,64,100,115}-thanjavur-india.jpg`|2026-11-24|Yercaud-elango|**CC BY 4.0**|**Yes** (credit+changes)|
|`[TP25]`|`File:Thanjai Periya Koil.jpg`|2025-02-15|K.Sreeram Wiki|**CC0**|**Yes**|
|`[ND18]`|`File:Thanjavur Big Temple Nandhi (32865034108).jpg`|2018-12-26|deadrat in|**CC0**|**Yes**|
|`[RH19]`, `[RH32]`|`File:Brihadisvara Temple-Colonnades-WUS02619.jpg`, `...WUS02632.jpg`|2025-02-25|Rainer Halama|CC BY-SA 4.0|Look-only|
|`[VN109..259]`|`File:Brihadisvara Temple - Thanjavur peruvudaiyar kovil ttkcvrvb122k23iph ({109,162,203,239,259}).jpg`|2023-12-25|Vinayaraj|CC BY-SA 4.0|Look-only|
|`[PR22]`|`File:Brihadisvara Temple, Thanjavur, Tamil Nadu, India (2022)2.jpg`|2022-08-07|Prabhuthiru|CC BY-SA 4.0|Look-only|
|`[NW20]`|`File:Nandi watching Lord's abode.jpg`|2020-03-04|Bilorans|CC BY-SA 4.0|Look-only|
|`[NM18]`|`File:Nandi mantapam at big temple.jpg`|2018-08-29|Mywikiuploads|CC BY-SA 4.0|Look-only|
|`[S15]`|`File:Brihadisvara Temple of Thanjavur 09.jpg`|2010-11-01|L Ram Vidya Sagar|CC BY-SA 3.0|Look-only|
|iNat|`inaturalist.org/observations/{147157649,147157688,147157807,147157965}`|2023-01-22|P Jeganathan|CC BY 4.0 (GBIF)|Look-only (ID)|
