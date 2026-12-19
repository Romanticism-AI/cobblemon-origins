# Blackglass Rivet: source-only 16px review

The candidate is independently keyed pixel by pixel. It has a broad solid head and a short blunt cylindrical stem. At 1× it can still read as a peg instead of a specific rivet, especially on dark backgrounds. The light/dark slots are offline swatches, not Minecraft client frames. Only the adjacent ingredient reference is resized; both Rivet images are 16×16.

Use Python 3 and Pillow in a checkout. Run once with a new output directory:

```sh
python -B world-zero/art/blackglass-rivet-review/review.py \
  inputs/ORIGINS-Workshop-Visual-Trial.zip \
  inputs/ORIGINS-Canonical-Workshops-OFF.zip review-output
```

The compiler pins both archives and checks the three actual Q1–Q3 OFF issuers. It verifies that copper_ingot/CMD 423243 already selects the flat Rivet model, with Cistern Fitting 423244 and the vanilla fallback at 423245 intact. It emits only an unbound candidate PNG, comparison PNG, and JSON receipt. No resource pack is built or touched; no installed texture, held model, recipe, identifier, or gameplay changes. Wrong archives fail without creating an output directory.
