# Modelling Specification: Main Tower (Vimana) — East and South Faces

Concrete geometry and surface specification for Python/Blender modelling of the Brihadeeswarar (Rajarajeshvaram) vimana front (east `+X` and south `-Y` faces) and its east-approach foreground. Axes follow `blender/dimensions.json`: `+X` = temple east, `+Y` = temple north, `z = 0` = courtyard floor, origin `(0, 0)` = vimana centre.

## What changed (2026-12-29 follow-up from `step3b/` Commons photos)
- **Settled vimana base mouldings (`z = 0.00–4.98 m`):** Direct photos of the vimana's west, north, and south bases (`step3b/`) confirm **7 courses**: a **straight-sided** `upapitha` (`upana`, **inscribed** `kantha` with `galapada` strips, **curved `kudu`-studded `kapota`** + wide terrace) supporting a **9-bay stepped** `adhishthana` (`padma` foot, **main inscribed `jagati`**, **half-round `vritta kumuda`**, and `vyalamala` flush with `z = 4.98 m`).
- **Corrected two old base assumptions:** (1) the `upapitha` does **not** follow the 9 wall bays (only `adhishthana` does), and its cornice is a curved `kudu`-studded `kapota`, not a flat bevelled slab; (2) `kumuda` is confirmed **semicircular (`vritta`)**, not 3-faceted (`tripatta`).
- **Flagged new base-split conflict:** Total base height (`~4.9–5.0 m` against standing adults) matches Venkataraman's `4.98 m`, but W/S/N photos consistently show the `upapitha` **above adult head height (`~2.10 m`, `42%`)** + `adhishthana` `~2.88 m` (`58%`) vs Venkataraman's printed `1.40 m` (`28%`) + `3.58 m` (`72%`). Both splits are tabulated below.
- **Settled east-front approach & east Tier 1–2 join:** New frontal and oblique east photos (`step3b/`) document the double-curved ribbed porch `kodungai` roof, 17-step front stair (coiled `surul` foot, crouching lion shoulder, under-stair arch), split `mahamandapa` front parapets, and the 2-opening orange-plastered `ardhamandapa` `shukanasa` rising into the east Tier 2–3 `mahanasika` + figure frieze.
- **Refined `vyalamala` bay counts:** Confirmed `12` yalis on `bhadra`, `4` on `intermediate`, `2` on each `recess`, plus corner `makara` blocks (`vimana-south-niche-base.jpg`).

**Confidence labels:** `measured` = printed in an opened source (`V` Venkataraman 1985; `B` Balasubrahmanyam 1975; `S` Somasundaram 1935; `H` Branfoot/Sahapedia — URLs in `docs/research/geometry.md`); `derived` = computed from printed values or scaled from V's ground plan; `approximate` = estimated from local photos in `reference/downloads/step3/` and `step3b/`.

### New Reference Photos Relied On (`reference/downloads/step3b/`, all CC BY = texture-usable with credit)

| Local file (`step3b/`) | Building / view shown | Commons file, author, date | Licence (texture?) |
|---|---|---|---|
| `vimana-west-full-base.jpg` | **Vimana** west face, courtyard `z=0` to finial, standing people at `upapitha` | `Brihadishwara Temple... (128) (37449561286).jpg`, Richard Mortel, 2017-09-01 | CC BY 2.0 (**usable**) |
| `vimana-north-base-spout-inscriptions.jpg` | **Vimana** north `adhishthana` (`vyalamala`, `vritta kumuda`, inscribed `jagati`, `padma`, `upapitha kapota`, `gomukha`) | `Brihadisvara Temple-103-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |
| `vimana-north-base-oblique.jpg` | **Vimana** north base oblique (`vritta kumuda` profile, `upapitha` terrace + `kudu`s + inscribed `kantha`) | `Brihadisvara Temple-102-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |
| `vimana-south-niche-base.jpg` | **Vimana** south `intermediate` bay (Virabhadra, `kumbha-panjara`, 4 yalis, `vritta kumuda`, inscribed `jagati`) | `Brihadisvara Temple-78-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |
| `vimana-south-wall-dakshinamurti.jpg` | **Vimana** south face (`jagati` to crown, both `dvarapalas`, Dakshinamurti shrine edge, Tiers 1–13) | `Brihadisvara Temple-74-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |
| `east-front-porch-stair.jpg` | **Porch, front stair, mahamandapa east face & east vimana** (straight-on east) | `Brihadisvara Temple-22-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |
| `east-front-nandi-view-tiers.jpg` | **East front from Nandi/mast** (`ardhamandapa` double-opening `shukanasa` & east Tier 2–3 `mahanasika`) | `Brihadisvara Temple-37-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |
| `south-east-hall-porch-vimana.jpg` | **SE oblique of porch, stair side wall, mahamandapa, ardhamandapa & vimana** | `Brihadisvara Temple-52-thanjavur-india.jpg`, Yercaud-elango, 2026-11-24 | CC BY 4.0 (**usable**) |

*(Existing `step3/` photos also used: `tower-full-face.jpg` [vimana west], `tower-corner.jpg` [vimana SW corner], `tower-guardians.jpg` & `tower-guardians-shade.jpg` [vimana lower `bhadra`], `tower-tier.jpg` [Tier 1–5 `bhadra`], `tower-finial.jpg` [crown 45°], `inscription.jpg` [granite script]; note `tower-wall.jpg` is a single-storey Chola hall/shrine wall, no longer needed for vimana base profiles.)*

---

## 1. Base Mouldings (`upapitha` + `adhishthana`, `z = 0.00` to `4.98 m`)

- **Plan widths (`measured`, V; confirmed in `vimana-west-full-base.jpg`):** `upapitha` = **`30.17 m` square, straight-sided** (does NOT step for the 9 wall bays), projecting `1.98 m` per side past the `26.21 m` `adhishthana` (`derived`: `(30.17 - 26.21)/2`). `adhishthana` (`26.21 m` square) **follows all 9 wall bays**, projecting `0.925 m` past the `24.36 m` outer wall (`derived`: `(26.21 - 24.36)/2`).
- **Height split conflict (NEW):** Total base height `4.98 m` (`derived`: V's `1.40 + 3.58 m`) matches `vimana-west-full-base.jpg` scaled against standing adults touching the `upapitha` (`4.91–5.06 m` for `1.65–1.70 m` adults). However, in `vimana-west-full-base.jpg` (west), `ye_053.jpg` (south), and `ye_057.jpg` (north), the `upapitha` top cornice sits **clearly above adult heads (`~2.05–2.15 m`, `~42%` of `4.98 m`)**, leaving `~2.88 m` (`~58%`) for the `adhishthana` — matching `vimana-north-base-spout-inscriptions.jpg` where `vyalamala = 28.6%` of `adhishthana` (`0.82 / 0.286 = 2.87 m`, agreeing with `0.79 m` from `tower-guardians-shade.jpg`!). Venkataraman prints `1.40 m` + `3.58 m` (`28% / 72%`). **Use the photo-matched split (`2.10 + 2.88 m`) for visual accuracy** unless matching `dimensions.json`'s `1.40 m` side-stair landing (V-split given in column 5).

| # | Course (bottom → top) | Profile shape & plan | Photo ratio | Photo-matched `h` (`z`, m) | V-split `h` (`z`, m) | Proj. from `24.36 m` wall | Label & source |
|---|---|---|---|---|---|---|---|
| 1 | `upana` (basal plinth) | Straight vertical granite foot course | `16%` of `upap.` | `0.34` (`0.00–0.34`) | `0.22` (`0.00–0.22`) | `+2.91 m` (`30.17 m` line) | `approximate` (`vimana-west-full-base.jpg`) |
| 2 | `upapitha kantha` **(inscribed)** | Straight recessed dado divided by bold vertical `galapada` strips (`~0.6–0.8 m` pitch); **recessed panels carry horizontal Tamil inscriptions** | `64%` of `upap.` | `1.34` (`0.34–1.68`) | `0.90` (`0.22–1.12`) | `+2.65 m` (strips `+2.78 m`) | `approximate` (`vimana-west-full-base.jpg`, `vimana-north-base-oblique.jpg`) |
| 3 | `upapitha kapota` | Straight overhanging **curved cornice studded with relief `kudu` arches** aligned with `galapada`s; broad flat stone terrace behind | `20%` of `upap.` | `0.42` (`1.68–2.10`) | `0.28` (`1.12–1.40`) | `+2.91 m` lip → `+0.93 m` terrace | `approximate` (`vimana-north-base-oblique.jpg`, `vimana-west-full-base.jpg`) |
| 4 | `adhishthana padma`/foot | 9-bay stepped plinth + narrow curved lotus fillet on terrace | `14.3%` of `adh.` | `0.41` (`2.10–2.51`) | `0.51` (`1.40–1.91`) | `+1.05 m` → `+0.93 m` | `approximate` (`vimana-north-base-spout-inscriptions.jpg`, `50/350 px`) |
| 5 | `adhishthana jagati` **(main inscribed)** | 9-bay tall, smooth, flat vertical ashlar (`~0.9–1.1 m` high), **densely incised with 8–10 lines of Chola Tamil script** | `30.6%` of `adh.` | `0.88` (`2.51–3.39`) | `1.10` (`1.91–3.01`) | `+0.93 m` (`26.21 m` line) | `approximate` (`vimana-north-base-spout-inscriptions.jpg`, `107/350 px`) |
| 6 | **`vritta kumuda`** (half-round torus) | 9-bay massive **semicircular half-round torus** (confirmed NOT faceted `tripatta`) with thin top/bottom `kampa` fillets | `26.6%` of `adh.` | `0.77` (`3.39–4.16`) | `0.95` (`3.01–3.96`) | `+1.15 m` peak | `approximate` (`vimana-north-base-oblique.jpg`, `vimana-south-niche-base.jpg`, `93/350 px`) |
| 7 | `vyalamala` **(mythical animals)** + `kampa`s | 9-bay row of projecting front-facing leonine `yali` protomes (`~0.52 m` pitch: **12** on `bhadra`, **4** on `intermediate`, **2** per `recess`) + corner `makara`/shrine-end blocks (`~0.52 m` wide); top fillet flush with wall base | `28.6%` of `adh.` | `0.82` (`4.16–4.98`) | `1.02` (`3.96–4.98`) | `+0.30 m` proud of wall face | `approximate` (`vimana-north-base-spout-inscriptions.jpg` `100/350 px`, `vimana-south-niche-base.jpg`) |

- **Sum check:** Photo-matched `0.34+1.34+0.42 = 2.10 m`, `0.41+0.88+0.77+0.82 = 2.88 m`, **total = `4.98 m`**. V-split `0.22+0.90+0.28 = 1.40 m`, `0.51+1.10+0.95+1.02 = 3.58 m`, **total = `4.98 m`**. Zero gaps.
- **Inscribed courses:** Confirmed in **two** zones on the vimana (`vimana-north-base-oblique.jpg`, `vimana-south-niche-base.jpg`): (a) primary 8–10 line Tamil columns covering the flat `jagati` (#5), and (b) horizontal Tamil lines inside the recessed `upapitha kantha` panels (#2). Letters `~45–55 mm` tall (`inscription.jpg`); do not repeat one literal snippet identically across every wall.

---

## 2. The Two Wall Storeys (`z = 4.98` to `20.22 m`)

Total wall height = `15.24 m` (`measured`, V), outer width = `24.36 m` (`measured`, V).

### Perspective Correction & Gap-Free Vertical Stack (`z = 4.98` to `20.22 m`)
Because the west courtyard is `42.3 m` clear, `tower-full-face.jpg` pitches `~36°` up (`tower-guardians-shade.jpg` `~40°`), compressing raw vertical pixels by `cos θ ≈ 0.76–0.80`. Every band below uses exact pinhole projective mapping `z(y) = 4.98 + K(1218 - y)/(y - y_vp)` (`y_vp = -3044 px`, upper/lower wall width `900/994 px` on `tower-full-face.jpg`) fitted to the `measured` `15.24 m` wall (`V`).

| Band (bottom → top) | `tower-full-face.jpg` `y` | Height (m) | `z` range (m) | Share of `15.24 m` | Label & note |
|---|---|---|---|---|---|
| **Lower clear wall** (wall base → mid-`kapota` soffit) | `1218 → 1012` | **`6.24`** | `4.98–11.22` | `40.9%` | `derived` (projective fit; linear `6.68 m`) |
| ↳ Lower pilaster `oma` base / guardian pedestal | `1218 → 1196` | `0.64` | `4.98–5.62` | `0.10 × H_low` | `approximate` (`tower-guardians-shade.jpg` `0.10`) |
| ↳ Lower pilaster shaft + capital (`oma` → `potika` top) | `1196 → 1036` | `4.84` | `5.62–10.46` | `0.78 × H_low` | `approximate` (total pilaster `5.48 m` = `0.88 × H_low`) |
| ↳ Lower architrave (`uttira`) + `bhutagana` frieze | `1036 → 1012` | `0.76` | `10.46–11.22` | `0.12 × H_low` | `approximate` (window rises into architrave to `10.72 m`) |
| **Mid-entablature** (curved `kapota` + 2nd `vyalamala`) | `1012 → 946` | **`2.14`** | `11.22–13.36` | `14.0%` | `derived` (`1.19 m` `kapota` + `0.95 m` `vyalamala`/sill) |
| **Upper clear wall** (mid-`vyalamala` → upper `kapota` soffit) | `946 → 804` | **`4.85`** | `13.36–18.21` | `31.8%` | `derived` (linear `4.60 m`; shorter than lower, `V`) |
| ↳ Upper pilaster `oma` base / niche sill | `946 → 924` | `0.73` | `13.36–14.09` | `0.15 × H_up` | `approximate` |
| ↳ Upper pilaster shaft + capital | `924 → 822` | `3.48` | `14.09–17.57` | `0.72 × H_up` | `approximate` (total upper pilaster `4.21 m` = `0.87 × H_up`) |
| ↳ Upper architrave + `bhutagana` frieze | `822 → 804` | `0.64` | `17.57–18.21` | `0.13 × H_up` | `approximate` |
| **Upper entablature** (curved `kapota` + 3rd `vyalamala`) | `804 → 748` | **`2.01`** | `18.21–20.22` | `13.2%` | `derived` (`1.14 m` `kapota` + `0.87 m` `vyalamala`/ledge) |

- **Sum check:** `6.24 + 2.14 + 4.85 + 2.01 = 15.24 m`; `4.98 + 15.24 = 20.22 m` (exact match to `V`). If keeping `dimensions.json`'s `mid_cornice_z = [12.60, 14.05]`, drive all wall parts from the **clear-storey fractions** below.

### Bay Rhythm Across One Full Face (`south`, `west`, `north`)
Nine alternating bays (`derived`, V plan; confirmed in `tower-full-face.jpg`, `vimana-south-wall-dakshinamurti.jpg`).

| Bay (corner → centre, mirrored) | Plan range (m) | Width (m) | Plane (`d` from centre) | Features on BOTH storeys |
|---|---|---|---|---|
| `karna` (corner) | `±9.70` to `±12.18` | `2.48` (`derived`, V) | `12.18 m` (`0.00`) | 2 square pilasters + 1 recessed deity niche |
| Outer `recess` (`salilantara`) | `±7.60` to `±9.70` | `2.10` (`derived`, V) | `11.58 m` (`-0.60`) | 1 `kumbha-panjara` + flanking mini relief panels (`vimana-south-niche-base.jpg`) |
| `intermediate` (`pratiratha`) | `±5.40` to `±7.60` | `2.20` (`derived`, V) | `12.18 m` (`0.00`) | 2 square pilasters + 1 recessed deity niche |
| Inner `recess` (`salilantara`) | `±3.30` to `±5.40` | `2.10` (`derived`, V) | `11.58 m` (`-0.60`) | 1 `kumbha-panjara` + flanking mini relief panels |
| `bhadra` (central projection) | `-3.30` to `+3.30` | `6.60` (`derived`, V) | `12.53 m` (`+0.35`) | 4 square pilasters + 2 flanking niches + 1 central barred opening |

**East face (`+X`) exception:** The `ardhamandapa` (`y = -8.40..+8.40 m`, `derived`, V plan) covers the centre; only the two outer `karna` wings (`y = ±9.70..±12.18 m`) + `~1.30 m` of each outer recess (`±8.40..±9.70 m`) are exposed, carrying their 2 square pilasters, 1 niche/storey, and both `kapota` + `vyalamala` bands.

### Wall Element Sizes (Clear-Storey Fraction First, Then Projective Metres)
Widths `approximate` from `tower-guardians-shade.jpg` (`220 px/m`, `2.00 m` window) and `vimana-south-niche-base.jpg`; heights from `tower-full-face.jpg` (`H_low = 6.24 m`, `H_up = 4.85 m`).

| Element | Width × depth (m) | Fraction of clear storey | Projective height & `z` (m) | Detail notes |
|---|---|---|---|---|
| **Square pilaster (`brahmakanta`)**, lower (`12`/face, `measured`, V) | `0.35` shaft × `0.20` proj.; `0.66` base; `0.90` abacus; `1.22` bracket | `0.88 × H_low` (`0.10` base, `0.68` shaft, `0.10` cap.) | `5.48 m` (`4.98–10.46`) | **Square shaft** with top floral-scroll band (`~0.55 m`) & bevelled double-bracket `potika` (`vimana-south-niche-base.jpg`) |
| **Square pilaster**, upper (`12`/face) | Same widths | `0.87 × H_up` (`0.15` base, `0.62` shaft, `0.10` cap.) | `4.21 m` (`13.36–17.57`) | Same `brahmakanta` profile |
| **Lower central window** (S/W/N) | `2.00` wide (`derived`, V) | `0.87–0.92 × H_low` | `5.74 m` (`4.98–10.72`) | Brown steel `4 × 8` framed mesh grille today |
| **Upper central window** (S/W/N) | `1.50` wide (`approx`) | `0.77 × H_up` | `3.73 m` (`13.36–17.09`) | Matching brown mesh grille |
| **Lower guardian niche** (`bhadra`, `±2.1 m`) | `1.27` wide × `~0.45` deep | `0.69–0.71 × H_low` (on `0.10` ped.) | `4.28 m` (`5.62–9.90`; ped. `0.64 m`) | `~3.9–4.0 m` high-relief `dvarapala`; framed by `bhadra` pilasters |
| **Lower side deity niche** (`±6.5, ±11.0 m`) | `1.15` wide × `0.40` deep | `0.47 × H_low` (`+0.11` canopy) | `2.93 m` + `0.68 m` canopy (`5.73–9.34`) | Lotus pedestal, slim half-pilasters (`0.18 m`), flat eave, pointed `makara-torana` arch (`vimana-south-niche-base.jpg`) |
| **Upper deity niche** (6 S/W/N + 2 E `karna`) | `0.95` wide × `0.30` deep | `0.46 × H_up` (`+0.11` canopy) | `2.23 m` + `0.55 m` canopy (`14.09–16.87`) | Slim half-pilasters + flat projecting lintel/eave |
| **`kumbha-panjara`** (lower / upper recesses, `4`/face) | Low: `0.80` pot, `0.36` shaft, `1.16` canopy; Up: `~0.75×` | `0.60–0.62 × H_low` / `0.57 × H_up` | `3.72 m` (`5.62–9.34`) / `2.79 m` (`14.09–16.88`) | Bulbous pot with foliage wings, square carved shaft flanked by pairs of small carved dancing/bhuta relief panels, flaring arched `panjara` (`vimana-south-niche-base.jpg`) |
| **Cornice (`kapota`) + `kudu`s** (mid & upper) | Proj. `0.60–0.70 m` proud of bays | Curved eave `~1.15 m` + `vyalamala` `~0.90 m` | Mid `11.22–13.36`; Up `18.21–20.22` | Follows all 9 bays; **12 relief `kudu` arches**/full face (`~0.60 m` wide over pilasters) + continuous `vyalamala` above |

### Niche Figures — South and East Faces (`measured`, V via `geometry.md` & `dimensions.json`)
- **South, lower (east → west):** East `karna` (`+11.0`) **Bhikshatana**; East `inter.` (`+6.5`) **Virabhadra** (confirmed in `vimana-south-niche-base.jpg`); `Bhadra` east (`+2.1`) **Dvarapala**, centre (`0.0`) **barred window**, west (`-2.1`) **Dvarapala** (`vimana-south-wall-dakshinamurti.jpg`); against west `bhadra`/recess (`-4.2`) **Dakshinamurti (added shrine + 21-step stair)**; West `inter.` (`-6.5`) **Kalantaka**; West `karna` (`-11.0`) **Nataraja**.
- **East, lower:** Exposed south `karna` (`-11.0`) **Lingodbhava**; north `karna` (`+11.0`) **Standing Shiva (Pashupata)**.
- **South & East, upper:** All 6 south bays (`±11.0, ±6.5, ±2.1`) and 2 exposed east `karna`s (`±11.0`) hold **Tripurantaka** (varying poses unpublished; gap: `H` counts 34 total vs 20 on vimana).

---

## 3. The Pyramidal Tiers (`z = 20.22` to `51.55 m`) & East-Front Approach

- **Tier count:** **13 pyramidal tiers** above the 2-storey wall (`measured`, V & B; confirmed on SW spine in `tower-corner.jpg`). Sources citing **14** (`S`, `H`) count the upper wall storey + 13 tiers. Using `63.40 m` (`measured`, B) gives `31.33 m` for the 13 tiers (scale by `0.893` for V's `~60.07 m`; keep `total_height` parametric).
- **Tier anatomy (`tower-tier.jpg`, `tower-corner.jpg`):** Front **`hara` parapet** (miniature shrines linked by low `harantara` wall) + **recessed inner pilastered wall** topped by an overhanging `kapota` cornice.
- **East-front approach (Nandi pavilion view — SETTLED from `east-front-porch-stair.jpg`, `east-front-nandi-view-tiers.jpg`, `south-east-hall-porch-vimana.jpg`, all `approximate`):**
  - **Porch (`mukhamandapa`) roof:** Wide **double-curved S-profile ribbed stone overhang (`kodungai`)** with carved underside stone rafters, stepping in 3 front planes (wide rear wings + projecting central east bay), topped by a low cornice (plus a small smooth plastered block on the rear NE edge).
  - **East front stair:** **17 stone risers** (`counted`, `east-front-porch-stair.jpg`), flanked by solid sloping plastered/stone balustrade walls (`~0.55 m` thick) with **coiled `surul` scrolls at the bottom foot**, **crouching lion/yali figures on the top shoulder**, and a **small arched opening pierced through the lower side masonry** at ground level (`south-east-hall-porch-vimana.jpg`).
  - **Porch side stairs (S & N):** Steep flights alongside the east `mahamandapa` wall with carved curved `surul-yali` balustrades and modern brown iron handrails.
  - **Mahamandapa east parapet:** **Two massive smooth beige-plastered rectangular blocks** on the south and north halves, split by a **wide central gap (`~8–9 m`)** on axis.
  - **Ardhamandapa / East Tier 1–2 (`shukanasa`, seen through the parapet gap):** Massive **orange-ochre plastered 2-storey superstructure** rising above `z = 20.22 m` to `~25–26 m` (Tier 2 level), featuring **two stacked central dark rectangular doorway openings** framed by square pilasters and flanked by miniature `kuta`/`sala` parapet reliefs, crowned behind/above at **Tier 2–3** by the **east face's giant `mahanasika`** flanked by wide horizontal rows of standing figures (`east-front-nandi-view-tiers.jpg`).

### Tier Heights, Widths, Setbacks, and Shrine Rhythm (per face, S/W/N; east T3–13 match)
Heights/widths from `dimensions.json` (`approximate`, straight taper `23.90 m` [`measured`, V] → `7.77 m` [`measured`, V]). Types (`approximate`, `tower-full-face.jpg`, `tower-corner.jpg`): **K** = corner square domed `kuta` (`4` corners/tier total); **K_s** = small square domed `kuta` (single central stupi); **S** = side-on oblong barrel-vaulted `sala` (`3–5` ridge finials); **P** = end-on horseshoe `panjara` on narrow pilastered neck; **B** = projecting central `bhadra`.

| Tier | `z` range (m) | Height (m) | Outer width (m) | Setback/side (m) | Pattern across 1 face (corner → corner) | Shrines / face |
|---|---|---|---|---|---|---|
| **1** | `20.22–24.42` | `4.20` | `23.90` | `1.08` | `K – P – B(hatch) – P – K` (+ couchant Nandi on `harantara` between K & P) | **5** (`2K, 2P, 1B*`) |
| **2** | `24.42–27.42` | `3.00` | `21.74` | `0.77` | `K – S – K_s – B(mahanasika) – K_s – S – K` | **7** (`2K, 2S, 2K_s, 1B*`) |
| **3** | `27.42–30.12` | `2.70` | `20.19` | `0.70` | `K – S – K_s – B – K_s – S – K` | **7** (`2K, 2S, 2K_s, 1B`) |
| **4** | `30.12–32.62` | `2.50` | `18.80` | `0.64` | `K – K_s – P – B – P – K_s – K` | **7** (`2K, 2K_s, 2P, 1B`) |
| **5** | `32.62–34.97` | `2.35` | `17.52` | `0.61` | `K – S – P – B – P – S – K` | **7** (`2K, 2S, 2P, 1B`) |
| **6** | `34.97–37.22` | `2.25` | `16.31` | `0.58` | `K – P – P – B – P – P – K` | **7** (`2K, 4P, 1B`) |
| **7** | `37.22–39.42` | `2.20` | `15.15` | `0.57` | `K – S/P – P – B – P – S/P – K` | **7** (`2K, 2S/P, 2P, 1B`) |
| **8** | `39.42–41.57` | `2.15` | `14.02` | `0.55` | `K – P – P – B – P – P – K` | **7** (`2K, 4P, 1B`) |
| **9–13** | `41.57–51.55` | `2.10, 2.05, 2.00, 1.95, 1.88` | `12.91 → 8.74` | `0.54 → 0.49` | `K – S – B – S – K` (each tier) | **5** (`2K, 2S, 1B`) |

*Tier 1–2 central `bhadra` (S/W/N, `tower-tier.jpg`):* Tier 1 has a dark open hatch (`~1.0 × 1.5 m`), flanking square pilasters + seated-guardian `sala` wings, and a massive ornate `mahanasika` (`~4.0 × 3.5 m`) with `kirtimukha` rising across Tier 2.

---

## 4. Capstone, Corner Nandis, Neck, Dome, Large Arches, and Finial (`z = 51.55` to `63.40 m`)

Horizontal sizes calibrated to the `7.77 m` capstone (`tower-full-face.jpg`, `22.9 px/m`); verticals retain `dimensions.json` cross-checked against tilt-corrected `tower-finial.jpg` (`cos θ ≈ 0.62–0.70`).
- **Capstone (`phalaka`):** `7.77 m` square (`measured`, V), top at `z = 51.55 m` (`derived`, B), stepped `kapota` + `vyalamala` edge `~0.7–0.9 m` thick (`approximate`, `tower-finial.jpg`). Monolith vs multi-block debated (`H` vs `B`).
- **8 Corner Nandis:** `8` total, **2/corner** (`measured`, V), `1.98 m` long (`measured`, V) × `1.68 m` wide (`measured`, B) × `~1.5 m` high (`approximate`). **Orientation (`tower-finial.jpg`):** Each pair sits along perpendicular edges with **heads almost meeting at the corner** (`~0.5–0.6 m` gap across corner bevel, NOT `1.30 m` back as in `tower.py`).
- **Octagonal neck (`griva`):** `z = 51.55–54.75 m` (`~3.20 m` high, `~5.5–5.6 m` across flats, `approximate`). Each of the 4 cardinal faces carries a pilastered niche (`griva-koshta`, `~1.55 m` wide) with seated deity + `~2.8 m` flat eave; diagonal faces recessed behind Nandis with crisp corner pilasters (`tower-finial.jpg`).
- **Octagonal bulbous dome (`sikhara`):** `z = 54.75–60.05 m` (`~5.30 m` high, `~6.4–6.5 m` body width / `~7.0 m` over arches, `approximate`). Eight ribbed facets with raised meridian ribs, diamond-scale lattice, and circular lotus medallions (`tower-finial.jpg`).
- **Large horseshoe arches on dome (`tower-finial.jpg`):** **4 large cardinal `mahanasika`s** (`~3.5 m` wide × `~3.4–3.8 m` tall, scrollwork + `kirtimukha`) **AND 4 smaller diagonal `kudu`s** (`~1.8–2.0 m` wide × `~1.7–1.9 m` tall, centred above each pair of corner Nandis — omitted by `tower.py`).
- **Finial (`stupi`):** `z = 60.05–63.40 m`, height `3.35 m` (`measured`, B), max Ø `~1.1–1.25 m` (`approximate`). Tarnished gilded copper: lotus base → spherical pot (`~1.2 m` Ø) → pinched neck → scalloped lotus collar → ovoid upper pot (`~0.7 m` Ø) → conical tip. *(Omit modern lightning rod & lamp pole by default.)*

---

## 5. Instancing, Ground Visibility (10 m, 30 m, 80 m), and Build Order

### Repeatable Modules to Instance
- **Wall:** `brahmakanta` pilasters (`40` lower + `40` upper across 4 faces; `14+14` on E+S); `kumbha-panjara` (`12+12`; `4–6` E+S); side niche frames (`14` lower + `20` upper); `yali` protomes (`~160–180`/circuit × 3 wall circuits) + corner `makara`s (`32`/circuit); `kapota` `kudu`s (`~44` mid + `~44` upper + `~80–100` on `upapitha kapota`).
- **Tiers & crown:** 5 tier shrine meshes (`52 K`, `24 K_s`, `~72 S`, `~56 P`, `~48 B`, scaled `1.0×` at T2 → `0.42×` at T13, plus dedicated Tier 1 `K`, `P`, `B`+`mahanasika`); `8` Nandis (1 mesh); `4` neck niches (1 mesh); `4` cardinal + `4` diagonal dome arches (2 meshes).

### Ground Visibility (eye `1.6 m`, 1080p 60° vFOV; `derived` trigonometry)
| Horiz. dist. | Base (`z=2.5`) | Lower wall (`z=9`) | Upper wall (`z=17`) | Mid-tower (`z=35`) | Crown (`z=58`) | What reads vs LOD/normal-map |
|---|---|---|---|---|---|---|
| **10 m** | `10 m`, `5°`, `10 mm/px` | `12 m`, `37°`, `12 mm/px` | `18 m`, `57°`, `18 mm/px` | `35 m`, `73°`, `34 mm/px` | `57 m`, `80°`, `56 mm/px` | **Hero base & lower wall:** `3–5 mm` joints, `50 mm` Tamil letters on `jagati`/`kantha`, `vritta kumuda`, yali faces, `kumbha-panjara`, guardians, window mesh. Upper tiers >70° up. |
| **30 m** | `30 m`, `2°`, `29 mm/px` | `31 m`, `14°`, `30 mm/px` | `34 m`, `27°`, `33 mm/px` | `45 m`, `48°`, `44 mm/px` | `64 m`, `62°`, `62 mm/px` | **Primary architectural view:** base mouldings, 9-bay shadows, pilaster capitals, niches, `kumbha-panjara`, `yali` rhythm, Tier 1–8 `K`/`S`/`K_s`/`P` profiles, `mahanasika`, Nandis & dome arches. <30 mm → normal map. |
| **80 m** | `80 m`, `1°`, `78 mm/px` | `80 m`, `5°`, `78 mm/px` | `82 m`, `11°`, `79 mm/px` | `87 m`, `23°`, `84 mm/px` | `98 m`, `35°`, `95 mm/px` | **Nandi pavilion silhouette:** curved porch `kodungai`, split hall parapets, 2-opening `ardhamandapa` `shukanasa`, 13-tier serrated taper, dome + 4 cardinal arches + finial. LOD tier shrines & `yali`s (`>0.15 m`). |

### Build Order (Top 9 Parts for a Visitor at 30–80 m)
1. **9-bay wall mass + straight `upapitha` + 9-bay `adhishthana` (`vritta kumuda` + `vyalamala`)** (`z = 0–20.22 m`).
2. **Mid and upper 9-bay curved `kapota` cornices + `vyalamala` bands** (`z = 11.22–13.36`, `18.21–20.22 m`).
3. **13-tier tapered pyramid core with recessed inner walls and `kapota` ledges** (`z = 20.22–51.55 m`).
4. **Crown: capstone, octagonal `griva` + 4 niches, 8-ribbed dome, 4 cardinal `mahanasika`s + 4 diagonal `kudu`s, `3.35 m` gilded `stupi`** (`z = 51.55–63.40 m`).
5. **East-front foreground & Tier 1–2 hero `hara`:** curved porch `kodungai`, 17-step stair + balustrades, split `mahamandapa` parapets, 2-opening `ardhamandapa` `shukanasa`, Tier 1 `K`/`P`/hatch + Tier 1–2 `mahanasika`.
6. **Instanced tier shrines on Tiers 2–13** (`7`/face T2–8, `5`/face T9–13 with `K`, `K_s`, `S`, `P`, `B`).
7. **8 corner Nandis** nose-to-nose at the capstone corners.
8. **Instanced square `brahmakanta` pilasters (including east `karna` wings) + recessed niches + barred cardinal windows**.
9. **Per-block stone tinting + dark ledge/drip weathering masks**, then close-range reliefs (`kumbha-panjara`, `yali`s, `kudu`s, `upapitha kantha` strips, inscribed normal maps).

---

## 6. Stone Colour Variation, Block Sizes, and Staining

- **Blocks (`approximate`, `tower-guardians-shade.jpg`, `vimana-south-niche-base.jpg`):** Ashlar courses `0.45–0.65 m` tall (pilaster drums `0.50–0.75 m` tilt-corrected), lengths `0.50–1.30 m`, tight dry joints `2–5 mm`.
- **Palette (`materials.md` + neutral-shade `tower-guardians-shade.jpg` medians; warm brown-grey granite, let lighting add sunset warmth):**
  - Pale buff/grey blocks: `#b7ab9f`, `#bea895` (sunlit `#e0ad6f`); Mid pink-tan: `#b49a89`, `#aa9280`, `#9f8c7d` (`#c88747`); Reddish iron-rich: `#97735c`, `#815f4a` (`#d39450`); Darker grey-brown: `#6b4730`, `#615a56` (`#ba7e47`). Base target: `#8f735f` (walls, rough `0.80–0.90`), `#9a7a5c` (tiers, rough `0.85–0.95`), `±12–18%` per-block variation.
  - **Staining & plaster:** Dark biological/weathering stain `#513a25`–`#2a1b12` on upward ledges (`upapitha kapota` & terrace, `kapota` tops, parapet crests), cornice soffits, and vertical drip runs below spouts (`vimana-north-base-spout-inscriptions.jpg`). Pale lime/mortar/lichen `#a19992`–`#b09f8a` on `dvarapala`s and inscribed `jagati`; faint ochre rosettes on guardian-bay pilasters; warm orange-ochre lime plaster (`#b08a6c`–`#c89262`) on the `ardhamandapa` `shukanasa` and repaired tier surfaces (`east-front-nandi-view-tiers.jpg`). Gilded `stupi`: tarnished gold `#a8803c` (metallic `0.85–0.95`, rough `0.35–0.50`).

---

## 7. Comparison with Current Code (`base.py`, `vimana.py`, `tower.py`, `shapes.py`)

| Element | Current code behaviour | Action | Concrete change needed |
|---|---|---|---|
| Base widths & `4.98 m` total (`base.py`) | `30.17 × 1.40 m` upapitha + `26.21 × 3.58 m` adhishthana (`z = 4.98 m`) | **Keep / flag** | Keep `30.17 m` / `26.21 m` widths and `4.98 m` total; decide between photo-matched `2.10 + 2.88 m` split vs V's `1.40 + 3.58 m` |
| Base mouldings (`base.py` L35) | 3 plain `0.18 m` boxes on adhishthana; no upapitha profile, no yalis, no bay offsets | **Change** | Keep `upapitha` **straight-sided** with `upana`, inscribed `kantha` + `galapada` strips, and curved `kudu`-studded `kapota`; break `adhishthana` into 9 bays with `padma` foot, inscribed `jagati`, **half-round `vritta kumuda`**, and instanced `vyalamala` (`12/4/2` yalis + corner makaras) flush with `4.98 m` |
| Wall 9-bay plan & `15.24 m` height (`vimana.py`) | 9 bays (`24.36 m` wide), `z = 4.98–20.22 m` | **Keep** | Keep outer plan and `15.24 m` total |
| Vertical stack & cornices (`vimana.py`, `dimensions.json`) | `mid_cornice_z = [12.60, 14.05]`; flat `0.45 m` slabs on `bhadra`/box only | **Change** | Use gap-free stack (`6.24 + 2.14 + 4.85 + 2.01 = 15.24 m`) or drive all parts by clear-storey fractions; follow all 9 bays with curved `kapota` (`0.60–0.70 m` proj.), `12 kudu`s/face, and `vyalamala` |
| East face pilasters & cornices (`vimana.py` L70) | `if face == "east": continue` skips entire east face | **Change** | Build exposed east `karna` wings (`y = ±9.70..±12.18 m`) with 2 pilasters/wing + both `kapota`/`vyalamala` bands |
| Pilasters & niches (`vimana.py` L77, L120–141) | Plain `0.40 × 0.14 m` strips; proud `+0.04 m` niche boxes | **Change** | Instance square `brahmakanta` pilasters (`5.48 m` / `4.21 m`); cut recessed niches (`0.30–0.45 m`) sized by clear-storey fractions (`2.93 m` side + `makara-torana`, `4.28 m` guardian, `2.23 m` upper) |
| Cardinal windows (`dimensions.json`, `vimana.py`) | Lower `7.02 m` (`4.98–12.0 m`), upper `4.15 m`, stone bars | **Change** | Lower `5.74 m` (`0.92 × H_low`, `4.98–10.72 m`), upper `3.73 m` (`0.77 × H_up`); brown `4 × 8` framed mesh grille |
| `kumbha-panjara` | Not built | **Add** | Instance in every recess bay on both storeys (`3.72 m` lower, `2.79 m` upper) with flanking small relief panels |
| East front porch, stairs & parapets (`base.py` / hall code) | Flat porch box, plain stair, continuous hall roof | **Change** | Add double-curved ribbed `kodungai` porch eave (3 stepped planes), 17-step front stair with `surul`/lion balustrades & under-arch, split smooth `mahamandapa` front parapets, and 2-opening orange-plastered `ardhamandapa` `shukanasa` |
| Tier count & taper (`tower.py`) | 13 tiers, `z = 20.22–51.55 m`, parametric `total_height` | **Keep** | Keep 13 tiers and parametric `total_height` |
| Tier shrines & Tier 1–2 `bhadra` (`tower.py`, `shapes.py`) | 5 identical `aedicule()` prisms/tier; no hatch/`mahanasika` | **Change / Add** | Instance 5 profiles (`K`, `K_s`, `S`, `P`, `B`) matching `5/7/7/5` rhythm (`T1: K–P–B–P–K`; `T2–3: K–S–K_s–B–K_s–S–K`; `T9–13: K–S–B–S–K`) + recessed inner wall/`kapota`; add Tier 1 hatch + Tier 1–2 `mahanasika` (and east Tier 2–3 `mahanasika` + figure frieze) |
| Corner Nandis, neck, dome, finial (`tower.py`) | Nandis `1.30 m` too far back; smooth neck/dome; 4 boxy cardinal gables | **Change / Add** | Move Nandi heads to capstone corners (`~0.5–0.6 m` gap); add 4 cardinal neck niches, 8 dome ribs, sculpted cardinal `mahanasika`s + **4 diagonal `kudu`s**; refine `3.35 m` `stupi` |
| Granite shader (`materials.md`) | Flat `granite` / `granite-dark` | **Add** | Per-block ashlar tinting (`#b7ab9f`–`#615a56`), dark ledge/drip stains (`#513a25`–`#2a1b12`), inscribed `jagati`/`kantha` normal maps |

---

## 8. Remaining Open Gaps and Unresolved Conflicts

1. **`upapitha` / `adhishthana` height split (`2.10 + 2.88 m` in photos vs `1.40 + 3.58 m` in V):** Total `4.98 m` agrees, but all W/S/N photos show the `upapitha` cornice above `1.65 m` adults (`~2.10 m`), conflicting with V's `1.40 m`. Needs Pichard 1995 or a tape measurement to explain V's datum.
2. **`mid_cornice_z` vs interior upper floor:** Projective wall fit puts mid-entablature at `z = 11.22–13.36 m` vs `dimensions.json`'s `[12.60, 14.05]` (`13.2 m` upper passage floor).
3. **Total height (`63.40 m` vs `~60.07 m`) & Tripurantaka count (`34` vs `20`):** B's `63.40 m` vs V's `~60.07 m` (`H` "slightly under 60 m"), and `H`'s 34 Tripurantakas vs 20 vimana niches (plus per-niche poses), remain unpublished/unresolved.
4. **Individual tier heights & Tiers 6–8 `S` vs `P` details:** No opened source prints per-tier measured heights; Tiers 6–8 narrow roof ridges approach photo resolution limits.
5. **Dakshinamurti shrine detailed mouldings:** Edge and stair visible in `tower-corner.jpg` and `vimana-south-wall-dakshinamurti.jpg`, but its own moulding dimensions and 21-step stair layout are not measured in this spec.
