# Cistern Fitting optional client pack (Java 1.21.1)

Use **one** ZIP in a private Java 1.21.1 client. To preview against an otherwise
vanilla copper item set, build the stand-alone ZIP. If another resource pack
edits the copper-ingot root, use a reviewed merged ZIP instead of stacking two
copper roots. This is not installed by the project and contains no gameplay
code, recipes, or item issuance.

```sh
python world-zero/art/cistern_fitting_client.py --source world-zero --out ORIGINS-Cistern-Fitting-Optional.zip
python -m unittest discover -s world-zero/art -p test_cistern_fitting_client.py
```

To keep another compatible asset pack's roots and textures, add
`--reviewed-underlay EXISTING.zip --underlay-sha256 REVIEWED_SHA256` to a new
output filename and use the resulting ZIP in place of the input ZIP. The
builder refuses a preexisting 423244 override, unsafe mount entries and
copper override shapes it cannot safely preserve. An existing Blackglass
Rivet override at 423243 survives, including any prior continuation at
423245; in the unmodified vanilla case it looks like vanilla copper.
No separate one-off Rivet icon is introduced.

In 1.21.1 a single legacy CMD override selects the same model in all display
contexts. The pack uses the voxel model in hand and in GUI. The flat 32 px
icon remains a separate namespaced reference and in the original editable
candidate; it is not the in-game GUI selection. Q1–Q3 all use the same CMD
423244 and retain their existing names and data. No client was opened for QA.
