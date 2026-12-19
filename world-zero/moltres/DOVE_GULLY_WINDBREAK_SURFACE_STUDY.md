# Dove Gully Windbreak surface study (not installed)

This optional study replaces only the material palette of 571 local exposed
blocks in the exact Windbreak v1 sparse job. An angular dark buttress marks the
north view, a low pale tuff-and-stone scree fan distinguishes the south, and
a short dark rib anchors the end wall. The warm ash remains between the deposits.
The study changes no elevation, geometry, standable surface or safe exit.
It does **not** resolve the separate abrupt high-side profile, render the map in
Minecraft or authorize a hunt.

From the original survey eye (-1709.5, 105.62, 877.5), five closely-spaced
north rays now see basalt instead of tuff; five south rays see tuff instead of
terracotta; the five end-wall rays see blackstone instead of terracotta. The
ash recess still reads terracotta along the original five rays. These are
materials at the first solid hit in those four cones, not visual approval
or proof that the cues read from Ashford Road.

From the [Windbreak source build](DOVE_GULLY_WINDBREAK.md):

    python -B world-zero/moltres/dove_gully_windbreak_surface_study.py \
      --mask "$T/Continental-Masks.json.gz" \
      --source "$T/windbreak/Dove-Gully-Windbreak-Sparse-Job.json" \
      --out "$T/windbreak-surface"
    ORIGINS_WINDBREAK_SURFACE_MASK="$T/Continental-Masks.json.gz" \
    ORIGINS_WINDBREAK_SURFACE_BASE="$T/windbreak/Dove-Gully-Windbreak-Sparse-Job.json" \
      python -B world-zero/moltres/test_dove_gully_windbreak_surface_study.py -v

The result is an alternative review job, not an additive overlay. Never include
the v1 and revised windbreak jobs in the same archive. Nothing is installed or
enabled and previously validated v1 evidence stays immutable.

The official Minecraft 1.21.1 offline reader decoded 393 chunks,
855 sections and 526,551 blocks in the exact combined replacement review
(archive SHA-256 `9cf98fbbdbc6d99f8fc2761c622240f65d732e3a140cef520aeeab01f2b5753e`).
An approximate player-eye comparison with the pinned vanilla textures
makes north's darker basalt much more distinct, but the sharp sides
still resemble terraces. This is a material study, not approval of
the overall landform, a native rendering, or installed terrain.
