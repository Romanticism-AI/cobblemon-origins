# V3 regional staged world layout — all 29 ORIGINS packs disabled

`build_staged_v3_regional_world.py` requires exact compact review
`f9dcd73f…`, original expanded V3 `0e86d5d8…`, current canonical source
`d1be49b9…`, and pinned Mojang Java 1.21.1 bundle `e3bc5569…`. It assembles a
new independent world-layout archive, `fccea2643b53c4c2be0152dec519600763b4737713800992bf18af681073b67c`,
with all 55 physical V3 + Cinder Nook region payloads (`9156a68b…`) and all
29 actual reviewed provider ZIPs (`911ec3a8…`) inside one staged world
folder. It is a **staged review artifact, not an installer or playable
release**; no existing save or runtime changed. No server launch, EULA,
server configuration, player, session lock, scoreboard or load execution.

The new fresh `level.dat` (`ab561d780e94…`) starts in Adventure metadata at
Archive (-90,76,-101), preserves all source metadata raw NBT bytes except
exact `LevelName` and `DataPacks` fields, and changes only those two values.
Enabled list is **vanilla only**; Disabled is the explicit ordered list of
all 29 `file/<name>.zip` entries. Thus none of the ORIGINS providers is
selected or loaded. Original 18-pack source witness remains byte-exact and
separate; historical `make_level` ordered policy is unchanged and still
rejects a 29-pack input. All current actual 29 pack bytes are available but
must not be enabled or installed absent subsequent validated authority.

The new independent `VanillaStagedCookMetadataAudit.java` uses pinned
Mojang NBT, `WorldGenSettings` and native `DataPackConfig` codecs. Its
native decoded and reencoded pack list exactly matches one enabled vanilla
and 29 disabled names. A wrong metadata test enabling one optional pack
exits 1 with the exact native list refusal. Standalone static pack audit
on the **actual** 29 stage providers reports 1,389 functions, 3 tags and
2,201 function references, zero unresolved. The Field Signs parser syntax
adapter is not present (its earlier parser-only standalone reference
count was 2,199). The actual transitive default load closure has 28
entrypoints, 45 functions and 34 `#armed` writes, all zero; no functions
are actually executed and no scoreboard is present. Four tests pass:
byte-identical stage rebuild, only two NBT raw fields changed with historical
policy still closed, native wrong enabled-list refusal, nonzero default-arm
and altered source refusal.

The exact compact source retains all 42 signed dry distances, 14 intended
resource cells, explicit 29 parser proof and V3 visual HOLD. The new staged
world does not imply native Cobblemon authentication, gameplay, economic
transaction, visual approval, production authority or activation. Do not
extract into any running server or start this staged save.
