# Noto Satoyama Airport (RJNW / NTQ)

[日本語](README.md) | **English**

Explore Noto Airport in Ishikawa, Japan, from the terminal entrance through the concourse to the two moving passenger boarding bridges at stands 3 and 4. The scenery supports X-Plane 12 and Microsoft Flight Simulator 2024. For simulation only. Do not use for real-world navigation.

[Sources and measurements (Japanese)](references/SOURCES.md) · [Coordinates](scenery/coords.json) · [Jetway design](scenery/jetway/README.md) · [Licensing](../../LICENSING.md)

## Installing v0.3.0

Quit the simulator and disable any conflicting RJNW add-ons before installation.

- **X-Plane 12** — Extract `RJNW_Noto_XPlane12_v0.3.0.zip` and copy `RJNW_Noto` into `Custom Scenery`. Start X-Plane once and quit. In `Custom Scenery/scenery_packs.ini`, move `SCENERY_PACK Custom Scenery/RJNW_Noto/` above `SCENERY_PACK *GLOBAL_AIRPORTS*`.
- **MSFS 2024** — Extract `rjnw-noto_MSFS2024_v0.3.0.zip` and copy `rjnw-noto` to the active Community folder. Check for `Community/rjnw-noto/manifest.json` and restart.
- **Blender** — Extract all of `RJNW_Scenery_Blender_Sources_v0.3.0.zip`. Keep each `packed` directory beside its model. Open `RJNW_Jetway_Rig.blend` to edit the animation.

## Architecture and placement

AIP Japan gives the airport reference point as 37.2933333° N, 136.9622222° E (WGS84), field elevation as 718 ft (218.9 m) and the true bearing of runway 07 as 66.77°. Roof centres estimated from Geospatial Information Authority of Japan aerial imagery may be off by several metres. Some building functions and heights are estimates.

| Facility | Features | LOD0 triangles | Materials |
|---|---|---:|---:|
| Terminal | Main roof, skylight, entrance canopy, interior and fixed piers | 84,528 | 4 |
| Tower and offices | Shaft, glazed cab and administration building | 12,456 | 2 |
| Jetway | Rotunda, telescoping tunnels, hood and bogie | 16,212 | 2 |
| Fire station | Vehicle bays and openings | 1,572 | 2 |
| Cargo | Eastern building and canopy | 5,000 | 2 |
| Power | Western utility building | 3,616 | 1 |
| Garage | Vehicle storage and fuel facilities | 19,084 | 1 |
| Hangar | Roof sections and doors by the aviation school | 26,448 | 2 |

The macOS models (iteration 4 tower and jetway, iteration 3 for the other six facilities) total 168,916 / 68,400 / 14,912 / 2,280 triangles at LOD0–3, with 16 materials summed across LOD0. The shared bridge counts once. The animation rig is excluded from the totals. Blender 5.3.1 opened all nine files, including the rig, in a fresh extraction of the ZIP. All four LODs passed inspection with no missing images or absolute image paths.

## Simulator tests on 16 December 2026 (X-Plane iteration 2, MSFS iteration 4)

| Simulator | Noon FPS / VRAM | 21:00 FPS / VRAM |
|---|---:|---:|
| X-Plane 12.4.4-r2 | 248.48 / 8,580 MiB | 262.03 / 8,322 MiB |
| MSFS 2024 1.9.36.0 | 74.62 / 13,095 MiB | 80.95 / 12,840 MiB |

Each 2560×1440 overview on Windows used a Cessna under clear skies, with four seconds to settle and twelve seconds of sampling. X-Plane FPS is the reciprocal of the mean frame period sampled over UDP. MSFS FPS comes from SimConnect events. VRAM covers the entire GPU immediately after sampling. These figures do not isolate scenery overhead. The 1% lows at noon and 21:00 were 120.94 and 153.36 FPS in X-Plane and 66.98 and 73.59 FPS in MSFS.

- **X-Plane** — With the default 737-800 parked, engines off and parking brake set, Gate 3 failed to reach L1 in two 45-second attempts on the first flight after startup. Moving the aircraft 4 m west, returning it to its stand and requesting the bridge again worked. Gate 4 connected without repositioning later in the session. A cold start at Gate 4 remains untested. Both bridges use the default apt.dat 1500 pivot records. The test did not isolate the cause of the startup issue.
- **MSFS** — With the A320neo v2 parked and engines off, the jetways reached L1 at stands 3 and 4. Status 7 was first observed after 41.4 and 33.4 seconds respectively, including query latency. From pavement level on the sloping apron, a strip of daylight separated the tyres from their shadows at rest, during extension and after docking. The apparent 3–8 cm is a visual estimate. The images cannot establish physical clearance or separate it from shadow rendering.
- **Night lighting** — Six screens were visible in the dim tower cab, but the controls and seats were difficult to distinguish through the glass. The median 8-bit greyscale values in the MSFS control panel and seat-back regions were 7 and 8. In the iteration 4 Cycles simulation (768×432, eight samples), the two exterior views and one interior view had full-frame means of 65.63, 45.61 and 124.78. The framing and lighting differ from the simulator.

## Screenshots and film

`RJNW-PV.mp4` (68 seconds, 1080p60) identifies each Blender render and simulator capture. The separate soundtrack is `RJNW-Theme.wav`.

![X-Plane daytime overview](scenery/images/xp12_overview_day.jpg)

![X-Plane stand 4](scenery/images/xp12_jetway_docked.jpg)

![MSFS stand 3](scenery/images/msfs2024_apron_spot3.jpg)

![MSFS entrance at night](scenery/images/msfs2024_clock_night.jpg)

[All 14 screenshots](scenery/images)

## Development notes

The proof of concept began at `2026-12-16T01:55 JST`. Rendering the eight Blender shots for the film took 36.6 seconds in total. Agents split facility modelling, simulator exports and live testing. The available records do not separate overlapping work from time spent waiting for builds or renders, so active hours remain unreported.

[Shared input checks](../../tools/bundle_inputs.py) validate jetway settings. The [X-Plane exporter](../../targets/xplane12/bundle.py) preserves the stock pivot locations and assigns an animated OBJ8. The [MSFS exporter](../../targets/msfs2024/bundle.py) integrates a SimObject. Iteration 2 views showed no trees through the garage roof. Using unmarked PATH links with a blank TaxiName over the existing runway resolved MSFS compiler errors. Two SDK rebuilds reported zero errors and warnings. SHA-256 hashes matched for all 153 files deployed to Community.

See the [Windows regeneration and export commands](README.md#windows-での再生成) for Blender 4.5.17 LTS, uv and the required exporters. Sign geometry varies with the Japanese font installed.

## Credits and licensing

Noto Satoyama Airport © hayatky. Original models, images, documentation and music synthesized in Python are licensed under CC BY-SA 4.0. Original code, including the music generator, is GPL-3.0-or-later. The modified X-Plane Scenery Gateway airport definition and DSF are distributed under GNU GPL 2.0. See `RJNW_Noto/Gateway-source/` in the X-Plane ZIP for the corresponding source and change notices.

```text
1302 gw_credits konoesubaru1995, Nihal  Perera
```
