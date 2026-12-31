# Misawa (RJSM) base exteriors | X-Plane 12

[日本語](README.md) · [Sources and rights](NOTICE.md)

This package hides selected default buildings on the base side and replaces them with original exterior models. It relies on default scenery for surrounding buildings, terrain, pavement and airport functions. The civil area is available separately. The tower and other parts of the base remain outside the scope of this package. For simulation only. Do not use for real operations or navigation.

This package includes three buildings on the south side — MainArc, MainGable and MainEast.

## Installation

**Leave all five civil packs in place when installing or removing the base package.** Three civil folders have `Test` in their names — `RJSM_Test_F02`, `RJSM_Test_BusPost` and `RJSM_Test_BusRoof`. Keep these folders and their scenery entries.

1. Close X-Plane, extract the ZIP to a temporary folder and back up `Custom Scenery/scenery_packs.ini`. Move older base packages, single-building trials for the base and exclusion-only base trials outside the scenery search path. If `RJSM_B05_Base` already exists, move the entire old folder outside the search path first. Do not overwrite it or merge folders.
2. Copy only `RJSM_B05_Base` from the archive’s `Custom Scenery` folder directly into your active X-Plane installation’s `Custom Scenery`. Check that `Earth nav data` and `objects` sit directly inside `RJSM_B05_Base`.
3. Add the following line to `scenery_packs.ini`. If it already exists, move it so there is only one copy.

```text
SCENERY_PACK Custom Scenery/RJSM_B05_Base/
```

- **Base only** — Place the line immediately above the active `SCENERY_PACK *GLOBAL_AIRPORTS*` entry. Keep Global Airports enabled.
- **With the civil area** — Keep the five civil entries in the order given in their own guide. Place the base entry immediately below those five and above Global Airports. Preserve the relative order of other packs.

Load RJSM in daylight and look for duplicate roofs or missing neighbours. Check for nested folders, incorrect load order and leftover base trials if anything looks wrong. The base exclusions may also hide façades in lower-priority add-ons. If a neighbouring building disappears, follow the removal steps below for the base package alone and compare the same view again.

## Removal and limitations

Close X-Plane and remove only the `RJSM_B05_Base` folder and its line above. You can keep the five civil packs and Global Airports. Restore any previous package if needed.

Building heights and façades include estimates from public references. Default scenery updates or third-party terrain and airport add-ons may cause offsets or missing buildings.

**Base package alone** — We verified installation and removal. We checked fixed views by day and at night. At dusk we checked the scenery by moving the aircraft under position control. We did not fly an approach in this configuration.

**With the civil add-on** — We used assisted controls to fly approaches to runways 10 and 28, land and taxi to the apron. These checks covered selected views and lighting conditions. Brief flicker during changes in detail may still occur.

A light pole stands close to the rear wall of MainEast. We have not measured the clearance between the pole and the wall.
