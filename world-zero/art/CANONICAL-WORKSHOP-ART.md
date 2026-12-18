# Canonical workshop art (private Java 1.21.1 review)

Optional resource pack (format 34). It replaces the exact Workshop Visual Trial in an isolated, permissioned client; do not stack both or assume compatibility with extra carrier-model overrides. Nothing installs it or changes a resource pack, server, or datapack by default. Private Moraine Training and Cook remain OFF; a visual route does not make their items obtainable.

Run with Python 3 and Pillow. Use the existing private artifacts by filename as shown; their full SHA-256 values and the stock client JAR SHA-1 are hard-pinned in the compiler. Use a new output directory.

```bash
python -B world-zero/art/bind_canonical_workshop_art.py \
  --base input/ORIGINS-Workshop-Visual-Trial.zip \
  --starter-art input/ORIGINS-Canonical-Starter-Art.zip \
  --field-art input/ORIGINS-Frostpine-Field-Art.zip \
  --review input/ORIGINS-Revision-de-Sprites-Lote-Actual.zip \
  --timber16 input/frostpine_timber_16.png \
  --issuer input/ORIGINS-Canonical-Tools-OFF.zip \
  --frostpine input/ORIGINS-Canonical-Frostpine-OFF.zip \
  --training input/Forge-Training-Private-OFF.zip \
  --cook input/Shore-Cook-Practice-Final-Replacement-OFF.zip \
  --stock input/official-textures.jar --out review-output
ORIGINS_ART_OUT=review-output \
ORIGINS_EXACT_VISUAL_BASE=input/ORIGINS-Workshop-Visual-Trial.zip \
  python -B -m unittest discover -s world-zero/art -p 'test_bind_canonical_workshop_art.py' -v
```

The reviewed workshop base is preserved except for the Frostpine Timber texture. The three canonical starter held models and selectors are unchanged: Stillwing Hand Axe (wooden axe / 423210), Stormkeeper Shears (shears / 423230), Ashford Pick (wooden pickaxe / 423232). Frostpine Timber (stick / 423211, Q1–Q3) receives separately authored literal-16 art. The additional exact existing routes are Moraine Training Pick (stone pickaxe / 423215) and Meltwater Trail Cake (bread / 423245). They retain stock vanilla models through adjacent thresholds. The output includes a producer/selector/texture receipt and a pixel plate on the pinned Java stock inventory slot. Both are offline checks, not a Minecraft-client screenshot or gameplay validation.

## Separate Rootweave variant, after paid identity was proven

`bind_rootweave_visual_trial.py EXACT-SWAPPED-COMPONENTS.zip
world-zero/qa/gameplay/evidence/Stormlee-TierII-V2-Public.json NEW-DIRECTORY`
requires both the exact prior optional pack and the allowlisted native
paid-issuance receipt. It adds a static sprite/model for shears/423274
and a fallback directly above that number, retaining Stormkeeper 423230
and all previous stock/adjacent shears behavior. This is a substitute
for the previous optional workshop pack, never a stack. It does not
contain the issuer, enable a profession, test harvesting, or claim
Minecraft client render approval. The canonical item and provenance
come from the existing private trial, not from anything in this ZIP.
