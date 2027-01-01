# Airport Scenery Pipeline

[日本語](README.md) | **English**

This project documents how we build editable Blender assets and test airport scenery in **X-Plane 12** and **Microsoft Flight Simulator 2024**. All three airports were checked by day and at night. For simulation only.

| Airport | What we tested | Downloads |
| --- | --- | --- |
| [Misawa (RJSM / MSJ)](airports/RJSM/README.md) | Civil terminal and curbside area, with optional base buildings | [All six current downloads](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.7.0) |
| [Noto Satoyama (RJNW / NTQ)](airports/RJNW/README.en.md) | Reworked the Gate 4 corridor, waiting area and night lighting | [Simulator ZIPs v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) · [Blender sources, film and music v0.3.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.3.0) |
| [Miyako (ROMY / MMY)](#miyako-installation) | Rebuilt the terminal arches, glass frontage and waiting area | [Simulator ZIPs v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) · [Blender sources v0.2.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.2.0) |

## Misawa (RJSM)

**Base v0.7.0** adds rows of curved roofs in the north and hangars in the south. X-Plane 12 uses 10 models for 20 buildings (17 new, 3 retained). MSFS 2024 uses 9 models for 32 buildings, including a new tower (30 new buildings, 2 retained). Other buildings and airport operations still use the default scenery.

Exit the simulator and move the old Base folder out of Custom Scenery (`RJSM_B05_Base`) or Community (`rjsm-b05-pair`) before installing its replacement. The MSFS Base package still reports version `0.1.0` internally. Check the ZIP filename for `v0.7.0`. Keep your current Civil package for the terminal. See the [installation and test notes](airports/RJSM/README.md) and the English instructions in each ZIP.

| Platform | Civil | Base (optional) |
| --- | --- | --- |
| X-Plane 12 | [Civil v0.6.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.6.0/RJSM_Misawa_Civil_XPlane12_v0.6.0.zip) | [Base v0.7.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.7.0/RJSM_Misawa_Base_XPlane12_v0.7.0.zip) |
| MSFS 2024 (PC) | [Civil v0.6.1 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.6.1/RJSM_Misawa_Civil_MSFS2024_v0.6.1.zip) | [Base v0.7.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.7.0/RJSM_Misawa_Base_MSFS2024_v0.7.0.zip) |
| Blender | [Civil v0.6.1 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.6.1/RJSM_Misawa_Civil_Blender_v0.6.1.zip) | [Base v0.7.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.7.0/RJSM_Misawa_Base_Blender_v0.7.0.zip) |

[All 11 files and SHA-256 hashes, including five earlier downloads](airports/RJSM/airport.json)

| X-Plane 12 · Base v0.6.0 | X-Plane 12 · Base v0.7.0 |
| --- | --- |
| ![X-Plane 12 · Northern shelters · before](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-XP12-north-before.jpg) | ![X-Plane 12 · Northern shelters · after](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-XP12-north-after.jpg) |

| MSFS 2024 · Base v0.6.0 | MSFS 2024 · Base v0.7.0 |
| --- | --- |
| ![MSFS 2024 · Southern hangars · before](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-MSFS2024-south-before.jpg) | ![MSFS 2024 · Southern hangars · after](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-MSFS2024-south-after.jpg) |

The terminal photos below show the earlier Civil releases.

| X-Plane 12 | Microsoft Flight Simulator 2024 |
| --- | --- |
| ![Misawa terminal from the apron — X-Plane 12](docs/images/v0.6.0/RJSM-XP12-terminal-apron-day.jpg) | ![Misawa terminal from the apron — MSFS 2024](docs/images/v0.6.1/RJSM-MSFS2024-terminal-west-day.jpg) |

In the X-Plane night arrival test, the default jetway at Gate 2 extended on the third request. The MSFS photo shows the updated West02 pavement.

## Miyako and Noto updates

**[v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0)** includes four simulator packages. We checked the terminals by day and night in both simulators. Jetway operation and the Blender downloads below refer to earlier releases.

| X-Plane 12 | Previous release | v0.5.0 |
| --- | --- | --- |
| Miyako · day (v0.2.0) | ![ROMY v0.2.0](docs/images/v0.5.0/ROMY-0.jpg) | ![ROMY v0.5.0](docs/images/v0.5.0/ROMY-1.jpg) |
| Noto · night (v0.3.1) | ![RJNW v0.3.1](docs/images/v0.5.0/RJNW-0.jpg) | ![RJNW v0.5.0](docs/images/v0.5.0/RJNW-1.jpg) |

## Noto Satoyama (RJNW)

The [installation guide](airports/RJNW/README.en.md) lists the gate numbers and known issues. In X-Plane, docking at Gate 3 after startup required repositioning the aircraft. In MSFS, a gap appeared between the jetway wheels and their shadows on the sloping apron.

The [simulator tests](airports/RJNW/POC_REPORT.en.md) used v0.3.0. Only the bundled documentation changed in v0.3.1. All runtime files had matching SHA-256 hashes. The team did not repeat the simulator tests after repacking.

![Noto terminal and apron in Blender, X-Plane 12 and MSFS 2024](airports/RJNW/scenery/images/compare_01_overview.jpg)

## Miyako (ROMY)

[MSFS 2024 v0.4.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.4.0) — We tested the working jetways at Gates 1–3 with the A320neo V2 and 737 MAX 8 Passengers. This free add-on is for MSFS 2024 only. We adjusted the stock parking positions and approach paths to align with the jetways. [Terms and sources](LICENSING.md).

We rebuilt the AI-assisted reference model (v0.1.0, about 20.85 million faces) as editable Blender assets for both simulators.

![Miyako Airport Passenger Terminal: Original v0.1.0 vs Clean Rebuilt v3](airports/ROMY/scenery/images/compare_01_terminal.jpg)

[Miyako Airport v0.2.0 (Dual-Sim Scenery & Blender Sources)](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.2.0) · [Dual-Sim Verification Log (JA)](airports/ROMY/scenery/README.md) · [Reference Airport & Interior v0.1.0 (JA)](airports/ROMY/README.md) · [Walkthrough Video & Music v0.1.1 (JA)](airports/ROMY/movie/README.md)

---

## Highlights (`v0.2.0`: Verified Live in Both Simulators)

- **7 Cleanly Rebuilt Facilities (28 LODs)**: Passenger Terminal (`v3 Showcase-Practical`: 4K baked Ryukyu clay roof tiles & weathered plaster PBR, 3D scalloped eave tiles, *onigawara* ridge finials, visible sunlit/warm-lit concourse interior), Control Tower, Modular Jetways (×3), Administration Annex, Cargo Warehouse, Fire & Rescue Station, and Maintenance Hangar. Every LOD passes automated Blender QA (0 non-manifold edges, 0 degenerate UVs, 0 open boundary edges, 0 unapplied transforms, 0 procedural shader dependencies, 0 errors/warnings) and real Blender editability tests.
- **X-Plane 12 (`12.4.4-r2`) Verified**: `ROMY_Miyako` (46 files, 101.97 MiB unpacked). Surgically excludes conflicting stock buildings, stock jetways, and porte-cochère curb fences while preserving runways, taxiways, and all 12 apron night floodlights. **0 errors and 0 `W/OBJ` warnings** from `ROMY_Miyako` in `Log.txt`; **343.5 FPS day / 373.5 FPS night** (RTX 5090).
- **MSFS 2024 (`1.9.36.0`) Verified**: `romy-miyako` (94 files, 220.12 MiB unpacked). Built cleanly twice consecutively with MSFS 2024 SDK 1.5.7 (**0 errors, 0 warnings**, deterministic output). Uses Scenery Editor-compatible counter-clockwise `Polygon version="0.5.0"` exclusions to eliminate all `fs-base-genericairports` building overlaps while preserving runways, taxiways, aprons, and night lighting. **100.6 FPS day / 103.8 FPS night** (RTX 5090).

---

## Visual Comparison: Original Reference vs Clean Rebuilt Assets

Left: **Original reference model (`ROMY v0.1.0`, 150 materials, ~20.85M faces)**. Right: **Cleanly rebuilt flight-simulator asset (`v0.2.0`, standard image-based PBR, 4-tier LODs, human-readable UVs)**.

### Passenger Terminal (1,474,944 tris → LOD0 133,344 / LOD3 492 tris, 5 Materials)

![Porte-cochère comparison: Original v0.1.0 (left) vs Clean Rebuilt v3 (right)](airports/ROMY/scenery/images/compare_03_portecochere.jpg)

![Entrance close-up comparison: 3D eave tiles, white shikkui mortar, onigawara, weathered concrete, wood soffits, and interior depth](airports/ROMY/scenery/images/compare_10_entrance.jpg)

![Airside comparison: 3D MIYAKO lettering, 2F arched gallery, and rooftop HVAC units](airports/ROMY/scenery/images/compare_02_airside.jpg)

![Night porte-cochère & apron, LOD0–3 progression, UV checker, and outward face normals](airports/ROMY/scenery/images/compare_night_and_lods.jpg)

### Control Tower & Other 5 Facilities (Original vs Clean Rebuilt)

![Control Tower comparison: Original 78,828 tris (left) vs Clean ROMY_Tower 7,444 tris (right, -90.6%)](airports/ROMY/scenery/images/compare_tower.jpg)

![Other 5 facilities comparison: Jetway, Annex, Cargo, Rescue, and Maintenance](airports/ROMY/scenery/images/compare_other_5_facilities.jpg)

---

## X-Plane 12 Live Results (`ROMY_Miyako`)

Measured on RTX 5090 (2560×1440): **343.51 FPS day** (2.911 ms / 7,726 MiB VRAM) and **373.48 FPS night** (2.678 ms / 7,982 MiB VRAM), with **0 errors and 0 `W/OBJ` warnings** attributed to `ROMY_Miyako` in `Log.txt`.

![X-Plane 12 overview of all 7 facilities (day)](airports/ROMY/scenery/images/xp12_overview_day.jpg)

| Porte-Cochère Front (Day) | Main Entrance, 3D Sign & Interior Through Glass (Day) |
| --- | --- |
| ![X-Plane 12 porte-cochère front](airports/ROMY/scenery/images/xp12_portecochere_day.jpg) | ![X-Plane 12 main entrance close-up](airports/ROMY/scenery/images/xp12_entrance_close_day.jpg) |

| 3D Eave Tiles, Onigawara & Glass Canopy Trusses (Day) | Airside MIYAKO Lettering & 3 Jetways (Day) |
| --- | --- |
| ![X-Plane 12 eave tiles and canopy truss](airports/ROMY/scenery/images/xp12_truss_day.jpg) | ![X-Plane 12 airside](airports/ROMY/scenery/images/xp12_airside_day.jpg) |

| Porte-Cochère & Main Entrance (Night) | Airside Apron Floodlights & Jetways (Night) |
| --- | --- |
| ![X-Plane 12 porte-cochère night](airports/ROMY/scenery/images/xp12_portecochere_night.jpg) | ![X-Plane 12 airside night](airports/ROMY/scenery/images/xp12_airside_night.jpg) |

---

## Microsoft Flight Simulator 2024 Live Results (`romy-miyako`)

Measured on RTX 5090: **100.56 FPS day** (9.953 ms / 11,199 MiB VRAM) and **103.78 FPS night** (9.638 ms / 10,934 MiB VRAM), with **0 default building overlaps** and **0 errors/warnings** across 2 consecutive MSFS SDK builds.

![MSFS 2024 overview of all 7 facilities with zero stock overlaps (day)](airports/ROMY/scenery/images/msfs2024_overview_day.jpg)

![MSFS 2024 porte-cochère front, 3D lettering, red Ryukyu roofs & skylight (day)](airports/ROMY/scenery/images/msfs2024_portecochere_day.jpg)

![MSFS 2024 airside MIYAKO 3D lettering & 3 jetways (day)](airports/ROMY/scenery/images/msfs2024_airside_day.jpg)

| Main Entrance Close-Up, Eave Tiles & Glass Interior (Day) | Main Entrance Warm Lighting (Night, 0 Clipped Pixels) |
| --- | --- |
| ![MSFS 2024 main entrance day](airports/ROMY/scenery/images/msfs2024_entrance_close_day.jpg) | ![MSFS 2024 main entrance night](airports/ROMY/scenery/images/msfs2024_portecochere_night.jpg) |

| Control Tower Rear, Annex & Maintenance (Day, 0 Overlap) | Control Tower Cab at 50 m — Warm Interior & Consoles (Night) |
| --- | --- |
| ![MSFS 2024 tower rear](airports/ROMY/scenery/images/msfs2024_tower_rear_day.jpg) | ![MSFS 2024 tower cab night](airports/ROMY/scenery/images/msfs2024_tower_cab_night.jpg) |

![MSFS 2024 airside glowing MIYAKO sign & airport lighting (night)](airports/ROMY/scenery/images/msfs2024_airside_night.jpg)

---

## All 7 Facilities & Dual-Sim Benchmarks

| Facility | Asset Name | LOD0 Triangles | LOD1 / LOD2 / LOD3 | Materials | Fixed GUID (MSFS) |
| --- | --- | ---: | --- | ---: | --- |
| Passenger Terminal (`v3`) | `ROMY_Terminal` | 133,344 *(Win: 132,152)* | 25,700 / 5,092 / 492 | 5 (`4+Lod3`) | `9981AB89-81F9-4401-B71F-54441EEA7250` |
| Control Tower | `ROMY_Tower` | 7,444 | 2,904 / 920 / 140 | 2 (`LOD3: 1`) | `95C94AE4-48A2-4C56-B788-5DB063069B6C` |
| Jetway (×3) | `ROMY_Jetway` | 2,796 ×3 | 1,100 / 436 / 120 | 2 (`LOD3: 1`) | `31012C4B-1756-426A-BE7E-026401287FB4` |
| Administration Annex | `ROMY_Annex` | 4,332 | 1,568 / 508 / 132 | 2 (`LOD3: 1`) | `F7F3DE52-797A-4EC5-BBFC-8DFC0A311391` |
| Cargo Warehouse | `ROMY_Cargo` | 3,464 | 1,384 / 484 / 136 | 2 (`LOD3: 1`) | `3C39AB1C-C763-412F-8B7B-BBB0FCE1B75E` |
| Fire & Rescue Station | `ROMY_Rescue` | 2,636 | 860 / 420 / 120 | 2 (`LOD3: 1`) | `E1EE5543-EF5B-4993-9091-B64E1D1C94D5` |
| Maintenance Hangar | `ROMY_Maintenance` | 2,860 | 1,044 / 344 / 140 | 2 (`LOD3: 1`) | `A5C78E0B-25AB-416F-A340-A9FCD0749BB0` |

| Simulator | Package Name | Unpacked Size | Day FPS (ms / VRAM) | Night FPS (ms / VRAM) | Verification Status |
| --- | --- | ---: | --- | --- | --- |
| **X-Plane 12** | `ROMY_Miyako` | 101.97 MiB (46 files) | **343.51 FPS** (2.911 ms / 7,726 MiB) | **373.48 FPS** (2.678 ms / 7,982 MiB) | `verified` (0 errors/warnings) |
| **MSFS 2024** | `romy-miyako` | 220.12 MiB (94 files) | **100.56 FPS** (9.953 ms / 11,199 MiB) | **103.78 FPS** (9.638 ms / 10,934 MiB) | `verified` (0 SDK warnings, 0 overlaps) |

*Note: Continuous distance-sweep LOD checks (160 shots in X-Plane 12; 256 shots in MSFS 2024) confirmed no sudden building disappearance or shell overlap (conditional pass). Some real-world details are estimated from public references. For flight simulation only — do not use for real-world navigation.*

### Next Roadmap Topics

- **Miyako jetways** — Test connections after landing and AI routing in MSFS 2024.
- **Optional Visual Extensions**: Dynamic lights (apron floodlights and blinking tower obstruction beacons), custom ground markings, and library-instanced GSE/foliage props (Layers 2–3 in [rollout.json](airports/ROMY/scenery/rollout.json)).

---

## Miyako installation

[X-Plane 12 / MSFS 2024 v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) · [Blender v0.2.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.2.0)

- **X-Plane 12**: Extract `ROMY_Miyako_XPlane12_v0.5.0.zip` and place the `ROMY_Miyako` folder into `X-Plane 12/Custom Scenery/`. Ensure `SCENERY_PACK Custom Scenery/ROMY_Miyako/` appears above `*GLOBAL_AIRPORTS*` in `scenery_packs.ini`.
- **Microsoft Flight Simulator 2024** — Quit MSFS and move the old `romy-miyako` outside Community. Extract `romy-miyako_MSFS2024_v0.5.0.zip` and copy only `romy-miyako` into Community. To revert, quit, remove the new folder and restore the backup.
- **Blender Source Files**: Extract `ROMY_Scenery_Blender_Sources_v0.2.0.zip` to open, inspect, edit, and re-export all 7 clean `.blend` models and PBR textures directly in Blender (relative texture paths verified with 0 missing images).

---

## Design Principles

To avoid common failure modes when bringing AI-assisted 3D models into flight simulators (missing UVs, excessive materials, procedural-node lock-in, uneditable topology), this repository enforces three rules:

1. **Separate Reference Models from Production Scenery Assets**: `v0.1.0`'s `ROMY.blend` (150 materials, ~20.85M faces) is preserved strictly as a dimensional/visual reference. Design parameters and material bakes are reused where helpful, while geometry, UVs, and materials are cleanly rebuilt to [docs/ASSET_SPEC.md](docs/ASSET_SPEC.md).
2. **Meet Human Scenery-Artist & Native Sim Standards**: Clean symmetric/radially symmetric topology, logical seams and human-readable UVs (trim sheets + atlases), standard image-based PBR textures, and native simulator compliance (X-Plane 12 NML F0, standard alpha sorting, 5-OBJ multi-material split; MSFS 2024 COMP, DirectX Normal, terminal LOD3, and building exclusion polygons).
3. **Ensure Reproducibility via Agent Skills & Automated Quality Gates**: Standardized procedures in [`.agents/skills/`](.agents/skills/) (6 skills), automated Blender/Python checks ([tools/inspect_asset.py](tools/inspect_asset.py), [tools/asset_rules.py](tools/asset_rules.py), [tools/doctor.py](tools/doctor.py)), and automated tests keep every rebuild verifiable.

See [docs/WORKFLOW.md](docs/WORKFLOW.md) and [airports/ROMY/scenery/README.md](airports/ROMY/scenery/README.md) for full technical documentation.

## Repository Layout

```text
.
├── .agents/skills/       # Standardized Agent Skills (greenfield / rebuild / QA / XP12 / MSFS / preflight)
├── airports/RJNW/        # Facility generators, jetway rig, simulator tests and gallery
├── airports/ROMY/        # Airport-specific reference models, clean rebuild code, verification logs & image gallery
├── docs/                 # Asset spec, workflow, manifest schema, and contributing guide
├── targets/              # Simulator-specific export/bundling pipelines and target manifests (xplane12 / msfs2024)
├── tools/                # Pipeline checks, environment doctor, airport init, QA gates, PBR packer & sim capture
├── tests/                # Unit tests, Blender QA integration tests, bundle/capture tests & repo integrity tests
├── AGENTS.md             # Root operating rules for human contributors and AI agents
└── pyproject.toml        # Python / ruff / pytest configuration
```

## Verify & Reproduce Locally

Run from the repository root. `tools/pipeline.py` runs using only the Python 3.11+ standard library (replace `uv run --no-project python` with `python3` if `uv` is not installed).

```sh
# Check recorded inputs/manifests and display target + airport verification plan
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan

# Fetch and verify distributed ROMY.blend (add --all to include videos, audio & all scenery ZIPs)
uv run --no-project python tools/pipeline.py fetch
uv run --no-project python tools/pipeline.py verify
```

To run the full developer quality suite (lint, format, tests, pre-commit):

```sh
uv sync --dev --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run pre-commit install
```

- `check` verifies SHA-256 hashes of all 80 `v0.1.0` gallery images, gallery links, and recorded checks.
- `plan` reports mesh inventories alongside [target toolchain readiness](targets/) and [per-airport simulator verification status](airports/ROMY/airport.json) (airports without recorded sim verification automatically report as unverified).
- Run automated Blender QA on clean `.blend` assets with [tools/inspect_asset.py](tools/inspect_asset.py) (see [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)).
- You can also browse the `v0.1.0` [80-image local gallery](airports/ROMY/images/index.html) and [4K comparison page](airports/ROMY/images/social/Compare.html) directly in a web browser.

## Documentation Index

*(Most detailed technical specifications and logs are written in Japanese.)*

- [airports/RJNW/README.en.md](airports/RJNW/README.en.md) — Installation, jetway tests, known issues and build instructions
- [airports/ROMY/scenery/README.md](airports/ROMY/scenery/README.md) — Dual-sim bundling, coordinate calibration, live verification & P0 audit log for all 7 ROMY facilities
- [airports/ROMY/scenery/terminal/README.md](airports/ROMY/scenery/terminal/README.md) — Passenger Terminal v3 (`Showcase-Practical`) design, 4K baking, QA & live sim results
- [docs/ASSET_SPEC.md](docs/ASSET_SPEC.md) — 3D scenery asset specification (topology, symmetry, UVs, PBR, LODs, naming, editability testing)
- [docs/WORKFLOW.md](docs/WORKFLOW.md) — Greenfield new-airport route and reference-rebuild route across both simulators
- [docs/MANIFEST_SCHEMA.md](docs/MANIFEST_SCHEMA.md) — `airport.json`, `target.json`, `manifest.json`, and capture schema + new-airport quickstart
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) — Dev environment setup, verification commands, and forbidden-file publication rules
- [AGENTS.md](AGENTS.md) — Required development rules for humans and AI agents
- [LICENSING.md](LICENSING.md) — Licensing terms, attribution examples, and X-Plane Scenery Gateway GPL 2.0 scope

## Licensing

Original code is licensed under [GPL-3.0-or-later](LICENSE). Original 3D models, textures, images, videos, and documentation are licensed under [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt). Airport layout (`apt.dat`) and inherited Global Airports DSF elements inside the X-Plane 12 distribution package are derived from the X-Plane Scenery Gateway (`ROMY Miyako`, `gw_credits: Nihal Perera`) and licensed under [GNU GPL 2.0](LICENSES/GPL-2.0.txt). Commercial use is permitted under each license's terms; see [LICENSING.md](LICENSING.md) for full details and attribution examples.
