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
