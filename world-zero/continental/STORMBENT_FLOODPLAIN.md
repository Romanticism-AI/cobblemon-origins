# Stormbent Floodplain

**Dry seasonal upland runoff, OFF.** The prior model was a generally unbroken northern Zapdos substrate. Stormbent cuts a branching, storm-shaped upland basin into real native ground and rises asymmetrically at selected outside banks. The northern outlet is lower than the southern head. A side wash exposes narrower shoulders and joins the main bed rather than emerging from a square excavated pool. It contains dry shoals and fine runoff silt. Clay marks areas below the relative ledge; exposed rock supports the steeper banks; patches of sheltered moss and gravel sit up on the flood fringe. Spruce forms are staggered in individually sheltered thickets, not an evenly planted corridor. Only stock fern and short-grass forms suggest low reedlike growth; no native sugar cane or water dependence is implied.

The candidate never places liquid. Concave catchments can hold a shallow pocket in a hypothetical rain scene; there is no fluid propagation, climate rule, fishing spot, profession node, or active quest. The focus is physical river-like terrain with actual walks on the dry banks, not claiming a hydrological simulation or accessibility from every signed location.

- Exact input native successor dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818. Only r.3.-3.mca differs. It is absent from the old signed archive; Thunderhead’s r.3.-2 and the existing resource sites on other regions are unchanged along with the 53 other region members.
- 89,120 exact columns surveyed, 10,166 lowered by up to 11, 3,616 raised by up to 6. 59 connected spruce forms and 111 rooted smaller stock forms.
- Independent reparse: 14,440 newly occupied cells, 50,050 vacated; four vegetation cells replace newly cut rock. All 119 changed packets read with Mojang 1.21.1 RegionFile, NBT and block-state codec: 269 sections, 389,136 dry states. Same exact chunk footprint.
- Independent dry graph: all 21 signed positions and all 42 signed distances exact; five separately checked candidate bank legs of 74, 49, 36, 46 and 126 edges. Their sum 331 is a geometric interwaypoint walk, not an MMO quest or native player run.
- Two focused geometry/rooting controls and a byte-identical native repeat build.

    python world-zero/continental/stormbent_floodplain.py LATE.zip AUTHORED_SUCCESSOR.zip STORMBENT_OFF.zip --diagnostic STORMBENT_FIELDS.npz
    python world-zero/qa/verify_stormbent_floodplain.py LATE.zip AUTHORED_SUCCESSOR.zip STORMBENT_OFF.zip SIGNED_LATE_ROUTES.json --fixture STORMBENT_CHANGED_PACKETS.zip
    python world-zero/qa/verify_stormbent_floodplain.py LATE.zip AUTHORED_SUCCESSOR.zip STORMBENT_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py STORMBENT_CHANGED_PACKETS.zip --server-jar PINNED_MOJANG_SERVER.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_stormbent_floodplain.py -- AUTHORED_SUCCESSOR.zip STORMBENT_OFF.zip PINNED_MOJANG_CLIENT.jar Eyes

**Visual hold:** Riparian shapes and actual depth are visible in the stock matched review; one bright continuous dry bed and stepped shoulders still read too strongly as an engineered cut. No real client session or runtime activation was used.

Candidate SHA256: fbe12f8c950751e062a43787d4010742e12bdb7c6aa696012fb805344ad59959. See the [offline evidence](../qa/evidence/Stormbent-Floodplain-Offline.json).
