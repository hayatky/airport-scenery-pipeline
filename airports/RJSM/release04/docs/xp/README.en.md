# Misawa Airport (RJSM) civil area for X-Plane 12

[日本語](README.md) · [Credits and licensing](NOTICE.md)

Adds the passenger terminal, office building, curbside markings, bus stop sign and shelter. Keep Global Airports and the default terrain enabled. The runway, stands and moving jetway come from the simulator. Coverage is limited to the civil area. For simulation only.

## Install

1. Quit X-Plane and extract the ZIP to a temporary folder. Back up `Custom Scenery/scenery_packs.ini`. Move previous copies and competing RJSM scenery outside the simulator’s search path.
2. Copy only the five folders inside the ZIP’s `Custom Scenery` directly into X-Plane’s `Custom Scenery`. Each should contain `Earth nav data` directly inside it. Keep the names, including `Test`.
3. In `scenery_packs.ini`, place these entries in order immediately above the active `SCENERY_PACK *GLOBAL_AIRPORTS*` line. Move any existing entries to avoid duplicates. Preserve the order of other packs.

```text
SCENERY_PACK Custom Scenery/RJSM_Misawa/
SCENERY_PACK Custom Scenery/RJSM_Office/
SCENERY_PACK Custom Scenery/RJSM_Test_F02/
SCENERY_PACK Custom Scenery/RJSM_Test_BusPost/
SCENERY_PACK Custom Scenery/RJSM_Test_BusRoof/
```

4. Load RJSM in daylight and check the terminal and curb. If buildings or columns overlap, check the load order and other scenery covering the area.

## Compatibility and limitations

- The reference setup used X-Plane 12.4.4-r2 with default scenery. Small exclusion zones hide selected buildings and columns. Changes to default data or additional terrain and building packs can cause gaps or duplicates. Compatibility with other RJSM scenery is untested.
- The first B738 approach ended in a belly landing without confirmed gear deployment. The test restarted on a 3 NM approach to runway 28. With gear deployment confirmed, the aircraft landed, exited to the west and taxied via the southern parallel taxiway to Gate 2.
- At Gate 2, the default jetway did not connect on the first request, both after landing and when starting at the gate. Later requests connected it to the front left door and retracted it. The same behavior occurred with default scenery alone. The cause and the number of requests needed are unknown. Voltage alone does not confirm a connection.
- **Pushback at Gate 2.** With the B738 engines running and electrical power confirmed, a straight pushback request returned “No pushback service available.” The tug did not attach with either default scenery alone or this add-on installed. The earlier arrival test used an invalid data reference, so the aircraft’s electrical state in that test is unknown.
- **Taxi-out and takeoff.** In a separate test, the stationary aircraft was repositioned once from Gate 2 to the apron. It then taxied under its own power via A8 and A5 and took off from runway 28. A continuous departure from Gate 2 through takeoff remains unverified.
- At Gates 1, 2 and 3, the parked aircraft showed no obvious wingtip overlap with buildings or vehicles. Clearance in motion, door alignment, passage through the jetway and compatibility with GSX remain unverified.
- The airport name on both sides and the departure and arrival signs were legible up close by day and night. The road-facing lettering was dim at night. Text was unreadable at about 2 km. The broad, repeated dark bands previously seen beside the tactile paving were absent from the night views tested. Lot 2 retains the default scenery.

## Remove

Quit X-Plane. Remove only the five folders and their five entries. Restore the backup if you have made no subsequent changes to the file. Restore any previous packs as needed. Keep Global Airports installed.

## Overlay credits

Each pack has its own placement DSF. Building and column locations in Global Airports informed the narrow exclusion zones used to prevent overlap. No stock airport definition (`apt.dat`), stock placement records, original simulator DSFs or library models are included. The five overlay inputs and rebuild instructions are in `Overlay-source/`. Leave this folder outside the simulator. The original placements are covered as scene data in [NOTICE.md](NOTICE.md).
