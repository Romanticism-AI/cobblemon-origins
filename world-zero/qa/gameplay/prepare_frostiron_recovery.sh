#!/usr/bin/env bash
set -euo pipefail
# This script only stages. It does not accept an EULA or invoke Minecraft.
[[ $# == 6 ]] || { echo 'Usage: prepare_frostiron_recovery.sh BASE SAMPLE PICK RECOVERY OFFICIAL_JAR NEW_ROOT' >&2; exit 64; }
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
expect(){ local hash; hash="$(sha256sum -- "$2")"; [[ "${hash%% *}" == "$1" ]]; }
expect 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$1"
python3 "$s/../../continental/prepare_forge_shelf_qa.py" "$1" "$2"
expect 31b318263c0ddb1193eed41ec6e5e1d982de2ffb39cb948829e1a2a5225f9cb3 "$2"
expect ae8042b17205b95e7001b251f9e45b2bf81c9035e73d946f12ea9ca274f8c832 "$3"
expect ea7d4a59dacced590b1986d425e0877d08bfbfe56d500026d87378c6be6cbeb4 "$4"
expect e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb "$5"
[[ ! -e "$6" ]]
python3 "$s/prepare.py" "$1" "$6" --server-jar "$5"
p="$6/ORIGINS-Private-Rehearsal/datapacks"
for n in Forge-Sample Forge-Training Frostiron-Training; do [[ ! -e "$p/ORIGINS-Private-$n-OFF.zip" ]]; done
cp -- "$2" "$p/ORIGINS-Private-Forge-Sample-OFF.zip"
cp -- "$3" "$p/ORIGINS-Private-Forge-Training-OFF.zip"
cp -- "$4" "$p/ORIGINS-Private-Frostiron-Training-OFF.zip"
node --input-type=module - "$s/frostiron_recovery_trial.mjs" "$p" "$6/source.sha256" <<'JS'
import {readdirSync,readFileSync,lstatSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const [module,packs,source]=process.argv.slice(2)
const {verifyRecoveryPacks}=await import(pathToFileURL(resolve(module)).href)
verifyRecoveryPacks({source:readFileSync(source,'utf8').trim(),names:readdirSync(packs),read:n=>{
 const p=join(packs,n);if(!lstatSync(p).isFile())throw Error('not a regular pack');return readFileSync(p)
}})
JS
python3 "$s/frostiron_escrow_pocket.py" "$1" "$6/Frostiron-Escrow-Pocket-V2.json"
ORIGINS_RECOVERY_PREFLIGHT=1 node "$s/run.mjs" "$6" "$6-preflight-unused.json" --frostiron-recovery-only
[[ ! -e "$6/eula.txt" && ! -e "$6/logs" && ! -e "$6/ORIGINS-Private-Rehearsal/playerdata" ]]
echo 'Exact Frostiron recovery OFF fixture staged; no EULA file; game not started.'
