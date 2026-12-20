# Slatejaw Gully · proposed Gible Level 8 habitat

[The Pokémon Company’s Gible reference](https://www.pokemon.com/es/jcc-pokemon/cartas-pokemon/series/sm5/96/) places the species in caves, with an ambush near the mouth. Slatejaw turns that premise into geography: a lower bend off the signed Kilnward road between Blackglass Hoist and Ashen Crown, a dark offset burrow below basalt overhangs, and actual sight separation on the retreat. Gible here is a proposed Level 8 encounter role, not a live spawn, quest, combat gate, room guardian or evolution. The cave was sited to avoid the remote Charwake test and to match a usable stretch of progression.

The old waypoint at **(-732,150,2317)** continues to the existing low shoulder **(-732,139,2304)** by its original 17 dry steps. The new terrain turns north-west and opens into a gully with irregular cooled basalt ribs, exposed tuff/ochre lenses and a shaded burrow. It does not cross the older established route. The outer mouth at **(-774,133,2289)** is visible from the optional watch stance **(-766,134,2292)**. A natural promontory interrupts the exact native ray from the dry retreat decision at **(-750,137,2303)**. The watch stance has 27 dry edges to retreat and 11 to the mouth. That is a physical line-of-sight break, **not** a verified Pokémon AI leash or damage safety guarantee. The inner chamber **(-786,131,2287)** lies behind a real bent gap, entirely roofed and with no fluids or trap. It is not needed to walk the main MMO route.

## Exact scope

- Only native packet member r.-2.4.mca changes in the exact dc8 successor. 1,856 new XZ columns, 32,252 solid voxels, 539 deliberately left air voxels inside the carved chamber and throat. Existing original voxel IDs and floor coordinates are untouched. Fourteen new/retouched packets, seven newly allocated.
- Dry bank legs: 17 existing signed edge, 19 to retreat from low shoulder, 27 to Watch, 11 to mouth, 14 farther into the burrow. The exact signed road and distant habitat shelves remain distinct. This does not add active mining, obtainable drops, fire, fluids, resource site, or visible NPC.
- V1 was rejected from the same Watch standing eye because the mouth looked constructed as a square doorway. V2 breaks the roofline, narrows one side of the mouth, and adds a non-coincident basalt ledge and rough ash/tuff cheek. Both the old witnessed route and sheltered retreat still pass static collision/ray replay.

    python world-zero/continental/slatejaw_gully.py LATE.zip AUTHORED_SUCCESSOR.zip SLATEJAW_V2_OFF.zip
    python world-zero/qa/verify_slatejaw_gully.py LATE.zip AUTHORED_SUCCESSOR.zip SLATEJAW_V2_OFF.zip SIGNED_LATE_ROUTES.json --fixture SLATEJAW_V2_CHANGED_PACKETS.zip
    python world-zero/qa/verify_slatejaw_gully.py LATE.zip AUTHORED_SUCCESSOR.zip SLATEJAW_V2_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py SLATEJAW_V2_CHANGED_PACKETS.zip --server-jar OFFICIAL_MOJANG_1_21_1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_slatejaw_gully.py -- AUTHORED_SUCCESSOR.zip SLATEJAW_V2_OFF.zip OFFICIAL_CLIENT_1_21_1.jar Eyes

Stock custom review uses exact native data and matched old road eye. The new Watch/retreat eyes have no earlier native placement (so cannot honestly have matched historical natural stances), and are presented separately. No native client, mobs, Cobblemon, behavior, permission, server or rewards are activated.

Candidate SHA256 48c6cbc99f51719dfe7cdc925bd9f427a3eff35fae3c6729f620f0d8fa8ced25. See [offline evidence](../qa/evidence/Slatejaw-Gully-V2-Offline.json).

V2 proof: shortest dry travel from Emberwell to mouth is 5,072 edges; from Blackglass Hoist 1,110 and from Ashen Crown 1,299. All 42 signed campaign distances remain exact. On the proposed retreat path, the mouth is first screened after nine steps from Watch and an alternate exact dry 18-edge suffix keeps the mouth hidden until the retreat marker, with no re-exposure along that suggested route. That witness is not a claim about combat safety.

Mojang decoded all 14 edited packets, 38 sections and 37,645 dry voxel states. The rebuilt archive is byte-identical. **Visual hold:** the nearer mouth reads as an irregular cave; the raw surrounding skyline and high-road crag silhouette still need terrain integration. Nothing was installed.
