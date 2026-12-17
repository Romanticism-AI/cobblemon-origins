# Reedglass → Fulgar

Private continental dry build between Reedglass candidate `(1568,65,672)` and Fulgar candidate `(2352,104,224)`. The road climbs the outer basalt shelf along broken cooling joints. An exposed alternate rejoins the lower haul road; a separate quarry bench overlooks the change in geology.

Physical route: 2,036 dry steps in both directions, 7:52 at the shared walking reference. The retained-water preview does not affect the route. Existing Reedglass/Lockbank placements, including the offline retained-water preview, are untouched; the exact old/new contact is `(1568,71,687)→(1568,71,688)`, with no shared target columns.

```sh
python3 world-zero/continental/fulgar_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/fulgar_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent --band basalt_06
python3 world-zero/continental/test_fulgar_approach.py build/continent/Continental-Masks.json.gz
```

The CLI has thirteen selected jobs, `basalt_01` through `basalt_13`, with no inter-job chunk overlap and one job maximum per explicit CLI call. Report-only is the default. Nothing here activates realms, moves Labs, installs blocks or builds a continental dungeon interior.
