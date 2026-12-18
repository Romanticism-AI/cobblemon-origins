# Cistern Buckler · original optional art

Non-signature Moltres Blacksmith trial shield. The compact blackglass form
comes from a repurposed cistern hatch with the original water-level index
still visible, warm copper repairs, a braced basalt toe, timber staves
and a cloth grip on the reverse. The 32-pixel inventory sprite retains
the asymmetry and the small patina marks. The 29 named elements, RGB 64×64 UV
atlas, front/back orientations, icon and idle/raised Java models share the
same authored materials. CMD 423279 matches the separate private shield
candidate and does not alias a species item.

    python -B world-zero/art/cistern_buckler.py --out NEW_EDITABLE_ZIP
    blender --background --python world-zero/art/render_cistern_buckler.py --       NEW_EDITABLE_ZIP NEW_STUDIO_DIRECTORY

The editable ZIP contains original art and namespaced item models; it does
not override vanilla or issue equipment. To review it on a licensed,
isolated Java 1.21.1 dev client, supply the **pristine** shield-model JSON
from that client and pack separately:

    python -B world-zero/art/bind_private_cistern_buckler.py       --pristine-shield-json EXACT_STOCK_SHIELD_JSON --out NEW_PREVIEW_ZIP

The optional binder rejects an already customized shield override table.
It switches only exact CMD 423279 in both ordinary and raised cases;
all lower and higher IDs retain pristine idle/blocking behavior. Do not
stack it with another resource pack owning the shield dispatch. Tests
check exact editor-to-native UV correspondence, image alpha/size,
byte-reproducible output and predicate fences. Blender verified the exact
pose-independent authored cubes/atlas; it did not verify a Minecraft
framebuffer, shield pose, recipe, equip action or release.

### Exact art pairing and native equipment check

The optional builder was exercised on the unedited shield model from the
Mojang 1.21.1 client ZIP, after verifying the client SHA-1 from Mojang version
metadata. Only the required stock model JSON was extracted; the game binary
is not included. The byte-pinned source model SHA-256 is
`619a4d34e2ebea521f300ead8b961aa4a275a291949823af8371da1d92eed13e`.
The optional resource pack SHA-256 is
`e4d65e54211d9b298a379e18b6cc27da8e19895b748e005b07defec6aa59190a`.
Idle/blocking mapping was checked for CMD 423279 and neighboring values, but
a graphical Minecraft frame or held-pose test is not claimed.

The separate native vanilla Buckler recipe fixture issued exactly one
authentic CID 423279 shield at four real Copper, preserving three Copper
and the last pick use for repair. Three Copper first refused; repeat after
the paid shield refused; the client then observed the exact item and tag in
the real offhand. The disposable fixture saved and stopped cleanly with
zero unexpected reads. Native equipment receipt SHA-256:
`b4368b075ab8b72021b551e54b982758bbef4d26343cbb03ec96aeabf8b94194`.
Full-inventory rollback is guarded by exact structure tests and was not
exercised by that native run. No player-facing ten-slot ledger, shield
combat block, authenticated client, or public activation is implied.

The separate native capacity run then filled ordinary empty inventory slots
with inert cobblestone only. Full at four authentic Copper rejected without
changing stock, item, wear or progression. Opening one slot did not replay
the rejected order. An explicit retry produced one shield in that slot,
consuming one Copper and keeping the three required for repair. Cobblestone
was removed and the same actual shield moved to offhand. Clean stop.
Receipt SHA-256:
`74a71ecf7e73629bce6e814ee271cb2c18458370edc9fef605fb7c11b7c8fbf8`.
This exercises pre-debit capacity refusal, not fault-triggered post-debit
rollback or projectile blocking.
