# Dove Gully Ash Shelter

This optional terrain cut gives the ash crease a recognizable retreat
instead of an unbroken clay face. The deeper blackstone undercut and
narrowing basalt lip are carved into, and cardinally attached to, the
existing bank. Small calcite and terracotta pieces follow the existing
strata above the aperture. There is no new roadside boulder or sign.

At the same approximate eye-level shoulder, an offline block-color view
now reads as a shadowed opening. The reverse view from the back of the
shelter retains an open exit to the wash. The surrounding bank still
reads steeply, and the views are neither native textures nor gameplay.

From the protected ash floor, the back of the undercut is 11 dry cardinal
steps away in both directions. The cut yields 24 covered dry stances,
with at least three blocks between floor and cap. The two 36/46-step
independent paths from the ash floor to the signed road retain their
exact lengths, including blocked-opposite-lane returns. All 36 checked
existing approach pair distances are unchanged.

The candidate carves 113 inherited bank blocks, installs 40 new
connected lip blocks and re-surfaces 64 existing faces. Only one native
chunk packet changes and 153 remain byte-identical. Mojang's 1.21.1
offline decoder read 154 chunks, 338 sections and 232,858 dry blocks.
No species, spawn, client validation, server startup or deployment.

```sh
python -B world-zero/moltres/dove_gully_ash_shelter.py \
  --source "$T/crease/Dove-Gully-Ash-Crease-OFF.zip" \
  --out "$T/shelter" --server-jar PINNED_MOJANG_1_21_1_JAR
python -B -m unittest discover -s world-zero/moltres -p 'test_dove_gully_*.py' -v
```

A subsequent asymmetrical lip study removed the paired dark uprights
and pale cap, but the new overhang still reads as a thick slab and
conceals too much of the entrance from the descending approach. Keep the
shelter candidate on visual hold rather than activating the surveyed
site. The exterior return lanes are useful terrain evidence; they do
not justify a live hunt or species assignment.
