# Misawa (RJSM) base exteriors | Microsoft Flight Simulator 2024

[日本語](README.md) · [Sources and rights](NOTICE.md)

This package hides selected default buildings on the base side and replaces them with original exterior models. Surrounding buildings, terrain, pavement and airport functions depend on default scenery. The civil area is available separately. The tower and other parts of the base remain outside the scope of this package. For simulation only. Do not use for real operations or navigation.

This package includes two buildings on the south side — MainArc and ContextWest.

## Installation

1. Close the simulator and extract the ZIP to a temporary folder. Move older base packages, individual building trials and exclusion-only trials outside the scenery search path. Keep the default airport installed.
2. In the extracted base archive, find the folder containing both `manifest.json` and `layout.json` directly inside it. If a folder with the same name already exists in `Community`, move the entire old folder outside the scenery search path first. Do not overwrite it or merge folders. Copy the new folder unchanged into the active `Community` folder. Keep a note of its name for removal.
3. **Base only** — Add just the base package. **With the civil area** — Keep the civil package and place the base folder alongside it. Keep their contents separate.
4. Load RJSM in daylight and look for duplicate roofs or missing neighbours. Check the active `Community` location, nested folders and older packages if anything looks wrong.

## Removal and limitations

Close the simulator and remove only the base folder added in step 2. You can keep the civil package and the default airport. Restore any previous package if needed.

Building heights and façades include estimates from public references. Updates to default scenery or third-party airport and terrain add-ons may cause overlaps, offsets or missing neighbours.

**Base package alone** — We verified installation and removal. We checked fixed views by day and at night. At dusk we checked the scenery by moving the free camera. We did not fly an approach in this configuration.

**With the civil add-on** — We used assisted controls to fly approaches to runways 10 and 28, land and taxi to the apron. These checks covered selected views and lighting conditions. Brief flicker during changes in detail may still occur.

A narrow strip of reddish-brown ground remains visible around parts of ContextWest, especially from above. At night, the front of MainArc can be hard to see beside the lit windows of neighbouring buildings.

**Variation between sessions** — On the south side, a default building with two roof peaks has a low central extension with two rows of windows. The extension appeared in some sessions and was missing in others with the same package configuration. In a test with only the civil add-on installed, it was also absent at both 5 and 25 seconds after moving the camera. The cause is unknown. The issue has not been isolated to the base package.
