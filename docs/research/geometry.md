# Geometry of the Brihadeeswarar temple, Thanjavur

Machine-readable values are in `blender/dimensions.json`. This file explains where they come from, where sources disagree, and what is missing.

## How to read the labels

- **measured**: printed in a source I opened. It is only as good as that source; most books round from feet.
- **derived**: computed from printed figures, or scaled from an opened plan or OpenStreetMap (OSM).
- **approximate**: an estimate, usually from photo proportions. The JSON note says how.

Axes follow `docs/PLAN.md`: +X is the direction the temple faces, +Y is temple north, z = 0 is the courtyard floor, origin is the vimana centre.

## Sources opened

| Key | Source |
|---|---|
| V | [Venkataraman 1985, *Rajarajesvaram*](https://archive.org/details/flEe_rajarajesvaram-the-pinnacle-of-chola-art-by-b.-venkata-raman-mudgala-trust-madras), pp. 79-117, with ground plan and base section |
| B | [Balasubrahmanyam 1975, *Middle Chola Temples*](https://archive.org/details/MiddleCholaTemplesRajarajaIToKulottungaIAd9851070), pp. 16-31; passes on Archaeological Survey (ASI) measurements |
| S | [Somasundaram 1935, *The Great Temple at Tanjore*](https://archive.org/details/dli.rmrl.010066), pp. 6-13, with a dimensioned site plan |
| A | [Sivaramamurti, *The Great Chola Temples* (ASI)](https://archive.org/details/greatcholatemple00siva) |
| H | [Branfoot, Sahapedia](https://sahapedia.org/the-chola-temples) |
| G | [Indian Geotechnical Conference 2020 paper](https://www.igs.org.in/storage/proceedings-uploads/TH-07-001-160523075043.pdf) |
| O | [OpenStreetMap](https://www.openstreetmap.org/way/120390896) via Overpass. (c) OpenStreetMap contributors, ODbL 1.0. Attribution must ship with the model |
| M | [ASI site-map board](https://commons.wikimedia.org/wiki/File:%22A_Illustrated_Site_Map_of_the_The_Big_Temple%22.JPG), photo |
| P | Wikimedia Commons photos, listed one by one in the JSON |

**Not obtained:** Pichard's *Tanjavur Brhadisvara* (1995). It is the standard survey and no scan was found. UNESCO pages refused automated access. Nothing here is taken from either.

## Axis

The temple does not face true east. It faces about **20 degrees north of east** (azimuth about 70). The OSM side walls give 19.8 and 19.9 degrees and the line from vimana to Nandi gives 20.3. Satellite imagery, viewed separately, shows the same.

H prints an "18-degree deviation south from exact east". The size roughly agrees; the direction contradicts both the map and the imagery. I used the map.

Build in temple axes as the plan requires. The 20.05 degree rotation matters only for sun direction: early sun reaches the front from the right of someone looking out from the porch, except near midsummer when it is almost on axis.

## Vimana height

| Figure | Source | What it is |
|---|---|---|
| 57.91 m | Fergusson, quoted in B | 190 ft, older estimate |
| 59.82 m | IGNCA, quoted in G | datum not stated |
| "slightly under 60 m" | H | datum not stated |
| 60.96 m | A | a round 200 ft |
| **63.40 m** | B (63.41 also printed) | ASI re-measurement during cleaning, **courtyard floor to top of finial** |
| 65.84 m | S | "about 216 feet"; the origin of today's 66 m |

About 70 m appeared only in search summaries of popular pages, with no datum.

**Chosen: 63.40 m.** It is the only figure with a stated method and both end points.

Why the others differ is partly inference. 63.40 less the 3.35 m finial is 60.05 m, so the 60 m figures probably leave the finial out. I found no text that says this. No datum explains 66 m.

There is a real doubt. V prints 36.5 m for the "pyramid". If that runs to the top of the dome, the total is 20.22 + 36.5 + 3.35 = 60.07 m including the finial. My photo reconstructions gave 52 to 66 m, too loose to decide. Keep the total as one parameter, so that switching to about 60 m is easy.

## Vimana

**Base and walls (V; checked against its plan)**

| Part | Value |
|---|---|
| Lower base (upapitha) | 30.17 m square, 2.10 m high (photo-matched; printed 1.40 m) |
| Upper base (adhishthana) | 26.21 m square, 2.88 m high (photo-matched; printed 3.58 m) |
| Outer wall face | 24.36 m square, 15.24 m high |
| Outer wall inner face | 17.98 m |
| Inner wall outer face | 14.63 m |
| Sanctum | 7.77 m square |
| Wall thickness (derived) | outer 3.19, passage 1.675, inner 3.43 m |

Sanctum floor is at 4.98 m and the wall top at 20.22 m. The passage is 1.68 m wide in V and 1.88 m in B; 1.675 closes the sum.

**Floor level conflict.** V and B also give "almost 6.0" and "6.1" m for the ardhamandapa floor. I used 4.98 m throughout. The plan shows about 20 risers on the side stairs, and the 21-step Dakshinamurti stair then has 0.24 m risers.

**Ambulatories.** The lower passage has 15 chambers plus the entrance bay, separated by 0.46 m sills, with three large Shiva figures and the murals. The upper passage carries 81 carved dance panels, with 27 left blank. Its floor height (13.2 m) is an estimate from the storey split in a photo.

**Getting between levels.** No opened scholarly text describes this. The published plan shows a hatched block with a stepped edge in the south-west part of the ardhamandapa. I read it as the stair. A [visitor blog](https://meghasen.in/temple-tales/thanjavur-big-temple-some-lesser-known-facts/) (last resort) says one steep flight beside the sanctum leads up. The dog-leg layout in the JSON is my own.

**Lingam.** Diameter 1.66 m, pedestal 5.44 m (V; the plan scales to 4.9). Height 3.95 m (H), "more than 3.66" (A). Whether 3.95 is measured from the floor or the pedestal is not stated.

**Hollow interior.** V says a flat roof covers the cell and the hollow tower rises above it. A photo captioned as the inside of the main tower shows a square shaft with ledges, rounding to a circle, with openings low in its walls. I modelled it open. This is unresolved.

**Tiers.** 13 (V, B); S and H count 14. No source gives tier heights. Mine come from proportions in the east photo, scaled to fit the total, with a straight taper from 23.9 to 7.77 m.

**Top.** Capstone 7.77 m square (one block by tradition; several pieces per H). Eight Nandis, 1.98 x 1.68 m, two at each corner. Octagonal neck 3.2 m and dome 5.3 m high (both estimated). Finial 3.35 m (B); 3.66 and 3.80 are older figures.

## Niches

Positions come from the plan bays; the west photo confirms six niches per storey on that face. Lower storey, read clockwise as V lists them:

- **East, south end:** Lingodbhava
- **South, from the east:** Bhikshatana, Virabhadra, guardian, guardian, Dakshinamurti (added shrine), Kalantaka, Nataraja
- **West, from the south:** Harihara, Lingodbhava, guardian, guardian, Chandrasekhara without halo, Chandrasekhara with halo
- **North, from the west:** Ardhanarishvara, Gangadhara, guardian, guardian, Pashupata or Virabhadra, Alingana form
- **East, north end:** standing Shiva

The upper storey repeats Tripurantaka. H counts 34 of these; my layout has 20 niches, so the remainder is a gap.

Front hall: Ganesha, Vishnu with consorts and Gajalakshmi on the south; Bhairava, Durga and Sarasvati on the north.

## Halls and stairs

- **Ardhamandapa.** Four pillars 0.88 m square. Side doors about 1.55 m clear, east door about 2.35 m (all scaled from the plan).
- **Side stairs.** Two flights each side, with a landing at 2.10 m (photo-matched base split; 1.40 m by the printed one). The south door is Vikrama Cholan tiruvasal. V calls the north door Anukkan; B offers that only as a presumption.
- **Mahamandapa.** Six by six pillars (B). Walls are 11th century but the hall was left unfinished, collapsed in part and was closed later. No opened plan shows its inside, so the hall split, grid spacing and ceilings are estimates.
- **Porch.** Two steps in plan, 17 m then 10 m wide (O). Floor about 4.5 m, estimated. Front stair 10.7 m long, 4.1 m wide, about 16 risers.
- **Printed length conflict.** V and B say the whole platform is 54.86 m long. The vimana alone is 30.17 m, and OSM and the 1935 plan both show about 89 m overall. The figure matches the halls alone (54.3 m).

## Court, cloister and gates

- **Enclosure.** 240.79 x 121.92 m (V, B); the 1935 plan gives 792 x 400 ft; OSM 243 x 121. The vimana is at the centre of the rear square (H, O).
- **Courtyard conflict.** Many books, including V, print 152.4 x 76-77 m (500 x 250 ft). The 1935 plan and OSM show about **228 x 109 m** clear. I used the larger. Building the printed figure would leave no room for the shrines.
- **Cloister.** Two pillar rows. V gives a 9.14 m wall, B 6.10 m. Both fit: 6.10 m to the roof plus V's 3.0 m outer parapet. Cornice at 3.81 m. The north side is single-storeyed. Pillar spacing 2.13 m is from a photo.
- **Rajarajan gopuram.** x 169.0 to 185.5, 25.6 m wide, three tiers. Height 20.5 m is a photo estimate.
- **Keralantakan gopuram.** x 240.4 to 258.0, 29.5 m wide, five tiers, 27.43 m high (S, "90 feet").
- **Between them.** 55 m clear. V and B say about 100 m, which does not match O or S.
- **Maratha entrance.** x 272.6 to 282.6, scaled from the 1935 plan. Height and arch are photo estimates.
- **Fort wall.** V says 15 m outside the enclosure and B 6.1 m. OSM shows about 35 m on the south. I used OSM.
- **Moat.** Averages 15 m wide (V). The south side is now the Grand Anaicut canal, about 26 m wide. It is filled at the entrance, level with the temple floor.

## Nandi, mast and altar

- **Nandi.** 3.66 high, 5.94 long, 2.59 m wide. Centre at x = 119. Bull and pavilion are 16th century; the Chola Nandi is by the south cloister (H).
- **Pavilion.** 12.3 m square (O), 16 pillars (V). V puts it 18 m from the main temple; OSM shows 29 m from the stair foot.
- **Mast.** x about 108.5, about 11 m tall, from a photo.
- **Altar.** No source or photo I opened confirms a separate altar. The JSON entry is a placeholder.
- **Platform.** The 1935 plan shows a raised platform under Nandi and mast, x 72 to 142.5. Its height (0.45 m) is estimated.

## Subsidiary shrines

Footprints are from OSM and agree with the 1935 plan within a few metres.

| Shrine | Centre (x, y) | Era | Notes |
|---|---|---|---|
| Amman | 102.6, 29.0 | Pandya, 13th c. | faces south |
| Subrahmanya | -22.6, 45.1 | Nayaka | 16.76 m tower (S); tower base width conflicts |
| Chandikeshvara | 9.5, 27.8 | Chola | mislabelled "Perumal temple" in OSM |
| Ganesha | -37.7, -24.2 | Maratha, 1801 | |
| Karuvurar | -36.4, 16.6 | modern, about 1905 | |
| Nataraja hall | 150.3, 41.6 | Maratha, 1802 | |
| Varahi | about 69, -44 | modern | position within 15 m only, from M |
| Dakshinamurti | -4.2, -14.5 | later addition | 21 steps, against the south wall |

The JSON marks Amman as `unknown`, because the era list has no Pandya value.

## Fit checks

| Check | Result |
|---|---|
| Sanctum + 2 inner walls + 2 passages + 2 outer walls | 24.36 m, matches (thicknesses are derived from the same figures) |
| Plan scale tested on six printed widths | 0.0308 to 0.0319 m per pixel, about 2% scatter |
| 1.40 + 3.58 + 15.24 | 20.22 m, matches V |
| Walls + tiers + neck + dome + finial | 63.40 m; tiers were scaled to make this close |
| Nandi against centre of the front square | 119.2 against 120.4 m |
| Shrines inside the court | all inside |
| Footprint overlaps | none between separate buildings. The side stairs and Dakshinamurti shrine touch the vimana base, as they should |

## Gaps, most important first

1. Total height: 63.4 or about 60 m.
2. The stair between the two passages, and all upper-floor levels.
3. Whether the sanctum is open to the tower.
4. Inside of the mahamandapa: grid, ceilings, dividing wall, door sizes.
5. Porch floor level (photo solutions run from 3.4 to 4.5 m).
6. Tier heights, neck and dome sizes.
7. Rajarajan gopuram height, and both gate passages.
8. Ground levels outside the courtyard, and moat depth.
9. Floor heights and door widths of the smaller shrines; Varahi's position.
10. Sizes of the side entrances and corner shrines of the cloister.

Pichard's book would settle most of these. It is the best next purchase or library request.
