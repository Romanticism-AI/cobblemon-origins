# Windfeather Bow · ORIGINS alpha crafting pilot

Windfeather Bow is a reviewed Stage II Pidgey equipment design. The implemented part is its field study and workshop loop, not combat balance; see the accumulation register for the currently proposed recipe and Wind Barrage.

1. Reach character level 2 and study a wild Pidgey or Pidgeotto within normal observation range to learn the pattern.
2. Gather four `Dawn Quill` from Pidgey and one `Crest Pennant` from Pidgeotto through the existing wild encounter route. These are test substitutes for `Amber Plumage` and `Colored Feather`; no drop probability, stage or legacy material ID changed.
3. At the workshop south of Eira, prepare two `Listón I` (Carpentry) and one `Tejido I` (Tailoring). All inputs are tradable under the existing system.
4. Leave at least one standard inventory slot free. Open the ORIGINS workshop catalogue, choose **Windfeather Bow · Piloto**, and select **Fabricar**. The direct equivalents are `/trigger origins set 351` (read) and `/trigger origins set 352` (craft).
5. The bow is delivered first, the exact materials are consumed next, and one Carpentry practice is awarded. Missing materials, low level, unknown pattern, absence from the workshop, or full inventory result in no charge. Ordinary bow ammunition and firing still apply. Wind Barrage is not implemented in this slice.

The bow is a native Minecraft 1.21.1 bow with ORIGINS work tag `windfeather_bow` and CMD `423202`. The normal resource pack uses vanilla bow rendering for that reserved slot. The separate compatible Stage II art overlay, loaded above the normal pack, is needed for the bespoke model. The recipe does not require any art overlay or additional server-side plugin beyond the existing world dependencies.

No harvested prototype materials, published legacy gear IDs, or loot odds are overwritten. Integrate the final Stage II material names and drops only with a versioned economy migration.
