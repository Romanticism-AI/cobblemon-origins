"""Actual native surface scan and continent-scale organic expansion footprint.
All additions confined to explicit signed reserves; no square blanket fill.
This plan is geometry authority only; all terrain still needs native encoding/proof.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
import numpy as np
from scipy.ndimage import distance_transform_edt,uniform_filter,label
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from sparse_world import parse_masks
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from verify_early_nursery_world_combined import nursery_opts
from compact_realm_access_routes import REGION
from mid_corridor_landform_infill import h,need,MASK
BASE='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
NAMES=('articuno','zapdos','moltres');X0=-2688;Z0=-2912;SZ=5600;EMPTY=-999
# Authored inland watershed lobes widen the interior of each realm,
# rather than merely drawing equal-radius circular road buffers.
POLYGONS={'articuno':((-1620,-1810),(-1360,-2060),(-1020,-1990),(-750,-1720),(-650,-1390),(-780,-1110),(-620,-850),(-880,-690),(-1210,-720),(-1560,-940),(-1720,-1250),(-1770,-1500)),
'zapdos':((915,-685),(1040,-980),(1330,-1050),(1630,-950),(1810,-770),(1900,-470),(1740,-270),(1790,80),(1580,350),(1280,430),(1060,260),(935,20),(815,-300)),
'moltres':((-1630,800),(-1350,600),(-1000,690),(-690,890),(-540,1150),(-620,1440),(-450,1740),(-780,1920),(-1160,1860),(-1490,1650),(-1770,1330),(-1800,1040))}
def scan(base,mask):
    owner=np.zeros((SZ,SZ),np.uint8);top=np.full((SZ,SZ),EMPTY,np.int16);masks=parse_masks(json.loads(decompress(mask.read_bytes())))
    shifts=np.arange(16,dtype=np.uint16)
    for k,r in enumerate(NAMES,1):
        for (cx,cz),rows in masks[r].items():
            X,Z=cx*16-X0,cz*16-Z0
            for i,b in enumerate(rows):
                if b:
                    bits=((np.uint16(b)>>shifts)&1)!=0;need(not np.any(owner[Z+i,X:X+16][bits]),'signed realm masks overlap');owner[Z+i,X:X+16][bits]=k
    with ZipFile(base) as arc:
        for n in arc.namelist():
            m=REGION.fullmatch(n)
            if not m:continue
            rx,rz=map(int,m.groups())
            for i,p in records(arc.read(n)).items():
                cx,cz=rx*32+i%32,rz*32+i//32;X,Z=cx*16-X0,cz*16-Z0
                if X<0 or X+16>SZ or Z<0 or Z+16>SZ:continue
                v=np.full(256,EMPTY,np.int16)
                for (x,y,z),mat in parse_chunk(payload(p),cx,cz,**nursery_opts(cx,cz)).items():
                    if mat not in {'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}:
                        q=x+16*z
                        if y>v[q]:v[q]=y
                top[Z:Z+16,X:X+16]=v.reshape(16,16)
    need(int((top!=EMPTY).sum())==4216038,'macro prior actual top occupancy census differs')
    return owner,top

def bounds(owner,k):
    y,x=np.where(owner==k);return max(0,int(y.min())-8),min(owner.shape[0],int(y.max())+9),max(0,int(x.min())-8),min(owner.shape[1],int(x.max())+9)
def footprint(owner,top,excluded):
    old=top!=EMPTY;foot=np.zeros_like(owner);report={}
    blocked=np.zeros_like(owner,dtype=bool)
    for X,Z in excluded:
        if X0<=X<X0+SZ and Z0<=Z<Z0+SZ:blocked[Z-Z0,X-X0]=True
    for k,r in enumerate(NAMES,1):
        z0,z1,x0,x1=bounds(owner,k);o=old[z0:z1,x0:x1];m=owner[z0:z1,x0:x1]==k;dis=distance_transform_edt(~o);Z,X=np.ogrid[z0+Z0:z1+Z0,x0+X0:x1+X0]
        if r=='articuno':R=205+42*np.sin((X+1600)/440+Z/710)+37*np.cos(Z/390-X/850)+18*np.sin((X-Z)/170)
        elif r=='zapdos':R=186+45*np.cos(Z/440+X/680)+42*np.sin((X-1300)/470-Z/880)+18*np.cos((X+Z)/180)
        else:R=172+43*np.sin((X+1700)/480-Z/730)+40*np.cos((Z-1250)/470+X/790)+17*np.sin((X+Z)/170)
        p=np.zeros(m.shape,bool);P=POLYGONS[r]
        for (a,b),(c,d) in zip(P,P[1:]+P[:1]):
            if b!=d:p^=((b>Z)!=(d>Z))&(X<a+(c-a)*(Z-b)/(d-b))
        # Rounded inland lobe edges with coarse natural contour phase;
        # no mathematically straight polygon edge printed onto terrain.
        smooth=uniform_filter(p.astype(np.float32),size=67,mode='constant');edge=.51+.11*np.sin(X/145+Z/170)+.08*np.cos(Z/112-X/180)
        p=smooth>=edge
        f=m&~o&((dis<=R)|p)&~blocked[z0:z1,x0:x1]
        L,n=label(f);cnt=np.bincount(L.ravel());keep=cnt>=12000;keep[0]=False;filtered=keep[L]
        # Tiny enclosed holes around old structures are deliberately not
        # filled; major resulting terrain components all need actual gate.
        foot[z0:z1,x0:x1][filtered]=k;_,landComponents=label(m&(filtered|o));report[r]={'newTerrainColumns':int(filtered.sum()),'oldRealmColumns':int((o&m).sum()),'reserveColumns':int(m.sum()),'retainedNewComponents':int(keep.sum()),'excludedSmallOrProtectedColumns':int(f.sum()-filtered.sum()),'actualLandProjectionConnectedComponents':int(landComponents),'inlandLobe':P}
    need(np.all((foot==0)|(foot==owner)) and not np.any((foot>0)&old) and not np.any((foot>0)&blocked),'macro reserve/old/raw guard footprint collision')
    return foot,report

def plan(base,mask,guards,out):
    need((h(base.read_bytes()),h(mask.read_bytes()))==(BASE,MASK),'wrong exact base/mask')
    guard=json.loads(guards.read_bytes());need(guard['base']==BASE and guard['rawHabitatCells']==19141,'wrong explicit macro protected projection')
    owner,top=scan(base,mask);foot,report=footprint(owner,top,set(map(tuple,guard['columns'])))
    need(all(v['newTerrainColumns']>2000000 for v in report.values()),'macro realm expansion not continent-scale')
    np.savez_compressed(out,owner=owner,top=top,foot=foot)
    return {'schema':'origins/macro-native-surface-footprint/1','base':BASE,'signedReserveMask':MASK,'protectedColumns':h(guards.read_bytes()),'surveyData':h(out.read_bytes()),'realms':report,'priorNativeColumns':int((top!=EMPTY).sum()),'potentialNewTerrainColumns':int((foot>0).sum()),'actualNativeEncodingComplete':False,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','mask','guards','out'):p.add_argument(k,type=Path)
    print(json.dumps(plan(**vars(p.parse_args())),sort_keys=True,indent=2))
