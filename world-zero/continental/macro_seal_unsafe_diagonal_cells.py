"""Exact V1 macro geometry-plan repair: seven rejected actual D8 edges.
Only newly authored macro columns receive a small unreachable natural rock lip.
No old block, existing resource/route state or realm mask changes.
"""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform')]
from macro_native_relief_plan import NAMES,PALETTE,C
from mid_corridor_landform_infill import h,need
V1='69f2f3208196472ffe03e9d5619dff35a4be7fca053b3be742f95f242107aa16'
# realm, actual new X/Z, prior native top, repaired cap, old diagonal
# column from independent actual safety rejection. Every p was actual
# reachable and no old solid support within <=3-block fall envelope.
REPAIR={'articuno':[(-2002,-931,87,91,-2003,-932)],'zapdos':[(1221,309,70,74,1222,310),(1218,310,70,74,1219,311),(1223,309,72,77,1222,310),(1220,310,72,77,1219,311)],'moltres':[(-1924,1129,106,111,-1923,1130),(-3,2143,155,158,-2,2142)]}
def correct(prior,out):
    p=prior/'Macro-Relief-Plan.json';need(h(p.read_bytes())==V1,'wrong exact rejected V1 relief plan');r=json.loads(p.read_bytes());out.mkdir();total=0
    for realm in NAMES:
        old=prior/(realm+'.npz');rec=r['realms'][realm];need(h(old.read_bytes())==rec['nativeReliefData'],'V1 exact array differs');d=np.load(old);data={k:d[k].copy() for k in d.files};X,Z=map(int,data['offset']);cells=[];delta=0
        for x,z,a,b,ox,oz in REPAIR[realm]:
            i,j=x-X,z-Z;need(data['foot'][j,i] and data['reachable'][j,i] and data['height'][j,i]==a,'V1 exact unsafe column differs');need(b-a>=3,'rock lip would remain reachable')
            oldSeed=int(data['seed'][j,i]);data['height'][j,i]=b;data['reachable'][j,i]=False;data['seed'][j,i]=0;delta+=b-a
            # Coherent rock cap, not a tall arbitrary pillar; original
            # terrain below remains physically rooted in exact same core.
            data['cap'][j,i]=C['andesite' if realm=='articuno' else 'tuff' if realm=='zapdos' else 'basalt']
            cells.append({'newColumn':[x,z],'oldTop':a,'newTop':b,'rejectedOldDiagonal':[ox,oz],'closedGateSeed':oldSeed})
            if oldSeed:
                gate=next(g for g in rec['gates'] if g['id']==oldSeed);gate['newCells']=[v for v in gate['newCells'] if v[:2]!=[x,z]];need(len(gate['newCells'])>=10,'sealing removed actual gate frontage')
        rec['prospectiveReachableColumns']-=len(cells);rec['ridgeColumnCount']+=len(cells);rec['nativeVolumeProspective']+=delta;rec['sealedActualUnsafeDiagonalCells']=cells;total+=delta
        file=out/(realm+'.npz');np.savez_compressed(file,**data);rec['nativeReliefData']=h(file.read_bytes())
    r['rejectedV1Relief']=V1;r['sealedActualUnsafeDiagonalColumns']=7;r['nativeVolumeDeltaForSafety']=total;need(total==30,'native corrected safety volume mismatch')
    (out/'Macro-Relief-Plan.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return {'relief':h((out/'Macro-Relief-Plan.json').read_bytes()),'delta':total,'repairedColumns':7}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('prior','out'):p.add_argument(k,type=Path)
    print(json.dumps(correct(**vars(p.parse_args())),sort_keys=True,indent=2))
