# Threshold Archive local border regression

The historical [CI failure](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50495578593/job/155807489472)
passed the first two realms but could not settle at Redwater Join X=-153.
The runner used periodic wall-clock checks to release forward, while the
Minecraft client can process multiple physics frames before such a check.
The new guard releases the ordinary forward control on the first qualifying
physics frame, even when multiple frames are handled in the same callback.

The fix changes only the test client's input timing. It does not change
terrain, allowed landing tolerance, exact grounded columns, server
authority checks, allowed forced corrections or realm profiles.
A mixed catch-up and abort unit regression preserves that distinction.

The [fixed disposable 1.21.1 result](evidence/Archive-Border-Physics-Brake-Vanilla.json)
passed both directions at all three short authored seams on the exact
archived 865e save: Articuno 4+4, Zapdos 30+30, Moltres 9+9, with zero
forced movement after the initial setup placements. The native server
confirmed both boundary tiles in each direction, and the realm profiles
were unchanged. Clean all-dimension save; no unexpected packet reads.
This is not a full Archive-to-sanctuary route, Cobblemon, or authenticated play.
