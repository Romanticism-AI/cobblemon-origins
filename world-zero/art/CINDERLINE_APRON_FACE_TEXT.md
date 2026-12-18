# Cinderline Quarry: optional approach lettering

This is a private, **OFF** comparison on unchanged Twelve Fields, not the stepped-throat or south-cheek geometry. The Quarry Apron's existing calcite face carries a single fixed text display, 0.002 blocks off the block face: **CINDERLINE / QUARRY / < UPHILL**. That left turn is the existing northward climb. No terrain, discovery, resources, quest, gate or physical route changes.

From the checkout root, with Python and Pillow, supply the retained exact originals. File names in this example are placeholders; the paths need not be under the checkout:

```sh
python world-zero/art/cinderline_apron_face_text.py \
  --terrain /path/to/Twelve-Fields-Terrain.zip \
  --client /path/to/official-1.21.1-client.jar \
  --route-proof /path/to/Cinderline-Quarry-L3-Proof.json \
  --quarry-apron /path/to/quarry_apron.json \
  --out /path/to/new-review-directory
python -m unittest discover -s world-zero/art -p test_cinderline_apron_face_text.py
```

The builder verifies the exact terrain and Quarry region, authored calcite and signed route, and stock client glyph source. At each of five old east-facing standing eyes all 330 glyph-cell rays clear the terrain and have the same calcite backing. Successful output is a receipt and the fixed candidate ZIP, SHA-256 `62c44cc12bc7c1e2ef5add0cd20523eaa034c2b98846b494e17c1fab403f91ac`. Stock-textured offline player-eye previews found the lettering small but readable at the first stand and distinct closer in; they are not screenshots or evidence of in-game discoverability.

Nothing is scheduled or run by the builder or by loading the pack. The ZIP contains only two explicitly invoked functions. In a separately authorized disposable test, placement requires the exact loaded Overworld anchor, correct calcite and west air, and no nearby occurrence of the ownership tag. Removal checks type, UUID, tag and original mount. If unexpectedly moved, it intentionally refuses cleanup by that function. Explicitly remove the verified display before removing its pack in any such future test. The official 1.21.1 parser accepted both functions offline. The reader below reports a separate lifecycle test, not client acceptance or deployment.

A [disposable native lifecycle test](../qa/evidence/Cinderline-Apron-Label-Lifecycle-Vanilla-Public.json)
subsequently confirmed one display at the exact original mount after each
of two manual place calls, with exact native text, orientation and display
attributes. One scoped removal left the unrelated control marker intact.
After clean save a separate read-only inspection found zero labels and
the same single marker in the saved entity chunk. The sealed server had
zero players. The original live receipt's first save-reader error is
preserved separately from the later successful readback. No native
client view, player noticeability or deployment has been proved.
