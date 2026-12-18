# Kilnward Fumarole Basin

An optional dry basin between two old Kilnward Switchbacks shoulders after
Blackglass, separate from Ashford. The lower path descends into a fine tuff
run under fractured basalt plugs. Small ochre mineral deposits around the
fractures suggest old vents without adding particles, heat damage or fluids.
The longer outer path rides the curved black basalt levee and offers a second
way between the same two decisions. Players can stay on the original road.

The 18- and 21-step connectors use existing dry shoulders. The two authored
paths are 158 and 240 cardinal steps. Actual region data verifies their
one-block grades, tread and headroom plus the unchanged links to the signed
road. This is a private terrain candidate, not a playable file on its own.
No spawns, nodes, quests, rewards or production changes.

```sh
python -B world-zero/continental/kilnward_fumarole_basin.py EXACT_SIX_REHEARSAL MASK_GZIP OUT
python -B world-zero/qa/verify_anvil_with_minecraft.py OUT/Kilnward-Fumarole-Anvil-Audit-Input.zip \
  --server-jar PINNED_MOJANG_1_21_1
```

Anvil validation and static walking checks do not prove client lighting,
player discovery or an actual on-foot run.

To reproduce the private route test, invoke
`world-zero/qa/gameplay/test_kilnward_fumarole_walk.sh` with the exact dry
six-region prepared save, exact Kilnward ZIP, a new report path, and
`--accept-eula-for-this-fixture`. The wrapper copies the dry save and
never opens the original. The route checks two old tie points and first-hit
rays on a basalt plug, ochre vent lip and cooled levee, without enabling
mobs, nodes, rewards or guardian gates. With `ORIGINS_KILNWARD_DRY=1`, only
input/route validation runs, without a game launch. Eye-level targets are
native geometry checks and no substitute for graphics review.
