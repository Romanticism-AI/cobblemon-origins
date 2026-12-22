"""Exact later-stage flight/hover geometry study for 13 held Woodland beds.
Every swept inflated body voxel is checked from actual Anvil. No AI activation,
spawn rate, native flight containment or replacement admission claimed."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
import json,sys,math,itertools
W=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(W/p) for p in ('qa','continental','platform','wildlife/renewable_population')]
from verify_signed_population_late_commercial_map import geom
from macro_water_species_candidates import air,dry
GEOM='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
def need(t,msg):
    if not t:raise ValueError(msg)
def h(b):return sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sweep(a,b,w,hgt):
    # Conservative continuous swept AABB. No gaps between samples.
    r=w/2+.12
    lo=(math.floor(min(a[0],b[0])-r),math.floor(min(a[1],b[1])),math.floor(min(a[2],b[2])-r))
    hi=(math.floor(max(a[0],b[0])+r),math.floor(max(a[1],b[1])+hgt+.12),math.floor(max(a[2],b[2])+r))
    return set(itertools.product(*(range(x,y+1) for x,y in zip(lo,hi))))
def verify(archive,review):
    need(h(archive.read_bytes())==GEOM and h(review.read_bytes())==POLICY,'exact corrected geometry and policy')
    source=json.loads(review.read_bytes());rs=[r for r in source['rows'] if r['disposition']=='HELD' and any('flight' in x or 'flying' in x for x in r['holds'])]
    need(len(rs)==13,'exact 13 flight holds')
    out=[]
    with ZipFile(archive) as z:
      cell,_,_=geom(z)
      for r in rs:
        x,y,z0=r['bed'];start=(x+.5,float(y),z0+.5);w=float(r['conservativeWidth']);height=float(r['conservativeHeight'])
        def check(c):
            try:return all(air(cell(p)) for p in c)
            except ValueError:return False
        witnesses=set();best=None
        for alt in (4,3,2,1):
          anchor=(start[0],start[1]+alt,start[2]);ascent=sweep(start,anchor,w,height)
          if not check(ascent):continue
          for radius in (5,4,3,2):
            ends=[]
            for dx,dz in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)]:
              p=(anchor[0]+dx*radius,anchor[1],anchor[2]+dz*radius)
              path=sweep(anchor,p,w,height)
              if check(path):ends.append((p,path))
            if len(ends)<2:continue
            pairs=[]
            for a,b in itertools.combinations(ends,2):
              delta=(a[0][0]-anchor[0],a[0][2]-anchor[2]);other=(b[0][0]-anchor[0],b[0][2]-anchor[2])
              if delta[0]*other[0]+delta[1]*other[1]>0:continue
              c=sweep(a[0],b[0],w,height)
              if check(c):pairs.append((a,b,c))
            if not pairs:continue
            score=(radius,alt,len(ends));chosen=max(pairs,key=lambda p:sum((a-b)**2 for a,b in zip(p[0][0],p[1][0])))
            if best is None or score>best[0]:best=(score,anchor,chosen,ascent,ends)
        if best:
            score,anchor,(a,b,between),ascent,ends=best
            witnesses=ascent|a[1]|b[1]|between
            for p in witnesses:need(air(cell(p)),'non-air swept proof')
            support=cell((x,y-1,z0));need(dry(support) or r['species']=='cobblemon:vanillite','unknown native landing support')
            row={'site':r['site'],'slot':r['slot'],'realm':r['realm'],'family':r['family'],'species':r['species'],'level':r['level'],'width':w,'height':height,'bed':r['bed'],'start':start,'waypoints':[anchor,a[0],b[0],anchor,start],'radius':score[0],'altitude':score[1],'clearAlternativeEndpoints':score[2],'sweptAirVoxelCount':len(witnesses),'airWitnessSha256':h(canon(sorted(witnesses))),'airWitnessCells':sorted(witnesses),'landingSupport':support,'geometryCandidate':True,'nativeContainmentApproved':False,'stillHeld':r['holds']}
        else:row={'site':r['site'],'slot':r['slot'],'realm':r['realm'],'family':r['family'],'species':r['species'],'level':r['level'],'bed':r['bed'],'geometryCandidate':False,'nativeContainmentApproved':False,'stillHeld':r['holds']+['no distinct inflated 3D circuit from original bed']}
        out.append(row)
    return {'schema':'origins/corrected-woodland-flight-corridor-study/1','geometry':GEOM,'policy':POLICY,'reviewedHeldFlightBeds':13,'candidates':sum(x['geometryCandidate'] for x in out),'nativeActive':0,'rows':out,'note':'All paths require actual admitted entity scale <= review dimensions, exact real native loaded air/collision, managed flight AI fence and independent ecology approval; no static policy change.'}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('review',type=Path);p.add_argument('output',type=Path)
 a=p.parse_args();r=verify(a.archive,a.review);a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
