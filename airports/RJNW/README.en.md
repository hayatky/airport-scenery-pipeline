# Noto Satoyama Airport (RJNW / NTQ)

[日本語](README.md) | **English**

Explore Noto Airport in Ishikawa, Japan, from the terminal entrance through the concourse to the two moving passenger boarding bridges at stands 3 and 4. The scenery supports X-Plane 12 and Microsoft Flight Simulator 2024. For simulation only. Do not use for real-world navigation.

[Sources and measurements (Japanese)](references/SOURCES.md) · [Coordinates](scenery/coords.json) · [Jetway design](scenery/jetway/README.md) · [Licensing](../../LICENSING.md)

[PoC & Verification Report](POC_REPORT.en.md) · [Visual Gallery](images/index.html)

## Installing v0.5.0

Download the matching archive from [GitHub Releases v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) and check its [SHA-256](airport.json). Quit the simulator, move the previous installation aside and disable conflicting RJNW scenery.

- **X-Plane 12** — Extract `RJNW_Noto_XPlane12_v0.5.0.zip` and copy `RJNW_Noto` into `Custom Scenery`. For pavement in front of the terminal and under pier 4, copy `RJNW_ApronGap` alongside it. Launch once and quit. In `Custom Scenery/scenery_packs.ini`, place the optional `RJNW_ApronGap` above `RJNW_Noto` and both above `*GLOBAL_AIRPORTS*`.
- **MSFS 2024** — Extract `rjnw-noto_MSFS2024_v0.5.0.zip` and copy only `rjnw-noto` to the active Community folder. Confirm that `Community/rjnw-noto/manifest.json` exists before restarting. The tested package retains `package_version` 0.3.1 and `minimum_game_version` 1.9.37.

This release revises the lounge seats and flooring, skylight, cladding, shutters, tubular braces, handrails, column bases and night lighting. The XP12 export omits terminal faces fully enclosed by opaque parts.

We checked the H03 terminal and fixed piers by day and night in both simulators. In XP12 the terminal stayed visible from 455 to 545 m. Fine detail at long range and flicker across every frame remain unconfirmed. We tested the optional pavement with G03 only. In MSFS some braces blend into the daytime background, and the pavement and shutters remain dark at night. Both SDK builds finished without errors or warnings.

All 66 base XP12 files, the optional DSF and all 153 MSFS files match their respective test inputs by path and SHA-256. We did not repeat docking tests or rerun either simulator after repacking.

The [v0.3.0 Blender sources and media](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.3.0), model table and regeneration steps below describe the earlier models. See [v0.5.0 counts by facility](scenery/README.md) for the distributed files.

## Architecture and placement (v0.3.0)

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

## Simulator tests with v0.3.0 on 16 December 2026 (X-Plane iteration 2, MSFS iteration 4)

| Simulator | Noon FPS / VRAM | 21:00 FPS / VRAM |
|---|---:|---:|
| X-Plane 12.4.4-r2 | 248.48 / 8,580 MiB | 262.03 / 8,322 MiB |
| MSFS 2024 1.9.36.0 | 74.62 / 13,095 MiB | 80.95 / 12,840 MiB |

Each 2560×1440 overview on Windows used a Cessna under clear skies, with four seconds to settle and twelve seconds of sampling. X-Plane FPS is the reciprocal of the mean frame period sampled over UDP. MSFS FPS comes from SimConnect events. VRAM covers the entire GPU immediately after sampling. These figures do not isolate scenery overhead. The 1% lows at noon and 21:00 were 120.94 and 153.36 FPS in X-Plane and 66.98 and 73.59 FPS in MSFS.

- **X-Plane** — With the default 737-800 parked, engines off and parking brake set, Gate 3 failed to reach L1 in two 45-second attempts on the first flight after startup. Moving the aircraft 4 m west, returning it to its stand and requesting the bridge again worked. Gate 4 connected without repositioning later in the session. A cold start at Gate 4 remains untested. Both bridges use the default apt.dat 1500 pivot records. The test did not isolate the cause of the startup issue.
- **MSFS** — With the A320neo v2 parked and engines off, the jetways reached L1 at stands 3 and 4. Status 7 was first observed after 41.4 seconds at GATE 1 (stand 3) and 33.4 seconds at GATE 2 (stand 4), including query latency. From pavement level on the sloping apron, a strip of daylight separated the tyres from their shadows at rest, during extension and after docking. The apparent 3–8 cm is a visual estimate. The images cannot establish physical clearance or separate it from shadow rendering.
- **Night lighting** — Six screens were visible in the dim tower cab, but the controls and seats were difficult to distinguish through the glass. The median 8-bit greyscale values in the MSFS control panel and seat-back regions were 7 and 8. In the iteration 4 Cycles simulation (768×432, eight samples), the two exterior views and one interior view had full-frame means of 65.63, 45.61 and 124.78. The framing and lighting differ from the simulator.

## Screenshots and film

`RJNW-PV.mp4` (68 seconds, 1080p60) identifies each Blender render and simulator capture. The separate soundtrack is `RJNW-Theme.wav`.

![X-Plane daytime overview](scenery/images/xp12_overview_day.jpg)

![Terminal and apron](scenery/images/compare_01_overview.jpg)

![MSFS stand 3](scenery/images/msfs2024_apron_spot3.jpg)

![Atrium and jetways](scenery/images/compare_02_jetways_and_interior.jpg)

![MSFS entrance at night](scenery/images/msfs2024_clock_night.jpg)

![Night lighting](scenery/images/compare_03_night_lighting.jpg)

![Support facilities and signs](scenery/images/compare_04_support_and_signs.jpg)

[14 simulator captures and four comparisons](images/index.html) · [Film and music production](movie/README.md)

## Development notes

The proof of concept began at `2026-12-16T01:55 JST`. Rendering the eight Blender shots for the film took 36.6 seconds in total. Agents split facility modelling, simulator exports and live testing. The available records do not separate overlapping work from time spent waiting for builds or renders, so active hours remain unreported.

[Shared input checks](../../tools/bundle_inputs.py) validate jetway settings. The [X-Plane exporter](../../targets/xplane12/bundle.py) preserves the stock pivot locations and assigns an animated OBJ8. The [MSFS exporter](../../targets/msfs2024/bundle.py) integrates a SimObject. Iteration 2 views showed no trees through the garage roof. Using unmarked PATH links with a blank TaxiName over the existing runway resolved MSFS compiler errors. Two SDK rebuilds reported zero errors and warnings. SHA-256 hashes matched for all 153 files deployed to Community.

## Regenerating on Windows

Use a short checkout path. Open PowerShell at the repository root with Blender 4.5.17 LTS, uv and a Japanese font installed. The search includes Meiryo, Yu Gothic and Noto Sans JP, plus Hiragino on macOS. Set `RJNW_SIGN_FONT` to an absolute font filename to pin the typeface. This affects letter shapes and triangle counts.

```powershell
$env:BLENDER_BIN = "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"
$env:PYTHONUTF8 = "1"
$run = "m1"
$facilities = "jetway","terminal","tower","cargo","garage","hangar","power","rescue"
foreach ($f in $facilities) {
    uv run --with numpy --with zstandard python -c "import sys; from airports.RJNW.scenery._common.workflow import run; run(sys.argv[1], sys.argv[2], review=False)" "airports/RJNW/scenery/$f/build.py" "$run-$f"
    if ($LASTEXITCODE) { throw "Build failed for $f" }
}
```

Choose a fresh `$run` each time. Each `airports/RJNW/work/<run>-<facility>` contains the model, images, inspection results for all LODs, an edit-test copy, standard glTF and textures for both simulators. Remove `review=False` to render review images. An explicit `run(..., blender=...)` overrides the environment variable, including for the terminal bake.

## Exporting for X-Plane 12 and MSFS 2024

Install XPlane2Blender 4.4.0 and Asobo 5.4.7 in the Blender 4.5 user profile and enable XPlane2Blender. Apply the [Blender 4.5 compatibility fix](../ROMY/scenery/smoke_test/README.md#windows-での再現手順) to the Asobo exporter bundled with SDK 1.5.7. Export reads user preferences. Continue in the same shell.

```powershell
foreach ($f in $facilities) {
    $d = "airports/RJNW/work/$run-$f"
    $s = "airports/RJNW/scenery/$f"
    if ($f -eq "jetway") {
        uv run python "$s/export_xp12_movable.py" $d
        if ($LASTEXITCODE) { throw "OBJ8 failed for $f" }
        & $env:BLENDER_BIN -b --python-exit-code 1 -P "$s/export_msfs_movable.py" -- $d --official
    } else {
        $asset = (Get-Content -Raw -Encoding UTF8 "$s/manifest.json" | ConvertFrom-Json).asset
        uv run python targets/xplane12/scaffold.py $d "$s/manifest.json"
        if ($LASTEXITCODE) { throw "Scaffold failed for $f" }
        & $env:BLENDER_BIN -b "$d/$asset.blend" --python-exit-code 1 -P targets/xplane12/export_obj.py
        if ($LASTEXITCODE) { throw "OBJ8 failed for $f" }
        & $env:BLENDER_BIN -b "$d/$asset.blend" --python-exit-code 1 -P targets/msfs2024/export_gltf.py -- "$s/manifest.json"
    }
    if ($LASTEXITCODE) { throw "MSFS export failed for $f" }
}
```

Single-atlas static models use XPlane2Blender. Static models with multiple materials and the [moving jetway](scenery/jetway/README.md) use dedicated OBJ8 writers. Generation flips MSFS normal Y once with `pack_textures.py --flip-normal-y`. The official jetway export checks DirectX metadata, bones, skins, eight actions, node IDs, texture bytes and TextureLib XML.

## Credits and licensing

Noto Satoyama Airport © hayatky. Original models, images, documentation and music synthesized in Python are licensed under CC BY-SA 4.0. Original code, including the music generator, is GPL-3.0-or-later. The modified X-Plane Scenery Gateway airport definition and both DSFs are distributed under GNU GPL 2.0. See `Gateway-source/` in each X-Plane folder for the corresponding source and change notices.

```text
1302 gw_credits konoesubaru1995, Nihal  Perera
```
