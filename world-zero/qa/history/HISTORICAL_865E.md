# Reproduce historical 865e rehearsal without GitHub Actions

Only the source checkout, exact Stage II catalog, pinned Mojang 1.21.1
server JAR, Java 21, and Python 3.12 with Pillow 11.3.0 are inputs. The
historical workflow is .github/workflows/world-zero-ci.yml as of commit
271c5ad822d89e2ed30ffc4ed144683cc93a6456. It selected the catalog JSON
from design/stage-ii/catalog.json at commit
db6e4a11bef54f02b3838dcfdd11be0cc6a56882. Obtain that catalog separately;
the recipe pins its content digest and never downloads anything.

Run world-zero/qa/history/rebuild_865e.sh GIT_CHECKOUT CATALOG_JSON
OFFICIAL_JAR JAVA21_BINARY NEW_WORK_DIRECTORY. The checkout needs the
historic commit object; its files and current branch are not modified.
The recipe archives the exact historical tree, runs the historical
producer chain with local official parser inputs and keeps logs in the
new directory. No existing rehearsal ZIP is required. The output
path under that directory is source/world-zero/build/private-rehearsal/
ORIGINS-Private-Rehearsal.zip. Do not use a mismatch as an exact fixture.

Compared byte-for-byte **after** building independently:
865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6.
Fresh native region geometry matched
7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95.
The official Mojang decoder read 4,178 chunks and the historical doctor
validated 42 regions and 18 packs. The measured producer run took about
10m14s with Python 3.12.16, zlib 1.4, Pillow 11.3.0, Temurin 21.0.13.1 on
Linux. Expect time variation and retain at least 1 GiB free for transient
inputs. Pinning the final digest is the reproducibility acceptance gate.

The historical workflow also ran static tests, unrelated exports,
artifact uploads and live Vanilla QA. They are not needed to reproduce
this output and are not run by this recipe. Only Mojang parsers and
native file codecs are invoked. No server, EULA, network, GitHub upload,
authentication, gameplay verification, or production activation.

## Historical cooperative regression versus current World Zero

The cooperative World Zero CI lanes exercise the published 865e fixture.
They must not read the output named `ORIGINS-Private-Rehearsal-Local-Only`,
which is rebuilt from the current branch and has its own checks. The two
editions legitimately differ in canonical packs; successfully exercising one
does not certify the other. No fresh hash is added to the 865e allowlist.

Each historical lane prepares its own Mojang parser/JAR and uses the
pinned-input composite. The world, systems, mobility and combat lanes
rebuild from exact historical source to obtain the proof/job inputs for
their companion pack compilers. The systems lane additionally verifies
the exact historical Meltwater companions. Fieldcraft can reuse the
retained 865e archive and falls back to the same source recipe. The
lane helper refuses a different base and verifies the historical build's
copy against the one supplied to the game wrappers. No historical save
is uploaded again; only the existing scoped receipts are uploaded.
A failed/missing fixture or companion is still a required check failure,
not a skipped or passing native scenario.

The shipped private rehearsal guide is a pinned document. Maintain the
new authenticated-arrival pilot notes in
[the separate pilot guide](../PRIVATE_ARRIVAL_PILOT.md), not the historical
protocol delivered inside the original archive.
