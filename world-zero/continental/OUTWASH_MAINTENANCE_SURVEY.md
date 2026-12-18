# Outwash Maintenance Survey: private OFF

This additive datapack targets the **original** Cistern Outwash, region
`7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f`.
It rejects the Split Spillway alternate and other inputs. No world blocks,
NPCs, recipes, class/Bond state, inventories, canonical gates, or resources
are edited. The only persistent result is the individual's survey log flag
`oows_done=1`.

1. A normal Moltres Adventure character with canonical home, starter slot,
   valid class, and level 1–10 opts in at Emberwell Court `(-896,104,673)`.
2. Walk the lower overflow tread to `(-864,87,757)`. Aim at the copper index
   `(-866,90,759)` and take the Split Weir reading.
3. Walk the upper ledge to `(-799,108,752)`. Aim at the blackstone crest
   `(-806,111,757)` to record the High Rim. Either order works: the first
   reading explains overflow regulated by masonry; the second explains the
   dry inspection route.
4. Return to the original court tile and submit in person. All coordinates
   above are in the English in-game briefing. The stance must be centered,
   supported and grounded; simply entering the area or using a local tag
   cannot substitute for a reading.

While armed, the English text announces the start near court and supplies
clickable links. For manual use, `/trigger oows_survey set 1|2|3|4|5|9`
selects Begin, Read Weir, Read High Rim, Submit, Stations/Status, or Cancel.
A draft expires after 16 minutes at 20 TPS, and is invalidated by death,
logout/rejoin, dimension/profile change, cancellation, disarm or reload.
The persistent filed flag is never cleared by those operations. This is not
a timed race: both routes are dry and retreat stays open.

Exact region audit: all 683 signed edges have support and three air cells in
both directions. Shortest dry paths are 140 court↔weir, 176 court↔rim, 72
weir↔rim; no runtime walk claimed. The exact native target is the first block
seen from standard player eyes in both the dense offline ray and the
datapack's 0.20-block step model; turning away does not hit either target.
The live functions also fail closed on unloaded, missing or occluding blocks.

## Reproduce offline

From the repository root, name two local pinned inputs and choose a new file:

```sh
python world-zero/continental/outwash_maintenance_survey.py \
  Reviewed-Six-Rehearsal.zip Cistern-Outwash-Private.zip Outwash-Survey-OFF.zip
OUTWASH_SURVEY_HOST=Reviewed-Six-Rehearsal.zip \
OUTWASH_SURVEY_FIELD=Cistern-Outwash-Private.zip \
PYTHONPATH=world-zero:world-zero/continental \
python -m unittest -v test_outwash_maintenance_survey
python world-zero/qa/verify_with_minecraft.py ORIGINS-World-Zero-1.21.1.zip \
  --addon-pack Outwash-Survey-OFF.zip --server-jar pinned.jar --java java21
```

The pack is shipped unmounted and starts OFF on load. Nothing here installs
it. For a later authorized isolated QA fixture only, the independent
`origins_outwash_survey:operator/arm` command requires canonical arrival and
class gates to be armed; canonical gates shutting down disarm this survey.
The build and parser do not start a server. A future native test should
exercise both orders, no draft, look-away/occlusion, wrong realm and stance,
cancel, stale and one persistent submission across a full restart.
