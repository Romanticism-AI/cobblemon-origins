# Native 32px: working art calibration (not a resource pack)

The previous, rejected redraws are not included as assets.
This calibration is about form and materials, deliberately limited to two active
subjects instead of mass-replacing a catalog. All artwork is authored directly
as palette labels in the 32×32 grids; the exporter does not invent any pixels.

**Ashford Pick.** In [ParakDraw's in-game gallery](https://www.curseforge.com/minecraft/texture-packs/medieval-tools-pack-32px/gallery)
I compared where a 32px pick stops reflecting light and where its shaft joins its head.
I also inspected [Faithful's actual item sprites](https://github.com/Faithful-Resource-Pack/Faithful-32x-Java/tree/1.21.1/assets/minecraft/textures/item)
and [Museums Victoria's miner's pick](https://collections.museumsvictoria.com.au/items/404643).
The last drawing looked stamped because it depended on a uniform dark outline and
two broad tips. The new drawing places stronger light partially on the bevel,
narrows the working point, joins it to a straight haft with an exposed copper collar,
and uses quieter warm clusters on the underside of the handle. Existing identity
423232 is unchanged.

**Lullaby Microphone.** [Shure's historic Unidyne 55 materials](https://pubs.shure.com/view/guide/55/en-US.pdf#page=1)
give a visual construction reference: slots are openings into a housing, not
decorative marks; the alternative retains ORIGINS' separate rose yoke, ivory
capsule and plum grip. The face and darker side are separated by angle, the leather
reflects much less light than the capsule, and the yoke does not become a single
opaque block. F002 identity and the existing 3D model are unchanged.

No references have been traced or bundled. Quality is not presumed approved.
Rebuild PNGs with `python export_pixels.py output` (Pillow).
The review board contains native 32×32 areas and integer zoom on test backgrounds.
