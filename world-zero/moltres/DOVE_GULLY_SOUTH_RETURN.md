# Dove Gully South Return

The private trail candidate addresses one navigation gap in the added bank:
finding the 94-step retreat from the landing back to Ashford Road. Flush
polished-tuff stones follow the existing south route. Open runs step between
stones up to eight walking edges apart; steep and turning sections may require
a shorter cue. This is an outbound descent cue, not a signposted invitation
to go up from Ashford Road, and not a new hunt.

Build from the pinned outputs documented in [the exact-host join](DOVE_GULLY_EXACT_HOST.md):

```sh
python3 world-zero/moltres/dove_gully_return_trail.py \
  --archive "$T/native-dove-gully/Dove-Gully-Exact-Private-Host-Region.zip" \
  --proof "$T/native-dove-gully/Dove-Gully-Exact-Private-Host-Proof.json" \
  --out "$T/dove-south-return" --server-jar PINNED_MOJANG_1_21_1_JAR
python3 -m unittest discover -s world-zero/moltres -p 'test_dove_gully_*.py' -v
```

Only the material of 40 existing top supports changes across six chunks.
No floor heights, air cells, dry stances, trail permissions or runtime are
changed. The original region timestamp table and 148 other chunk packets are
byte-identical. Geometry reports eye-to-stone visibility sampled along the
intended descent, without claiming texture contrast or native visual quality.
Mojang's 1.21.1 offline reader accepted 154 chunks, 338 sections and 232,931
dry blocks. Do not install this region over a save; the output is a private
variant, not a running server or playtest.
