# Seven held stage33 silk/fiber inventory forms (OFF)

Exact current art report holds: shared Dune Fiber 640008, shared
Heat-Treated Fiber 640016, F023 Frost Silk 641092, F044 Tacking Silk
641176, F046 Tension Fiber 641184, F055 Dewspun Cord 641222, F087
Spore Fiber 641348. Shared drops retain their cross-family identity;
the old source drawing family is provenance only. Every category,
reserved model ID, and next integer fallback remains exact.

The previous manual pixel source and published 153-art report are
exactly pinned. Older actual pixels are reconstructed and verified
against published raw RGBA SHA, not substituted with an imagined
baseline. Stock 1.21.1 string/wheat/lead/dried kelp/feather are private
reference sources; no vanilla artwork copied to the candidate ZIP.

Loose fan, thick scorch-end braid, flattened open hank, tied adhesive
skein, taut bundle, beaded leaf-cord and short forked fungal filaments
are physically separate form concepts. The Dune Fiber and Spore Fiber
fan shapes are now structurally distinct; the rare Dewspun Cord's bead
is larger. All 21 old/new pairwise maximum-shift Jaccard comparisons
were calculated: 18 reduced, mean .62 → .48. Explicit rule:
three pairs worsen (Dune Fiber/Tacking Silk, Dune Fiber/Dewspun Cord,
Heat-Treated Fiber/Dewspun Cord). These remain real holds; visual
metrics cannot replace human first-read assessment.
The new Tension Fiber reads like a ladder/woven ribbon and the prior
narrow strand is editorially preferred; retain old rather than
overwrite on numerical difference. Generic lasso/knot/twig/zig-zag
read ambiguities also remain in other items, even though drawings
are more distinct as a group.

```sh
python world-zero/art/stage33-fiber-form-review/build_review.py \
 EXACT_JAVA_1_21_1_CLIENT.jar NEW_REVIEW.zip NEW_COMPARISON.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
 python world-zero/art/stage33-fiber-form-review/test_review.py -v
```

3 focused deterministic tests: exact prior identity, literal original
native connected/binary-alpha shape, the explicit mixed overlap result,
clipping refusal, and original-only archive roster. No new selectors,
updated live inventory assets, pack archive modification, client or
server boot. No native or independent aesthetic approval.
