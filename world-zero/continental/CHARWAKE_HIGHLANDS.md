# Charwake Highlands

A reshaped part of the far Moltres plateau, north of Cinderwake and outside the known dungeon authoring regions. The starting surface was a nearly uniform, gently rising native substrate. Charwake forms a dominant eroded flow rib rather than a dotted chain of cones. Irregular oblique buttresses follow the flow. A lower wash scoops west into drying ash; a smaller branch separates in the lowest reaches. Weathering tracks slope, low concavity and exposure: fine deposited ash at low grade, ochre altered soil, exposed dark rock on steep ribs, and discrete shallow growth pockets in some cooler benches. There is no active lava, water, hazardous status, ore claim or spawn.

The code pins the exact dc8 native successor and the original matched substrate. It does not touch any nominated dungeon region, Cinderwake, or geometry in the signed reference. The target r.-1.3.mca is absent from that original late-route archive and is byte-identical in dc8, a22 and the exact matched pre-ecology substrate. This compiler cannot edit an originally authored packet. No outside-region geometry can change. The topography here is a geographically coherent optional landscape, not a new signed route or player quest. Camera images are standing-eye crops, with stock block textures from the exact 1.21.1 client JAR; the client did not run.

- 223,007 exact native columns reviewed. 22,984 sculpted upward up to 16 blocks and 14,204 eroded up to 12 blocks.
- Native gross delta: 156,591 rock cells built, 69,223 earlier substrate rock cells cut, 63 fern sprouts. Ten sprouts replace a just-eroded voxel at its old coordinate, so independent occupancy differs by +156,644 and −69,213. All plants sit on native moss only.
- 612 patched chunks in a single region, other 54 Anvil region bytes exact. No chunk coverage changes. Zero original authored or dungeon packets exposed to the edit.
- Texture-only substitutions are not physical topology changes. Direction of light and dry sky are fixed for both stock renders and do not claim game lighting.

    python world-zero/continental/charwake_highlands.py LATE.zip AUTHORED_SUCCESSOR.zip MATCHED_SUBSTRATES.zip CHARWAKE_OFF.zip --diagnostic CHARWAKE_FIELDS.npz
    python world-zero/qa/verify_charwake_highlands.py LATE.zip AUTHORED_SUCCESSOR.zip CHARWAKE_OFF.zip SIGNED_LATE_ROUTES.json --fixture CHARWAKE_CHANGED_PACKETS.zip
    python world-zero/qa/verify_charwake_highlands.py LATE.zip AUTHORED_SUCCESSOR.zip CHARWAKE_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py CHARWAKE_CHANGED_PACKETS.zip --server-jar PINNED_1_21_1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_charwake_highlands.py -- AUTHORED_SUCCESSOR.zip CHARWAKE_OFF.zip PINNED_MOJANG_CLIENT_1_21_1.jar Eyes

Exact candidate SHA256: a48544e0c6ba8ba62c0f759a3b64f0a5a6c8c58116c860d4ba436cfc209e6b5c. Not installed. See [offline evidence](../qa/evidence/Charwake-Highlands-Offline.json).

**Visual hold.** The stock comparison gives better silhouettes and a physically deep wash that did not exist at all before, but the longest upper shoulder still reads as a continuous dark wall from one angle. The soil pocket is convincing at one edge but too uninterrupted from one ground camera. The moving player, actual lighting and adjoining unnamed raw slopes still require review.

Native proof passed: all 21 positions and 42 signed dry distances match exactly; official Mojang decoded the changed-packet fixture's 612 chunks, 1,228 sections and 2,277,577 dry blocks. Two independent geometry controls passed, and the second full build is byte-identical.
