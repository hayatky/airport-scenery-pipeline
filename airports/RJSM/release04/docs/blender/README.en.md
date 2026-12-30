# Misawa Airport (RJSM) civil area source files for Blender

[日本語](README.md) · [Credits and licensing](NOTICE.md)

Use this archive to edit individual facilities and ground details. To fly at RJSM, use the scenery ZIP for your simulator.

## Open the files

1. Extract the entire ZIP into a new working folder. Find the asset in [INDEX.json](INDEX.json). Leave this archive outside Community and Custom Scenery.
2. `MSFS` contains Terminal, Ground and Props. `XPlane` contains Terminal, Office, BusPost, BusRoof and Lanes. Keep the simulator variants separate because geometry and placement can differ.
3. Open the appropriate `.blend` in Blender. Production used Blender 5.3.1 and, for parts of the MSFS workflow, 4.5.17. Copy the folder before editing and preserve relative image paths. Pink surfaces usually indicate an incomplete extraction or missing image.
4. For assets with multiple levels of detail, display one level at a time. LOD0 has the most detail. Hide other levels if surfaces overlap.

## Scope and removal

The archive contains individual assets. A fully assembled airport scene, simulator stock assets, SDKs and the simulator test environment are outside its scope. Placement, ground projection, exclusions and night appearance also depend on simulator settings. Changes require separate export and testing before use in a simulator. To remove the files, back up your edits and delete the extracted working folder.
