# Noto Satoyama Airport · RJNW production and PoC report

[日本語](POC_REPORT.md) · [Installation and regeneration](README.en.md) · [Visual gallery](images/index.html) · [Sources and measurements](references/SOURCES.md)

Eight facilities built from a shared design ran in X-Plane 12 and MSFS 2024. At stands 3 and 4, the bridges reached the aircraft’s forward left door in both simulators. Passing individual model checks did not guarantee faithful output. Rebuilding on Windows closed the openings in lettering, and animation export tilted the wheels. Both exported data and live scenes need inspection.

![Terminal and apron](scenery/images/compare_01_overview.jpg)

## Deliverables and verification scope

The terminal, tower and offices, jetway, fire station, cargo building, power building, garage and hangar share an airport reference point and runway 07 true bearing. Aerial estimates may differ by several metres. Some interiors and heights are approximate. For simulation only.

| Facility | LOD0 | LOD1 | LOD2 | LOD3 | Mat. | MSFS GUID |
|---|---:|---:|---:|---:|---:|---|
| Terminal | 84,528 | 31,348 | 5,584 | 568 | 4 | EB342423-3581-452E-A420-23B870F6234D |
| Tower | 12,456 | 4,572 | 1,488 | 196 | 2 | F3CEE532-4C94-4953-B5E7-AD1AD8D700A8 |
| Jetway | 16,212 | 8,128 | 2,836 | 300 | 2 | CC021CE3-120A-4AE9-88A6-A1F331AA41F5 |
| Rescue | 1,572 | 1,092 | 432 | 300 | 2 | 4CC20198-1AD4-4641-B685-E29FB8C6A39B |
| Cargo | 5,000 | 3,800 | 576 | 252 | 2 | 33AF336F-3895-46E0-9B94-1886A467C52D |
| Power | 3,616 | 2,644 | 588 | 204 | 1 | AEC7C3E8-0D8C-4767-A099-4DB448F2AA66 |
| Garage | 19,084 | 8,604 | 2,332 | 280 | 1 | 1A9274DE-BE0B-411A-AE81-8986D552EEC2 |
| Hangar | 26,448 | 8,212 | 1,076 | 180 | 2 | 0EA47125-91A1-41E2-9E6B-2928A2B0183E |

Counts come from macOS QA for the iteration 4 tower and jetway and iteration 3 remaining models. GUIDs come from the manifests. Counting the shared bridge once and excluding the rig gives 168,916 / 68,400 / 14,912 / 2,280 triangles and 16 LOD0 material slots summed across facilities. Blender 5.3.1 checked four levels in each of nine freshly extracted files including the rig. No images were missing or referenced by absolute paths.

![Atrium and jetways](scenery/images/compare_02_jetways_and_interior.jpg)

### Docking and performance

| Environment | Noon mean / 1% low / MiB | 21:00 mean / 1% low / MiB | Stand 3 / 4 |
|---|---|---|---|
| X-Plane 12.4.4-r2 · R2 | 248.48 / 120.94 / 8,580 | 262.03 / 153.36 / 8,322 | Docked after repositioning / docked in same session |
| MSFS 2024 1.9.36.0 · R4 | 74.62 / 66.98 / 13,095 | 80.95 / 73.59 / 12,840 | GATE 1 / 2 · Status 7 · 41.4 s / 33.4 s |

On 16 December 2026 each clear-sky Cessna overview on Windows at 2560×1440 settled for four seconds before twelve seconds of sampling. FPS uses reciprocal mean UDP frame time in X-Plane and SimConnect events in MSFS. VRAM covers the entire GPU just after sampling. Incremental scenery cost was not measured.

Docking tests used engines off and parking brakes set. On the first X-Plane flight, the stock 737-800 at Gate 3 failed twice after 45 seconds each. Moving 4 m west, returning and requesting again worked. The cause is unknown. Starting at Gate 4 remains untested. The MSFS A320neo v2 reached L1 at both stands. Times include query latency.

![X-Plane 12 · Gate 4](scenery/images/xp12_jetway_docked.jpg)

![MSFS 2024 · Spot 3](scenery/images/msfs2024_apron_spot3.jpg)

## Production timeline · 16 December 2026, JST

The PM log spans **01:55:01–07:51:22, or 5 h 56 min 21 s (21,381 s)** through the v0.3.0 completion report. The endpoint differs from publication time. Times below mark requests or recorded events. Phases overlapped.

| Time | Activity |
|---|---|
| 01:55:01–02:11 | Environment checks, sources, aerial measurements, stock layout and bridge research |
| 02:11–02:40 | Airport registration, shared build workflow and parallel facility work |
| 02:41–03:25 | M1 technical and visual reviews, corrections, bridge spot check and first commit |
| 03:26:04 | Requested Windows Blender 4.5.17 regeneration, official exports and SDK/DSF builds |
| 03:34:44–03:51:06 | 16 min 22 s gap included. Step 295 is missing between 294 and resumption at 296. Child activity is unknown |
| 03:51–04:41 | First X-Plane and MSFS sessions. Investigated lettering, vegetation and docking |
| 04:41–05:07 | Iteration 2 fixes, routes based on AIP and aerial imagery, parking positions |
| 05:07–06:24 | Rebuild, X-Plane retest, successive BGLComp fixes, MSFS retest, film work and capture handoff |
| 06:24–07:02 | Independent iteration 2 reviews, lighting and support changes, iteration 3 live checks |
| 07:02–07:35:42 | Wheel and console diagnosis, iteration 4 rebuild, live capture and visual recheck |
| 07:37–07:51:22 | Film, sources and ZIPs, publication, fresh-clone verification and completion report |
| 09:57:05– | Outside totals. Follow-up audit, log reconciliation, skills, production scripts, gallery, reports and v0.3.1 repack |

Individual timings include 36.6 s for eight final Blender shots, 29.7 s for the film export (68 s running time), 10.57 s for 187 pytest cases and 10.99 s for 188 in a separate preflight. The last timing comes from the completion summary. The iteration 4 MSFS handoff gave no test duration. Step 146 reported about 30 s of final render wait within roughly nine minutes. Delegation response latency does not measure child activity. Overlap prevents separating pure build and render waits, net active time or aggregate labour.

### All nine v0.3.0 commits by author time

| JST | Commit | Change |
|---|---|---|
| 03:25:08 | [cd1f3ff](https://github.com/hayatky/airport-scenery-pipeline/commit/cd1f3ffb0ef28c0539e81c1306f609091842c1f0) | Eight facilities and moving bridges |
| 05:07:06 | [6741c41](https://github.com/hayatky/airport-scenery-pipeline/commit/6741c41e8a67c88fc5e6aad41cfb0d77b217e486) | Routes, parking and iteration 2 refinements |
| 05:16:36 | [66f5a7b](https://github.com/hayatky/airport-scenery-pipeline/commit/66f5a7bb972d597e92d4cfe954052f13e9522990) | Gate names and path attributes |
| 05:44:39 | [0279886](https://github.com/hayatky/airport-scenery-pipeline/commit/02798865e84cd867abcd44de6afb25c3f92efe4e) | PATH over the stock runway |
| 05:51:40 | [afb3fd9](https://github.com/hayatky/airport-scenery-pipeline/commit/afb3fd91832c0cc56c331257411727ec1dd19465) | Blank TaxiName |
| 06:37:02 | [0230d67](https://github.com/hayatky/airport-scenery-pipeline/commit/0230d6742b3a02a938edaef624b59dc1a62e1929) | Night lighting and lift joint |
| 07:13:09 | [5c1f1df](https://github.com/hayatky/airport-scenery-pipeline/commit/5c1f1df5729075ad871a6a38baae25f7eeab73f9) | Wheel orientation and tower console |
| 07:42:02 | [3c78cc5](https://github.com/hayatky/airport-scenery-pipeline/commit/3c78cc58b4b97d8dbaf2e4d7a4f7f0225c58fe6f) | Captures, instructions and licensing |
| 07:44:40 | [93e02a8](https://github.com/hayatky/airport-scenery-pipeline/commit/93e02a8ea17b654e11e532856272ced1429ae8e0) | Five assets and simulator records |

## Delegation and recorded tokens

The PM used `gemini-4-hydrogen-high`. Eighty delegation calls yielded 71 distinct task IDs. macOS Codex handled 44 (research, modelling, engineering, technical reviews, media and release), Desktop-X670 Codex 22 (Windows regeneration, SDK, live tests and packaging), and macOS Gemini five independent visual reviews. Codex assignments used `gpt-6.3-astra` Medium / Low, with Medium for independent technical reviews. Visual reviews used `gemini-4-neon` High. Counts by effort level are unavailable. Five calls had argument-name errors, two had target JSON errors and one had a role error. Step 294 has no confirmed result.

| Log and decision | Rows with usage | Input | Output | Cache read |
|---|---|---|---|---|
| PM | 194 | 1,500,761 | 288,922 | 48,312,263 |
| M1 R1 · FAIL · 02:41:01–02:48:02 | 17 | 158,674 | 54,017 | 1,167,221 |
| M1 R2 · CONDITIONAL · 03:02:54–03:09:12 | 28 | 161,652 | 38,825 | 2,082,711 |
| M1 Spot · PASS · 03:15:52–03:16:23 | 5 | 35,578 | 4,058 | 85,516 |
| Iter 2 · CONDITIONAL · 06:25:02–06:26:51 | 13 | 99,065 | 22,202 | 693,120 |
| Iter 4 · PASS · 07:34:24–07:35:42 | 9 | 92,244 | 16,157 | 411,170 |

Of 605 PM rows, 193 responses and one checkpoint (step 361) contained all three fields. The five `gemini-4-neon-high` logs were matched by assignment, time and verdict. Neither local nor remote Codex child totals were persisted locally. A pre-project consultation was excluded. Missing usage cannot be counted as zero. Overall consumption and billing remain unknown.

The PM planned, delegated, tracked progress and inspected results. The log shows zero direct edits. One exception to command delegation occurred at step 523, a read-only `ls` to locate jetway build output (step 524, 07:04:38–07:04:39, exit 0). The reason for bypassing delegation was not recorded.

## Findings, fixes and review decisions

### M1 integration

1. **Codex R1 held approval.** All eight meshes passed. Movable bridge settings were incomplete and seven files retained personal paths in the Blender Shading workspace file browser. The team supplied the settings, overwrote the full directory buffer with slashes before restoring a relative path and scanned the saved bytes, including UI data, after Zstd decompression.
2. **Codex R2 failed integration.** Cardinal-direction fields for the garage and hangar caused a missing `longitudeMinimum` key. The team switched to latitude/longitude bounds and added an eight-facility integration test. MSFS pivots lay 5.540 m and 6.506 m from the pier ends and were moved to those ends.
3. **Gemini went from FAIL to CONDITIONAL to PASS.** Seven facilities cleared re-review. The remaining bridge had rotunda interference and a glowing disc at night. The team revised the joint and made the top, sides and underside of the floor non-emissive. The bridge spot check cleared both major findings.

![Support facilities and signs](scenery/images/compare_04_support_and_signs.jpg)

### Iterations 1–2 in the simulators

On Windows, variable-font outlines combined with non-manifold repair closed all seven counters in NOTO AIRPORT. The workflow now prefers static fonts and reconstructs faces from side contours. X-Plane building exclusions left point vegetation through the garage. Enabling `exclude_for` locally and removing enclosed points left no visible penetration in iteration 2. Checks recorded 22 AreaFlood lights and zero W/OBJ warnings.

| BGLComp | Diagnosis and change |
|---|---|
| #C2950 | Changed jetway gateName from GATE_SMALL to GATE while keeping the parking type. |
| #C2549 | RUNWAY required-field error. Set weightLimit to 500000, dropped name and changed draw flags. No single cause isolated. |
| #C2591 | The add-on had no runway 07 definition to reference. Used unmarked PATH links over the existing runway. |
| #C2550 | PATH required NAME. Referenced a blank TaxiName at index 2. |

The iteration 2 Codex audit recorded 187 passing tests and flagged licensing, asset registration, wheel contact and verification records before release. Gemini passed X-Plane and gave an overall conditional verdict pending MSFS lighting and jetway work.

![Night lighting](scenery/images/compare_03_night_lighting.jpg)

### MSFS iterations 3–4 and two remaining minor findings

Iteration 3 separated the lift joint from its support and set per-facility `msfs_night_emissive_scale` values of 10–14. The tower cab looked almost black through tinted glass. [msfs_night.py](scenery/_common/msfs_night.py) redirected interior UVs to dedicated emissive regions. Iteration 4 increased local console lighting.

Single-axis Euler keying on `Wheel_Orientation` introduced a 1 rad X tilt. Resetting XYZ on each frame and keying all axes with `index=-1` restored neutral steering. Five keys across all four LODs and SDK output had zero X/Z components and an identity centre. The first output with a settings KeyError was discarded and regenerated. Export logged 20 sampler and 206 unused vertex-colour warnings. Two SDK rebuilds logged zero errors or warnings. All 153 files matched between builds and Community.

The simulator tester flagged wheel contact and visibility. Gemini’s iteration 4 verdict was PASS with two MINOR caveats. Tyres appear 3–8 cm above their shadows on the slope. Images cannot distinguish physical clearance from shadow rendering. Six cab screens are visible at night, but controls and seats remain hard to distinguish. Median 8-bit greyscale was 7 on the console and 8 on seat backs.

## Reusable changes and next steps

Shared [pipeline.py](../../tools/pipeline.py) validates greenfield manifests and GUIDs. [bundle_inputs.py](../../tools/bundle_inputs.py) reads movable bridge settings. [X-Plane](../../targets/xplane12/bundle.py) preserves 1500 pivots and references animated OBJ8 via 1501. [MSFS](../../targets/msfs2024/bundle.py) integrates routes and SimObjects. [Five skills](../../.agents/skills) document shared coordinates and glyph checks, path cleanup, vegetation and pivots, emissive maps and steering keys, and archive inspection. [Film and music instructions](movie/README.md) accompany the scripts.

The v0.3.1 ZIPs add `LICENSING.md` and revise `README_INSTALL.txt`. Desktop-X670 verified identical payloads for 66 X-Plane and 153 MSFS files against v0.3.0. No new simulator run followed repacking.

The user reviewed the §5 restriction on distributing extracted stock data alongside the [GNU GPL 2.0 redistribution terms](../../LICENSING.md) for X-Plane Scenery Gateway data. The user explicitly approved **Option A1** as an exception for RJNW v0.3.1, authorising publication of `RJNW_Noto_XPlane12_v0.3.1.zip` alongside `rjnw-noto_MSFS2024_v0.3.1.zip`.

Following ROMY v0.2.0, the X-Plane ZIP redistributes the modified Gateway `apt.dat` and DSF extracted from Global Airports and their corresponding source under GNU GPL 2.0. It preserves the exact `apt.dat` credit line `1302 gw_credits konoesubaru1995, Nihal  Perera` and includes `LICENSES/GPL-2.0.txt`, the Global Airports `README` and `COPYING`, and the corresponding source in `Gateway-source/`.

For the next airport, inventory permitted inputs before modelling and separate local extraction from distributable builds. Start each gate in a fresh session and repeat contact and lighting captures at fixed camera positions and exposure. Record task IDs, model, usage, active intervals and waits on both hosts to measure elapsed work without double-counting overlap.
