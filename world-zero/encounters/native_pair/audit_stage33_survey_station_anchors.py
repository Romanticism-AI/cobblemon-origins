"""Separate exact Stage33 raw geometry for the 36 ordered survey controls.
This does not certify the legacy 33-pack controller or mount the candidate
43-pack puzzle overlay. A future authenticated native observer must pin
the independent corrected composition and original party sessions.
"""
from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'encounters/starter'))
from build_starter import load_manifest,SITES,STAGES,STATION_RADIUS
from check_stage33_guardian_witnesses import STAGE,GEOMETRY,PACKSET,records,payload,chunk_key,decode,AIR,sha,need
from build_stage33_nine_puzzle_overlay import MANIFEST,CURRENT_ROOM,OVERLAY_ONLY_SHA,GATES
from audit_stage33_nine_puzzles import PUZZLE_GEOMETRY,COMPARISON
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()+b'\n'
# Each exact gate is the post-proof native scoreboard publication; these are
# not client triggers, not substitute evidence, not a live authorization.
PROOFS={
 'moraine':('omc_done','omc_stamp','omc_leave'),
 'reedglass':('orl_done','orl_stamp','orl_leave'),
 'cinderline':('otr_done','otr_stamp','otr_leave'),
 'iceglass':('oir_done',None,None),
 'fulgar':('ofl_done','ofl_stamp','ofl_leave'),
 'blackglass':('obhb_done','obhb_seen','obhb_left'),
 'whiteout':('owq_done','owq_stamp','owq_leave'),
 'thunderhead':('ots_done','ots_stamp','ots_leave'),
 'ashencrown':('oav_done','oav_stamp','oav_leave')}
def verify(geometry,manifest):
    need(sha(geometry.read_bytes())==GEOMETRY and sha(manifest.read_bytes())==MANIFEST,'wrong exact raw native geometry and source placement')
    rooms=load_manifest(manifest);need(set(rooms)==set(SITES),'missing canonical source')
    comparison_raw=Path(__file__).with_name('stage33-guardian-witness-comparison.json').read_bytes()
    need(sha(comparison_raw)==COMPARISON,'changed exact Stage33 source-region comparison')
    comparison=json.loads(comparison_raw)
    rows=[];seen=set()
    with ZipFile(geometry) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate archive members')
        @lru_cache(None)
        def region(n):
            raw=z.read(n);pin=sha(raw)
            need(pin==comparison['stageRegions'][n],'changed exact current raw region')
            return records(raw),pin
        @lru_cache(None)
        def chunk(n,x,z):
            raw=region(n)[0].get(chunk_key(x,z));need(raw is not None,'missing native chunk')
            return decode(payload(raw),x,z)
        for site,(code,realm,level) in SITES.items():
            room=rooms[site];stations=[]
            for i,stage in enumerate(STAGES):
                x,y,q=room['anchors'][stage];n=f'region/r.{x//512}.{q//512}.mca';support=room['supports'][stage]
                encoded=lambda yy:chunk(n,x//16,q//16).get((x%16,yy,q%16),AIR)
                support=support if ':' in support else 'minecraft:'+support
                need((x,y,q) not in seen and (encoded(y-1),encoded(y),encoded(y+1))==(support,'minecraft:air','minecraft:air'),'changed raw survey anchor '+site+'/'+stage)
                seen.add((x,y,q));role=2 if i==2 else 1
                stations.append(dict(phase=stage,nativeStageBefore=i,nativeStageAfter=i+1,activeRoleInDuo=role,
                        exactAnchor=[x,y,q],support=support,region=n,regionSha256=region(n)[1]))
            phase,flag=GATES[site];done,stamp,leave=PROOFS[site]
            rows.append(dict(site=site,siteCode=code,realmCode=realm,minimumLevel=level,capstoneRequiresDuo=level==10,stations=stations,
                puzzle=dict(phase=phase,armedFlags=[flag]+(['owrg_ctl'] if site=='reedglass' else []),doneObjective=done,
                            repeatStamp=stamp,leaveStamp=leave,requiresOriginalBothSeats=True)))
    need(len(seen)==36,'incomplete station witness inventory')
    return dict(schema='origins/stage33-survey-anchor-review/1',mapGeometrySha256=GEOMETRY,baseStageSha256=STAGE,basePacksetSha256=PACKSET,
        sourcePlacementManifestSha256=MANIFEST,puzzleGeometryProofSha256=PUZZLE_GEOMETRY,correctedControllerSha256=CURRENT_ROOM,
        correctedOverlaySha256=OVERLAY_ONLY_SHA,fullCorrectedInstallationRequired=True,baseCanQualify=False,
        exactSurveyAnchors=36,exactRawCells=108,stationRadius=STATION_RADIUS,rows=rows,nativeMounted=False,approval=False,activation=False)
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--geometry',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();raw=canonical(verify(a.geometry,a.manifest));a.out.open('xb').write(raw);print(sha(raw))
