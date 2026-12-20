# Rootweave Shears | Tier II review
Original manual 32×32 pixel study with asymmetric bypass blades,
copper hardware, and open woven-root handles. Existing Tier I
Stormkeeper has closed green loops; the existing Tier II study reads
as an almost vertical X. At 32px the new bypass shears read more
clearly; at 16px on dark backgrounds the crossed-tool ambiguity
remains. The optional model uses twenty-two connected rotated solid cuboids
and an original 64×64 atlas, with separate hand poses. The studio review exposed overly square blade ends, so two small tapered
cuboids were added; at some angles the shape remains closer to a crossed
metal tool than clean pruning shears. It is held for further visual review.
This is not a native client view, actual item issuing test, or active resource pack.

```sh
python world-zero/art/rootweave-shears-review/export.py new-review-directory
python world-zero/art/rootweave-shears-review/model.py new-model-directory
blender --background --python world-zero/art/rootweave-shears-review/render.py -- new-model-directory new-studio-render-directory
```

The optional exact Java 1.21.1 client JAR argument to the icon exporter
shows the original stock slot and shears in a comparison; it will not
copy those assets into the repository. Existing Tier I and Tier II
reference sources are the original starter_tool_sprites and
pixel_studio_tools_specimens functions. Neither is changed. The new
study uses separate names and emits no selector or pack registration.
