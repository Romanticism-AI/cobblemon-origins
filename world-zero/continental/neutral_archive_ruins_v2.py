"""Actual hand-authored Archive V2: fractured portico, index tablet, oak backdrop."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from neutral_archive_ruins import plan as v1,PRENEUTRAL,TOP,CENTER
from macro_woodland import tree
BASE='0a24048be52707d2acf3729dc48e8da0f09281dd3b4dcc14f5f0b52f2ab6683e'
def plan(raster,relief):
    oldCaps,oldAdded,_=v1(raster,relief);caps=dict(oldCaps);added=dict(oldAdded)
    d=np.load(raster);T=d['height'];X,Z=map(int,d['offset']);q=np.load(relief);R=q['reachable'];B=q['basin'];cx,cz=CENTER
    def top(x,z):return int(T[z-Z,x-X])
    def ok(x,z):return R[z-Z,x-X] and B[z-Z,x-X]==3
    def place(dx,y,dz,m):
        x,z=cx+dx,cz+dz;need(ok(x,z) and y>top(x,z),'Archive V2 block outside intact neutral terrain');added[x,y,z]='minecraft:'+m
    def cap(dx,dz,m):
        x,z=cx+dx,cz+dz;need(ok(x,z),'Archive V2 soil outside neutral');caps[x,top(x,z),z]='minecraft:'+m
    # Fracture the former flat beam. Two asymmetric stepped shoulders
    # survive: the left spring climbs into a tall fractured half-arch,
    # the right ends in a shorter and visibly broken masonry hook.
    for p in list(added):
        x,y,z=p
        if cx-6<=x<=cx+6 and cz+9<=z<=cz+10 and y>=88:del added[p]
    for dx,h0 in [(-7,8),(-6,8),(-5,7),(-4,8),(-3,9),(-2,9),(-1,8),(5,7),(4,8),(3,8),(2,7)]:
        for dz in (9,10):
            Y=top(cx+dx,cz+dz)
            if dx in (-7,-6,5):lo=5
            else:lo=max(5,h0-1)
            for k in range(lo,h0+1):place(dx,Y+k,dz,'stone_bricks' if k==lo else 'polished_tuff' if dx%3 else 'calcite')
    # Tapered, differentiated pillar bases/capitals; full cube support
    # only. Panel courses and missing upper blocks are intentional.
    for dx,dz,H in [(-7,9,7),(5,9,7),(-12,-1,5),(10,-1,3),(-8,-11,6),(-2,-11,4),(5,-11,5)]:
        for x in (dx,dx+1):
            for z in (dz,dz+1):
                Y=top(cx+x,cz+z)
                for k in range(1,H+1):
                    if (cx+x,Y+k,cz+z) in added:
                        m='blackstone' if k==1 else 'tuff_bricks' if k==2 else 'andesite' if k==3 else 'stone_bricks' if k<H else 'polished_tuff'
                        place(x,Y+k,z,m)
        if H>=5:
            for x,z in [(dx-1,dz),(dx-1,dz+1),(dx+2,dz),(dx+2,dz+1),(dx,dz-1),(dx+1,dz-1),(dx,dz+2),(dx+1,dz+2)]:
                Y=top(cx+x,cz+z);place(x,Y+H-1,z,'calcite' if (x+z)%4==0 else 'polished_tuff')
    # Broken Index Tablet: large unique readable silhouette, a fractured
    # upper corner and three old inlays (ice/copper/blackstone), not a
    # faction altar, item dispenser or active game mechanic.
    for dx in range(-3,4):
        for dz in (-2,-1):
            Y=top(cx+dx,cz+dz)
            for k in range(1,3):place(dx,Y+k,dz,'stone_bricks' if k==1 else 'polished_tuff')
    glyph=(
      '  ccc  ',
      ' iiccz ',
      ' i c z ',
      'iiiczzz',
      'i cct z',
      'ccctttt')
    colors={'c':'calcite','i':'packed_ice','z':'copper_block','t':'blackstone',' ':'tuff_bricks'}
    # Front is at z=-1 facing south; missing upper-right corners.
    for row,line in enumerate(glyph):
        height=8-row
        for j,token in enumerate(line):
            dx=j-3
            if row==0 and j in (0,1,5,6) or row==1 and j in (0,6):continue
            Y=top(cx+dx,cz-1)
            for dz in (-2,-1):
                m=colors[token] if dz==-1 else 'stone_bricks' if (dx+height)%3 else 'andesite'
                place(dx,Y+height,dz,m)
    # Actual field-index pavement: broken radial walkway markings distinct
    # from the tablet, all existing native cap states (no collision change).
    for dx,dz,m in [(-8,1,'packed_ice'),(-7,1,'packed_ice'),(-6,1,'calcite'),(-6,2,'calcite'),(-5,2,'packed_ice'),(4,2,'copper_block'),(5,2,'copper_block'),(5,1,'calcite'),(6,1,'copper_block'),(7,1,'copper_block'),(-1,6,'blackstone'),(0,5,'blackstone'),(1,6,'blackstone'),(0,7,'blackstone')]:cap(dx,dz,m)
    # Irregular collapsed stone piles at the east and west wing, root
    # each block physically rather than scatter floating props.
    for dx,dz,h0 in [(14,8,2),(15,8,1),(14,9,3),(15,9,2),(16,9,1),(13,10,2),(14,10,1),(-15,-11,2),(-16,-10,1),(-15,-10,3),(-14,-11,1),(-16,-9,2)]:
        Y=top(cx+dx,cz+dz)
        for k in range(1,h0+1):place(dx,Y+k,dz,'stone_bricks' if k<h0 else 'andesite' if (dx+dz)%3 else 'tuff_bricks')
    # Native broadleaf backdrop in individually positioned groups,
    # preserve courtyard axes and all old native headroom. Existing
    # native neutral terrain is the source of every root height.
    trees=[]
    for dx,dz,var in [(-23,-18,13),(-30,-10,7),(-27,0,29),(-27,12,41),(-20,19,16),(-8,-24,19),(-17,-28,22),(4,-26,30),(14,-24,9),(25,-21,35),(29,-11,18),(25,0,37),(28,10,23),(18,20,44),(10,26,26),(-3,28,12)]:
        x,z=cx+dx,cz+dz;Y=top(x,z);shape=tree('oak',x,Y,z,var)
        if not all(ok(xx,zz) and yy>top(xx,zz) and ((xx,zz)==(x,z) or yy>=top(xx,zz)+4) and p not in added for p in shape for xx,yy,zz in (p,)):continue
        added.update(shape);trees.append([x,Y,z,var])
        for a in range(-4,5):
            for b in range(-4,5):
                if a*a+b*b<=17 and math.sin(a*.8+b*.45+var)>-.45:cap(dx+a,dz+b,'moss_block')
    need(len(trees)>=12,'Archive actual backdrop lost too many trees')
    # All former native structure states absent from desired structure
    # are explicitly removed, while original soil remains and cap edits
    # cannot delete any previous native voxel.
    edits={p:None for p in oldAdded if p not in added};edits.update(caps);edits.update(added);roots={(x,z) for x,y,z in added if y==top(x,z)+1}
    return edits,caps,added,roots,trees
def build(base,old,raster,relief,out):
    need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,PRENEUTRAL,TOP),'wrong exact Archive V2 native source');edits,caps,added,roots,trees=plan(raster,relief);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
    proof={};count=Counter()
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
            for i,j in by[n].items():
                need(i in p and i not in op,'Archive V2 touches prior macro/old mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}));after=dict(before)
                for k,m in j.items():
                    if before.get(k)==m:continue
                    if m is None:need(k in before,'Archive V2 missing previous architectural block');del after[k];local['removedV1Architecture']+=1
                    elif k in before:after[k]=m;local['materialChanges']+=1
                    else:after[k]=m;local['newNativeBlocks']+=1
                pack[i]=encode(chunk_nbt(cx,cz,after,macro_woodland=True));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'Archive V2 raw changes mismatch')
            native=rebuild(orig,pack);need(records(native)==pack,'Archive V2 native packets roundtrip');rows[n]['sha256']=h(native);rows[n]['dry_blocks']+=local['newNativeBlocks']-local['removedV1Architecture'];zip_item(dst,n,native);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(native),**local};count.update(local)
        meta['dry_blocks']+=count['newNativeBlocks']-count['removedV1Architecture'];rec={'schema':'origins/neutral-archive-architecture-v2/1','base':BASE,'name':'Broken Index Court','centerXZ':CENTER,'rootColumns':sorted(roots),'nativeOakTrees':trees,'regions':proof,'changes':dict(count),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['neutralArchiveArchitectureV2']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF Broken Index Court V2 architecture and native oak backdrop; no gameplay.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
