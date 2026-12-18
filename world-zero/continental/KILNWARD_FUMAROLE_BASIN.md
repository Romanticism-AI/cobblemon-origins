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

### Exact native movement proof

The scoped 1.21.1 Java rehearsal passed with a normal Moltres profile:
197 edges through the dry lower vents, then 279 along the basalt levee.
An initial old-road positioning was the only setup movement. The server
confirmed 11 grounded checkpoints and all three visible-first/look-away
terrain rays. Profile, XP and gate reads were unchanged and the server saved
and stopped cleanly. Receipt SHA-256:
`dac9fa5add2f3562439bd1c8ce53151b8332df3d4a4e8aeb61bae92c41f8b290`.
No Cobblemon, rewards or graphics pass.
