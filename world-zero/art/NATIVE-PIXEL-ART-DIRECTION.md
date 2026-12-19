# ORIGINS inventory art: native pixel workflow

Correct item IDs, good file exports and distinguishable colors are not
art approval. The initial atlas-style sprite batch and workshop routes
remain technical inputs, not the new visual reference.

## References and what changes

- [Jasper Boerstra's Mojang texture interview](https://www.minecraft.net/en-us/article/try-new-minecraft-textures):
  reduce excessive antialiasing; keep crisp, relatively flat forms; apply a
  coherent visual technique across the pack. This does not mean copying a
  stock sprite or reusing one diagonal silhouette in every item.
- [Cure's first-hand pixel art tutorial](https://pixeljoint.com/forum/forum_posts.asp?TID=11299):
  organize pixels as connected masses with intentional edges. At 16×16,
  tiny repeated details, long doubled contours, and smoothing between every
  value consume pixels the silhouette needs.
- Compare against the actual Java 1.21.1 client item assets, not images
  rendered at unknown resolution. Cookie, copper ingot and shears use
  differently proportioned silhouettes with few opaque color families.
  This suggests a small working palette for each material, not a rigid
  palette count imposed on every icon. Unrelated stock pixels never enter
  the redrawn PNGs.

## Review process

1. Choose a specific held/physical form and its most diagnostic edge or
   void. Draft that shape directly on a 16×16 grid before adding color.
   Timber is a split billet; the clasp points away from the throat;
   the fitting has an open jaw that is not an ingot or ring.
2. Paint 2–4 broad light/midtone/shadow groups that describe material.
   Use a shared light direction and discard details that only appear in
   zoom. Use transparent pixels deliberately, not as a decorative halo.
3. Review an original 1× slot on light and dark backgrounds with its
   likely neighbors and Minecraft references. Enlarge only to diagnose
   individual clusters. A written tooltip must not do the entire job.
4. Only after a small group meets that visual standard should replacement
   work repeat at catalog scale. Keep rejected drafts and generated
   exports out of the installed/default pack; where a retained held model
   exists, inventory art is a separate asset. Runtime/client QA is its
   own approval step, not evidence of taste.

The first round covers Trail Cake, Cistern Fitting, Hushbead Choker and
Frostpine Timber. The next studies make Stormfern Fiber's tied stems,
Blackglass Copper's fractured host and Frostiron Ingot's flat worked
planes distinct before coloring. Raven Down is an archived drop study
only. The equipment set separately studies Wickglass Lantern,
Ribshell Buckler and Concord Prism.

The optional `swap_native_inventory_studies.py` personal-review pack can
replace exactly five flat PNGs already routed by the earlier approved-
provenance workshop pack: Timber, Cake, Fiber, Copper and Ingot. It
requires the exact previous ZIP, replaces only those five art files and
the pack label, and is a substitute, never a stack. No equipment, Raven
Down or Cistern Fitting texture is swapped: their current identities or
3D context do not establish a safe flat sprite override. The generated
ZIP is unmounted, and neither it nor this larger set of studies is
catalog-wide visual approval. The stock files are references only and are
not part of the raw sprite exports.

The `--components` variant adds three exact flat routes: Blackglass Rivet,
Stormfern Wrap and Reedlock Poultice. Stillwing Repair Kit is drawn for
review but stays outside the pack: its current model uses a held atlas,
not an isolated inventory PNG. This version also replaces, never stacks
with, the earlier optional workshop previews.

## Blind inventory checks

An independent reviewer saw 19 randomized, unlabeled drawings on stock
and dark slots. The first pass recognized a crystal, a feather, an ingot
and a collar, but read the kit as a belt, the rivet as a mushroom, the
fitting as a claw, the charcoal-like copper as a glowing pebble, and the
timber as an unidentifiable dark lump. Down read as ore. The wrap worked
as a roll; neither the shell shield nor the cloth poultice read securely
as their intended object.

Seven icons were revised and independently shuffled for another read.
Copper read as rock with a gold vein and timber as cut wood across both
backgrounds. The fitting read as clamp/buckle rather than animal claw.
Down no longer read as ore but still looked like a coral/twig sprig.
The rivet now reads as a small mallet rather than a mushroom, so its
specific metal-fastener silhouette still needs work. Poultice and repair
kit remained the least identifiable. These are two small internal reviews,
not a user study or a Minecraft-client approval; don't use positive code
checks as acceptance for the uncertain artwork.

## Scope achieved in the current study set

The [literal issuer audit](NATIVE-PIXEL-ISSUER-COVERAGE.json) verifies
redraws for all 13 actual carrier/CMD pairs that the pinned historical
rehearsal exposes as literal command output. Seven of those have optional
flat routes; the separate private Cake recipe makes an eighth. The
historical writer scan is a real bounded comparison, not a dynamic
item-registry census, not a claim that all 299 archival inventory states
have been or should be promoted, and not a mounted resource pack.

The [archived editorial queue](NATIVE-PIXEL-LEGACY-QUEUE-SUMMARY.json)
distinguishes completed native studies from the older batch that the
owner rejected. It prioritizes base-family drops and intro recipes
ahead of historical evolved-family art. Archived gear, optional current
producers and wayfinding have separate scopes. An archive code in this
queue is never an instruction to issue that item.

## Small-batch first-read test: workshop and boots

A nine-icon unlabeled pass at 16×16 with both native-slot and dark-slot
backgrounds changed the next work order. The separate Wading Boots
silhouettes still looked like two bars; Stillwing Repair Kit did not read
as a kit; the round-ended Frostpine Timber looked like a mushroom or bun
to one reviewer. The alternate Blackglass Rivet read as a fastener-like
key or pin, not reliably as a rivet; Reedlock Poultice looked like a
bulb or sprig. The reviewed Thermal Mantle read as pincers. The ambiguity
outweighs the existence of already exported PNGs.

`pixel_studio_workshop_revision.py` generates a separate candidate
board for five redrawn silhouettes. It turns the boots' toes outward;
changes timber to a long split billet with parallel cut faces; arranges
the repair kit in a hinged case; foreshortens the rivet with a single
head and narrow stem; and distinguishes the gauze pad from its herb.
None of these new alternate files is installed or selected by a route.
The retained art and the new candidates can be compared at 1× before
changing any exact route; still reject category errors at that scale.

A second independent first-read pass identified the new split timber as
wood and the revised Wading Boots as boots on the stock slot. The boots
were still less distinct on a dark slot. The new case read as a toolbox
or cartons; the herb pad as a stuffed leaf; the slim rivet as a tool;
one asymmetric mantle candidate looked like meat. That mantle was
discarded. A wider draped alternate remains a new untested drawing,
not a proven solution. Do not promote ambiguous candidates automatically.

Only the split Timber candidate is wired into a **separate, unmounted
review ZIP** by `bind_timbershape_review.py`. It uses the exact preceding
Rootweave workshop pack and an existing stick/CMD 423211 route. The
binary file comparison must show exactly one PNG change. Selectors,
other item art, the display model, gameplay behavior and archival work
remain untouched. This ZIP replaces, never stacks with, that previous
optional pack. The route verification is not Minecraft visual approval.

## Detecting repeated cutouts without grading art

Before assigning or refreshing a texture, run
`inspect_inventory_silhouette_overlap.py` on the source-only bundle. It
compares 16-pixel alpha footprints while allowing at most two pixels of
translation, without scaling or flipping. Use the list to find candidates
that need a side-by-side review; similar silhouettes can still correctly
describe similar items. The tool does not read color, scoring rationale,
in-game appearance or meaning, and it does not replace an unlabeled read.

Two concrete fixes: Squirtle Hull now has a notched shell opening and
steep back instead of a cake-shaped oval. Its maximum native alpha
overlap with the unchanged Trail Cake fell from 92.7% to 72.7%.
Treated leather now narrows into a curved cut with a rolled edge, while
cloth keeps a rectangular weave and fringe; their overlap fell from
90.4% to 74.1%. These are bounded checks for those pairs, not scores of
artistic quality. In particular the shell still can look helmet-like,
and the actual Java slot has not been rendered by a client here.

In a further nine-icon first-read sample, the new Squirtle Hull was
seen as a hook-shaped shell or shrimp, not as cake. The unchanged
Trail Cake read as embers; the current Listón I read as a gold ingot;
and turned leather still read as an unidentified bent scrap. The
separate trial board therefore also includes a paler cut-slice cake
with a crumb and caramel-colored band. Leave it out of the active and
optional routes until reviewed; changing older pinned sprite bytes
would also silently invalidate a separate set of exact review inputs.

The cut-slice prototype in the next unlabeled review read as a slice
of pizza or toast rather than embers; that is a food-category gain, not
a claim that it clearly reads as cake. The blue bowl read as broth on
both backgrounds. The scalloped buckler read as fangs; the garnet mantle
read as a floral bundle; the repair case read as stacked cups. These
three are not candidates for an install decision. The curved leather
still appeared hook-like despite a better alpha separation from cloth.
Do not report the lower metric as successful object recognition.

`author_inventory_blind_board.py` reproduces those unlabeled comparison
plates for a named selection of exported studies with the pinned Java
stock slot. It paints the exact original 16×16 pixels at the same
coordinates in both backgrounds, randomizes order using an explicit
seed, and stores item names in a separate key. The renderer does not
load a client or make an art decision. Show only the PNG on first read;
use the key afterwards instead of putting tooltips or intended classes
beside the drawing.

Workshop candidates remain separated from the existing registered visuals.
After hardware was read as a hammer or a key, the alternate Rivet uses
a broader low-profile cap and a short angled shank. The alternate
Poultice is a square folded pad with herb filling and a loose thread,
rather than a standalone green leaf. These changes are hypotheses for a
later unlabelled read, not a pack assignment.

In the fourth unlabelled sample, both the promoted Wading Boots and the
archived blue broth were recognized on both backgrounds. A fuller
outline improved the buckler from apparent fangs to a shield-shaped
badge, but not clearly held equipment. Several alternates still failed
their exact category: the microphone looked like a key, the Rivet
looked like a hammer, and the padded Poultice looked coiled. They are
kept as design comparisons, not automatic replacements.

Coal Ember and Copper were another close native cutout (88.9%).
The ember now stands on a tall dark fractured profile with an exposed
warm core. Copper retains a low gangue seam. The same alpha diagnostic
now reports 60.0% for the pair without changing either historical code
or assigning a modern Numel drop. Naming recognition and source
geometry remain separate from that numeric check.

## Single-object shapes: F001 and F010

A further unlabeled 1× check gave four distinct failure modes: the paired
Stonefist expression looked like rings/ornaments; the thumb-spread glove
looked winged; the ribbon looked like an animal; the microphone still
looked like a key. The tall-draw bow, used as a control in both trials,
read as a bow on both backgrounds. The pins below are comparison
evidence, not measurements of how many players agree.

One new Stonefist thumbnail puts asymmetrical rock knuckles and a short
leather cuff in a single forward-facing, closed glove. One independent
reviewer tentatively saw a raised glove on both backgrounds at 16×16.
A second saw a buckler in light and a small pack or badge in dark.
The side-angle alternate read as meat on a bone and was
discarded; the paired archive art and actual held mesh are unchanged.
The closed version only replaces the **source-only** native study; it
does not establish that the sprite reads as paired gear, and it was not
viewed by a Minecraft client or installed. Its review PNG SHA256 was
`3379c94918ce8b3e3e3d146f74a7486532b915879d48d2550d54128f03f82596`.

The draped ribbon went from a lobster to a flower/forked sprig in
the first test and the fourth, unbranched pennant draft still looked
like a wing in the second. Do not promote any of those F010 alternatives.
Its next silhouette must explicitly show a knot and attached folds,
not depend on pink and gold or a name. The unlabelled boards had
SHA256 `56972fca491e…` and `8685f3c3a4a6…`; no expanded-only vote
or matching color was counted as recognition.

A different 1× reviewer confirmed the revised bow and lantern on both
backgrounds, but called the new low-profile microphone a key or spoon.
The current alternative sometimes read as a microphone on light grey
only. Neither passes; making the head wider is insufficient unless the
speaker grille and the directional handle read together without color.

For the exported `Study-Index.json`, carry a sampled first-read only
when the saved study's full RGBA hash matches the reviewed drawing.
This prevents a nicer candidate board from silently endorsing another
asset with the same item name. The tall-draw Loom conclusion is bound
to its actual pixels and not the other bow poses. The earlier side-view microphone drafts were pixel-checked against the
export and did not match its bytes; their judgments are not transferred.
Unkeyed does not mean passed or failed. No first-read status installs a
texture or replaces watching the item in an actual client.

The broad open-loop F014 now replaces just the non-installable Wickglass
study (not its mesh, sprite route or effects). It was a lit lantern in two
independent reviews and a hooded portrait in a third. The new
square-front alternative was instead read as a barred gate and stays out.
The retained version is recorded as mixed; it is not client-approved.

The source-only Ashford Pick now has staggered tips and an angled shaft
instead of a symmetrical bar above a vertical handle. One independent
no-name review saw a pickaxe at 1× on both backgrounds; the old study
could look like a hammer. The check concerns the native flat study, not
the exact existing 423232 GUI model, which uses a shared UV atlas and was
not changed. The clasped repair-kit redraft read as a biscuit or brown
blob, so neither the current paper route nor its shared atlas is changed.

For Stormkeeper Shears, the new outline keeps two real openings in the
handles and offsets the cutting edges instead of drawing a symmetric X.
One independent test saw open shears at 1× in grey and dark slots;
the prior upright draft could read as tongs or crossed scissors on dark.
The exact 423230 model, atlas and GUI rules remain unchanged.

Reedlock Poultice now has a separate source-only compress study: broad
overlapping pale folds, a dark hem and a small herb seam. A blind reader
saw a folded pad or roll of cloth rather than a green leaf, but called
it food-wrap-like on dark; this is mixed, not a passed medical icon.
No optional route or older archived fixture is modified by this study.

Stormfern Wrap is now shown as a darker, blunt plant-fiber roll in the
studio export, distinct from the folded pale Reedlock pad. The thinner
diagonal study read as a pencil; the new one read as rolled leaves or a
green tied bundle. Recognizing the material as cloth is still uncertain,
so the rated study remains non-installable and the exact 423241 item
art and optional routes remain unchanged.

One further F010 comparison reduces the silhouette to closed satin folds
and a small open resonance loop. A blind light slot read was a hanging
strap instead of a lobster; the dark slot remained feather/tag-like.
This drawing ships only as a separate workshop comparison, not the main
F010 study, binding or a change to the Blockbench model.

The frontal F002 mesh study is now the source-only inventory entry: one
reader recognized a vintage microphone on both backgrounds; another
saw a framed mirror and sometimes a microphone. A newer diagonal grille
looked like a wand or club on dark and was not selected. No model,
selector, effect or client pose has changed.

The oval-band F007 study replaces the curved profile in the source
archive after the older cutout was mistaken for a blade. A different
reader recognized a ring or bracelet in the new edition. The low violet
fracture and its in-game interpretation remain unverified. The exact
archival Thermal Mantle study now uses broad folds instead of red
pincers; a reviewer called it a hooded garment or figure. Those are
improvements in silhouette, not approval of armor, art or item bindings.

In a new exact comparison, the Blackglass Rivet's shallower diagonal
tack version read as a metal fastener in light and dark. A new wider dome
was mistaken for a hammer and stays outside the export. The selected
study does not establish recognition as a rivet rather than a nail.
It adds no optional route and overwrites no rendering or gameplay file.

The separate Stillwing Repair Kit open-caddy study uses a rectangular
pine case, a two-column gap under the carry handle, and a steel open-jaw
tool that stands high on the opposite side. Against the native grey slot
and a dark slot at 1×, the case is clearer than the old diagonal cluster;
the jaw is still small enough to read as a fork or hook. This is a
source-only candidate, not a native visual acceptance. It changes no
selector, shared model atlas, or item ID (423212).

The next Stillwing kit retest keeps the case/handle as a coherent main
shape and uses a closed steel ring with a short shaft instead of the
split jaw. This drew no changes to the installed route. The old source,
open caddy and ring-spanner caddy were prepared as an unlabeled,
randomized true-size comparison on both slot colors. An independent
reader saw a chest or utensil caddy in the open variant, and a caddy
with a tall item or bottles in the ring variant. The older crossed shape
still had the strongest tool signal but was also read as weapons on
dark. Neither new design is selected. The next art pass should preserve
the case outline and emphasize one recognizable repair tool, without
adding loose vertical clutter.
