# Headless visual regression · Minecraft Java 1.21.1

**Design verified against upstream interfaces, but not executed yet.** The
existing Mineflayer proof checks actual walking and server replies but does not
draw a framebuffer. Neither that proof, a geometry preview, nor an HTML render
is a screenshot.

## First test: two real frames from one approved map

1. Start with the official creative inspection ZIP from the same commit, not a
   new seed. Record its hash, unpack into a fresh client `run/saves`, and never
   load the player's save. Name the staged save `ORIGINS-Visual-QA`. Smoke-test
   the start screen first, then load it in singleplayer (never Open to LAN).
   Yarn 1.21.1 has [Quick Play singleplayer support](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.3/net/minecraft/client/RunArgs.QuickPlay.html);
   validate the folder-based CLI before depending on it. Supported local world
   menu selection is a fallback, not Microsoft sign-in automation.
2. Use Java 21, Fabric Loom's pinned `1.10.5`
   [release](https://maven.fabricmc.net/net/fabricmc/fabric-loom/1.10.5/),
   [Gradle 8.12](https://raw.githubusercontent.com/FabricMC/fabric-loom/dev/1.10/gradle/wrapper/gradle-wrapper.properties),
   Yarn `1.21.1+build.3`, and approved Fabric Loader/API
   (current ORIGINS API `0.116.19+1.21.1`). Start with the
   [versioned Fabric development `runClient`](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/getting-started/launching-the-game.md).
   Run under `LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe xvfb-run -a -s '-screen 0 1280x720x24' ./gradlew --no-daemon runClient`.
   Install distro `xvfb`, `xauth`, `mesa-utils` and Mesa software
   DRI packages via a restricted visual QA job. Record `glxinfo -B` from that
   X display. [LLVMpipe](https://docs.mesa3d.org/drivers/llvmpipe.html)
   is the Mesa CPU rasterizer. Xvfb by itself isn't a renderer.
   Alternative after the dev smoke passes: exact Loom
   [ClientProductionRunTask](https://raw.githubusercontent.com/FabricMC/fabric-loom/dev/1.10/src/main/java/net/fabricmc/loom/task/prod/ClientProductionRunTask.java)
   uses the downloaded client, Loader, assets and Xvfb. Pin distribution/guard
   checks before enabling it; avoid double-wrapping Xvfb.
3. Use a test-only client entrypoint, enabled only by an explicit JVM
   property and an isolated world copy, with no listener/REST/API exposed.
   The pinned Fabric API distribution does **not** bundle
   `fabric-client-gametest-api-v1`. Don't copy newer ClientGameTest recipes.
   The [1.21.1 lifecycle and render hooks](https://maven.fabricmc.net/docs/fabric-api-0.116.7%2B1.21.1/index-all.html)
   give a smaller implementation: on an end-of-client-tick event, wait for a
   real local world, then place the local QA camera at the scene using a
   one-shot integrated-server task (client and integrated server threads
   separate). Never mutate the source ZIP or use production OP. Track and
   confirm the resulting pose from the client; this placement is a framing
   step, not evidence of traversing to the shot.
4. Take a Cinder Survey Gantry shot from `(-987.5,95,625.5)`, yaw `-90`,
   pitch `9`, and a reverse shot looking back at yaw `90`. For each pose
   pin first-person view, FOV 70, GUI hidden, window/backbuffer size
   1280×720, render distance 6, fixed clear noon, clouds/particles off and
   no shaders. Choose a consistent low/quiet vanilla graphics preset.
   Wait for exact floor/headroom witnesses and
   [`WorldRenderer.isRenderingReady(BlockPos)` and `isTerrainRenderComplete()`](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.3/net/minecraft/client/render/WorldRenderer.html),
   then for several completed frames at the intended pose. Fail with logs
   on timeout; a menu/blank/sky-only image isn't a successful view.
5. Capture Minecraft's real framebuffer on the render thread. 1.21.1
   [`ScreenshotRecorder.takeScreenshot(Framebuffer)`](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.3/net/minecraft/client/util/ScreenshotRecorder.html)
   yields a closable image; the game's own `saveScreenshot` is an
   alternative, but wait until the PNG is written before reporting success.
   Exit the client normally after every expected non-empty PNG and JSON
   record exists. Upload screenshots and diagnostic logs, never the game
   binary, asset cache, authentication data or home directory. Each frame
   record should include commit, input SHA, explicit camera coordinates and
   direction, graphics settings/version, observed floor/headroom, dimensions,
   and PNG SHA. Compare a small region of interest with a tolerance under
   the same pinned renderer after reviewing the first real golden. Don't
   gate on cross-driver pixel-exact equality. Start with a manual or
   path-filtered job; a one-scene 12-minute job cap is an engineering budget,
   not a measured build time. Budget 2–3 GiB Java heap and a serial launch on
   standard `ubuntu-24.04` rather than running multiple software-rendered
   clients concurrently. Track first cold/cache-hit times separately.

## Accounts, isolation, and scope

Use the supported local developer run with an entitled Java Edition
installation; do not embed, collect, or route the owner's Microsoft
session/credentials and do not change production authentication. Licensing
and the technical need for an account token are different: a supported
client development launch against its own disposable integrated world can
be attempted without the owner's account in CI, but it still needs a valid
licensed setup. If the default supported 1.21.1 launch cannot start the
local world on the runner, stop and use an authorized licensed development
machine or wait for an authorized visual review. No fake tokens, hacked
launchers, sign-in bypass, external destinations, or modifying live saves.
Use official Mojang/Fabric downloads and store only first-party test
source and appropriately permitted result artifacts. See the
[Minecraft EULA and usage guidelines pointer](https://www.minecraft.net/en-us/eula).

Start with a client without Cobblemon joining a local creative **visual**
fixture. It does not attest actual gameplay, authenticated players,
modded HUDs, or Cobblemon entities. A later separate licensed Fabric
visual job can add the already reviewed exact mod only after the simple
vanilla-content shot passes. Existing gameplay and native structure checks
stay separate and continue to run even when graphics prerequisites are missing.

## Capture receipt validation

Once a real client produces `capture.json` and the two PNGs in the same
directory, run:

```sh
python3 world-zero/qa/visual/check_capture.py PATH --revision COMMIT --terrain-sha256 SHA256
```

The checker rejects blank/duplicate frames, wrong poses, mismatched hashes,
and unverified readiness. The two files are `gantry-east.png` and
`gantry-west.png`; see the checker for the explicit metadata fields.
CI currently exercises the checker with labeled synthetic test images only.
A passing checker does not authenticate the origin of an untrusted PNG,
approve its aesthetic quality, or replace a real capture.

## Reproducible scaffold and remaining proof

`stage_visual_save.py` copies only the hash-checked native creative
`level.dat` and region files into a **new** `client/run/` directory. It
rejects private rehearsal packs, player data, arbitrary ZIP entries, and
existing saves. Obtain the completed terrain-review artifact and its agreed
digest for the exact source commit. Do not hash an arbitrary map and present
it as an independently known source.

```sh
python world-zero/qa/visual/stage_visual_save.py \
  --creative-archive /owned/source/ORIGINS-Terrain-Review-Java-1.21.1.zip \
  --run-dir world-zero/qa/visual/client/run \
  --revision "$TRUSTED_REVISION" --terrain-sha256 "$TRUSTED_ARCHIVE_SHA"
# Run only on an authorized licensed dev setup with Java 21, Gradle 8.12 and Xvfb:
LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe   xvfb-run -a -s '-screen 0 1280x720x24'   gradle -p world-zero/qa/visual/client --no-daemon -PoriginsVisual=true runClient
python world-zero/qa/visual/check_capture.py world-zero/qa/visual/client/run/capture-results \
  --revision "$TRUSTED_REVISION" --terrain-sha256 "$TRUSTED_ARCHIVE_SHA"
```

The optional client entry point uses Fabric's end-of-world-render event rather
than a server/bot screenshot. It accepts only the staged local integrated
world (not Open to LAN), schedules pose placement on its integrated server,
checks the exact six calcite floors and twelve free cells on the client, and
reads the native framebuffer only after ten ready frames at each pose.
Particles are at the minimum vanilla preset, not a custom particle-removal
mod. No API/session/token override is supplied. A launch that exits without
the two verified PNGs and receipt is a failure even if its process exits 0.

The path-scoped `ORIGINS Fabric visual preflight (no game launch)` workflow probes
Xvfb + Mesa llvmpipe on a hosted runner and compiles the client project; it
does **not** launch Minecraft. Local verification passed the six Python
staging/capture-checker tests and staged a genuine creative archive. The
isolated cloud executor lacks Xvfb/GLX tools and refused Java's AF_UNIX socket
operation in Fabric Loom initialization even after normal HTTPS proxy
configuration. Full Java compile, GLX on hosted GitHub, the supported
Quick Play launch and both real frames remain unobserved here.

## Bounded single-run executor

The hosted visual preflight (job 50055345861) confirmed Java source compilation
and Xvfb/LLVMpipe setup. It did not open Minecraft. Inspect this runner's
non-executing plan at any time:

```sh
python world-zero/qa/visual/run_native_capture.py --plan
```

On a Linux host whose operator has confirmed this specific local developer
setup is authorized and licensed, run the single bounded command:

```sh
python world-zero/qa/visual/run_native_capture.py \
  --creative-archive /owned/source/ORIGINS-Terrain-Review-Java-1.21.1.zip \
  --out /owned/qa/new-gantry-capture \
  --revision "$TRUSTED_REVISION" --terrain-sha256 "$TRUSTED_ARCHIVE_SHA" \
  --gradle /owned/tools/gradle-8.12/bin/gradle --timeout-seconds 900 \
  --confirm-environment owned-licensed-dev-client
```

This stages into a fresh directory and runs native Fabric on a single
1280×720 Xvfb display; `glxinfo` verifies the same display before starting
the actual client. The wrapper stops the entire native process group on
timeout. A successful process exit is not enough: it calls the real PNG and
receipt checker before writing an audit. Console and GLX files are private
diagnostics inside the disposable workspace, not result assets to publish.
Keep only the two owned screenshots and capture/audit receipts as intended
deliverables. The checker still does not approve their aesthetic quality.

[Fabric's versioned documentation](https://docs.fabricmc.net/1.21.1/develop/getting-started/launching-the-game)
describes `runClient` as a technical developer invocation. It is not a
license, account login, or proof of entitlement. The
[Minecraft EULA](https://www.minecraft.net/en-us/eula) separately explains
the right to download, install, and play on purchase. The confirmation
argument is an explicit operator checkpoint, not an entitlement detector.
No credentials or launcher session are accepted or read; the launch uses
a fresh local profile/cache, rather than the operator's home. If the
supported developer invocation needs additional access on that host,
stop. This is not an authenticated multiplayer or Cobblemon session.

Verified locally: the non-executing plan, nine Python tests, and a
real process timeout/cleanup probe using only `sleep`. The orchestration
mock creates no capture receipt and is rejected even after simulating a
client exit code of zero. No native client was launched in this test.

### Why this branch does not use Fabric Client GameTest for screenshots

Fabric's [1.21.5 release notes](https://fabricmc.net/2025/03/24/1215.html#client-gametest)
introduce the public Client GameTest API, including screenshot comparison and
simulated input. That does not mean it is part of the approved 1.21.1/0.116.19
platform. `check_client_gametest_capability.py` verifies the SHA-256 from
the platform lock and checks the declared and embedded modules in that exact
Fabric API JAR. No client GameTest module is present in the approved file.
Do not upgrade the live dependency, use an unofficial backport, or change
authentication merely to get screenshots. The existing separate authorized
1.21.1 `runClient` visual runner remains appropriate; the registered
Vanilla protocol-bot checks are not screenshots. Blockbench/Blender previews
are offline source-model review only, not inspection of the running pack.

## Optional item-art review: three separate sprites and models

Create just the opt-in resource ZIP (Python + Pillow):

```sh
python world-zero/qa/visual/item_art_pack.py --out /new/ORIGINS-Local-Item-Art-QA-1.21.1.zip
```

Or stage it in a **fresh** disposable visual workspace with the same
independently pinned creative terrain archive as above:

```sh
python world-zero/qa/visual/item_art_pack.py --stage-review /owned/qa/new-item-review \
  --creative-archive /owned/source/ORIGINS-Terrain-Review-Java-1.21.1.zip \
  --revision "$TRUSTED_REVISION" --terrain-sha256 "$TRUSTED_ARCHIVE_SHA"
```

Neither command launches a game, enables the pack, touches an existing run,
adds a datapack, or uses the release resource pack. The automated Gantry
capture still never loads this pack. Only on the separately authorized
licensed Java 1.21.1 developer setup, open the disposable project in manual
`gradle -p /owned/qa/new-item-review/project --no-daemon runClient`
mode (omit `-PoriginsVisual=true`, which would run the automated terrain-only
capture and close). Use the native Resource Packs screen to enable this pack
alone; do not stack it with another paper model replacement. For item setup
use commands only inside the disposable local Creative world. If it does
not allow commands, use a newly created local Creative sandbox with commands
allowed; do not open the visual save to LAN or put it on a server.

| Visual check | Disposable command |
|---|---|
| Boulder Mace 3D | `/give @s minecraft:paper[minecraft:custom_model_data=12012001]` |
| Boulder Mace original sprite | `/give @s minecraft:paper[minecraft:custom_model_data=12012003]` |
| Nightglass Visor 3D | `/give @s minecraft:paper[minecraft:custom_model_data=12012005]` |
| Nightglass Visor original sprite | `/give @s minecraft:paper[minecraft:custom_model_data=12012007]` |
| Wraithsilk Mantle 3D | `/give @s minecraft:paper[minecraft:custom_model_data=12012009]` |
| Wraithsilk Mantle original sprite | `/give @s minecraft:paper[minecraft:custom_model_data=12012011]` |
| Ordinary paper / adjacent-ID controls | `/give @s minecraft:paper`; `/give @s minecraft:paper[minecraft:custom_model_data=12012008]` |

Compare inventory tiles under the same scale, light direction and background.
For model checks, drop the QA item on a neutral surface for the ground pose
and use a local item display in the `fixed` transform, e.g.
`/summon minecraft:item_display ~ ~1 ~ {item:{id:"minecraft:paper",count:1,components:{"minecraft:custom_model_data":12012005}},item_display:"fixed"}`.
The Mace's existing hand transforms may be inspected as geometry only.
The Visor and Mantle deliberately have no head or body pose, equippable
override, or fitting claim. The carrier is plain paper, never a functioning weapon, headpiece,
night-vision effect, attribute modifier, or live signature item.

This pack is for Java 1.21.1 only. Mojang's exact public client JAR and
mappings statically verify resource-pack format 34, unchanged stock paper,
the legacy integer-to-float property, and reverse-ordered minimum
predicates. The following integer after each QA value restores the exact
plain-paper model; a bare minimum predicate would incorrectly capture
every higher item value. The new
[Java 1.21.4 model dispatch](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4)
does not consume these overrides. Run `audit_legacy_item_art.py --help` to
repeat the read-only original-JAR inspection (no JVM game launch).
A staged pack and passing tests are not screenshots or production approval.


### Head-scale review plan (not staged by this pack)

The vanilla `minecraft:mannequin` entity is not available in the pinned version:
[Mojang introduced it in Java 1.21.9](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-9).
The exact 1.21.1 JAR does expose the `armor_stand` renderer's head-item layer
and a separate `item_display` entity with a `head` item transform. A future
licensed run can use a **static armor stand as a scale reference** and a
separate fixed-mode item display, visually aligned at head height without
equipping anything. Record the stand's pose, the display transform and
front/profile/rear viewpoints. The head transform alone does not attach a
display to the stand; and forced HEAD equipment would apply the native head
layer's own offset/scale without a calibrated `display.head` on the model.
Neither path establishes wearable armor, an authored fitted head pose,
rendered compatibility with player skins, or any gameplay.

### Local runtime availability recheck

The isolated development runner has working Mesa 25.0.7 software OpenGL
4.5 via the supported **surfaceless EGL** platform (LLVMpipe, LLVM 19.1.7).
Debian Trixie's official Xvfb and diagnostic packages were verified from the
signed release with the installed archive keyring and extracted locally,
without installing system packages. Xvfb could not open its local Unix
listeners with TCP disabled, so an X11 display could not be used in this
environment. Surfaceless EGL measures the graphics stack, not Minecraft's
native 1.21.1 window or framebuffer. No Minecraft client or licensed session
was started here. Use the already separate Xvfb-and-Loom path on an entitled
host that permits local X11 sockets; do not substitute a geometry render as
a game screenshot or open a networked X server to work around the limitation.
