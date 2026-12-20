# Seven signature models: standalone offline preview

This optional **do-not-install** art proof connects the exact v0.22 design identity
to the exact root-reviewed Java mesh and atlas for Rift Scepter (F007),
Riverhull Shield (F026), Fortune Mosaic (F029), Rimeglass Nozzle (F030), Drift
Reed Bow (F040), Renewal Axe (F063), and Cinderrail Focus (F065). Identity, role,
slot, species, model number, and the 21 source asset digests are pinned.
It leaves 95 resolved descriptors without a bound mesh in this layer and
four unresolved named designs untouched. It does not issue, equip, animate,
authorize, select any installed class, or validate visual quality in-game.
The inventory PNGs are packed as exact reference assets; the 1.21.1 selector
uses the Java mesh and its authored GUI transform, not the flat PNG.

Only one Minecraft selector changes, for the unassigned draft neutral
carrier Heart of the Sea. Its default parent and texture come from the
exact official Java 1.21.1 client; each integer threshold is immediately
followed by an exact copy of the unchanged stock model at threshold + 1.
No old Rift Ring or other issued carrier may be composed into this preview.
The old integer custom-model-data predicate controls appearance, not access
or custody, and the preview deliberately does not pretend otherwise.

Build the exact OFF registry per `SIGNATURE_EQUIPMENT_REGISTRY.md`; its
artifact SHA-256 for this proof is
`2cb2f2a9a68bfff1778dcfa88f92edcf531468af7d0a03c0f9ec68f584f32fc9`.
From the repository root, with `ART` pointing to an empty output directory:

```sh
W=world-zero
export PYTHONPATH="$W/art/pursuit_horn"
python3 -B "$W/art/rift_scepter_editable/export_rift_scepter_review.py" \
  "$W/art/rift_scepter_editable/rift_scepter_source.json" "$ART/rift-scepter-java-review"
python3 -B "$W/art/rimeglass_nozzle_editable/export_rimeglass_nozzle.py" \
  "$W/art/rimeglass_nozzle_editable/rimeglass_nozzle_source.json" "$ART/rimeglass-nozzle-java-review"
for piece in fortune_mosaic riverhull_shield renewal_axe drift_reed_bow cinderrail_focus; do
  name=$(printf '%s' "$piece" | tr _ -)
  python3 -B "$W/art/$piece/export_review.py" "$W/art/$piece/manual_source.json" "$ART/$name-java-review"
done
python3 -B "$W/equipment/signature_art_preview.py" --registry "$REGISTRY" \
  --client "$CLIENT" --reviews "$ART" --out "$PACK"
ORIGINS_ART_REGISTRY="$REGISTRY" ORIGINS_ART_CLIENT="$CLIENT" ORIGINS_ART_REVIEWS="$ART" \
  PYTHONPATH="$W/equipment" python3 -B -m unittest -v test_signature_art_preview
```

The verified output SHA-256 is
`8e231b4175399efb5a4fa699951bea9550bcd1c9668a9ad35fdc5619430b2690`.
For real client model decoding and override evaluation offline, use the
exact Java 1.21.1 signed client JAR above and its compatible official
dependency classpath (the pinned dedicated server dependencies also
suffice for this audit). Set `CLASSES` and `LAUNCHER` to separate new
directories and `CP` to the official JAR plus the explicitly enumerated
dependency JAR files.

```sh
javac -proc:none -cp "$CP" -d "$CLASSES" "$W/equipment/native/SignatureArtClientAudit.java"
javac -proc:none -d "$LAUNCHER" "$W/equipment/native/SignatureArtAuditLauncher.java"
java -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -Xmx220m -cp "$LAUNCHER:$CP" \
  origins.equipment.SignatureArtAuditLauncher "$CLASSES" "$PACK"
```

The separate unsigned fixture classloader leaves official JAR signatures
untouched. Actual Minecraft model parsing and `ItemOverrides` resolve
180 cuboids and seven exact IDs on a native ItemStack; 3,715 consecutive
integer selector values, four extreme values, and a component-less stock
stack were checked. The bakery in the fixture only returns unique
non-rendering markers for resolved model paths. Nothing creates a client
window, bakes textures, loads a world, signs a player in, or runs combat.

Keep the art-only selector independent of authoritative equipment. A
released gear ID needs a real recipe/entitlement, serial-bearing native
issuance, and durable custody evidence. Replacing the preview payload with
a model-bearing cosmetic is not an issuance implementation.
