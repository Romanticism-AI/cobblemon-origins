"""Local weathered near-entrance revision, separate from all runtime builds."""
from math import hypot,sin,cos
from pathlib import Path
import sys

W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','wildlife','continental','platform','qa')]
from ashford_channel import OUTWASH,interpolate
from ashford_lower_wash import BED,HOST,MINE,NORTH,SOUTH,STAND,SUPPORT,measure,read
from dove_gully_native_join import need,stance_graph,walk
from dove_gully_west_bank import tops
from galespine_lee_spall import first_hit

AREA=(-1561,-1537,717,763)
PATCH=(-1558,-1542,720,759)
PROTECT={p[::2] for p in (BED,HOST,MINE,SUPPORT,STAND)}
# Hand-shaped near cut ribs, deliberately broken and asymmetric. Their
# heights follow inherited surface steps rather than building arches.
CHEEKS={
 (-1549,719):1,(-1548,719):2,(-1547,719):2,(-1546,719):1,
 (-1549,720):2,(-1548,720):2,(-1547,720):3,(-1546,720):2,(-1545,720):1,
 (-1549,721):1,(-1548,721):2,(-1547,721):2,(-1546,721):1,
 (-1548,722):1,(-1547,722):2,
 (-1545,723):1,(-1544,723):1,(-1545,724):2,(-1544,724):1,
 (-1545,725):2,(-1544,725):2,(-1545,726):2,(-1544,726):1,
 (-1547,749):2,(-1546,749):2,(-1545,749):2,(-1544,749):1,
 (-1547,750):1,(-1546,750):1,(-1545,750):2,(-1544,750):1,
 (-1545,751):1,(-1544,751):1,
 (-1546,753):1,(-1545,753):1,(-1544,753):1,
 (-1546,754):2,(-1545,754):3,(-1544,754):2,
 (-1546,755):1,(-1545,755):2,(-1544,755):1,
 (-1545,756):1,(-1544,756):1,
}
D=((1,0),(-1,0),(0,1),(0,-1))


def sculpt(old):
    before=measure(old)
    road=[p for p in interpolate(OUTWASH) if 708<=p[2]<=788]
    paths=[before[k] for k in ('northRetreat','southRetreat')]
    inner=[p for route in paths for i,p in enumerate(route[2:-1],2) if 0<len(route)-i<=23]
    official={p[::2] for p in road}
    species={p[:1]+p[2:3] for p in before['pins']}
    protect=PROTECT|species|official
    preserved={(x,y-1,z) for seq in (road,*paths) for x,y,z in seq}
    surfaces=tops(old)
    old_graph=stance_graph(old)
    _,old_reach=walk(old,old_graph,NORTH)
    xmin,xmax,zmin,zmax=PATCH
    changed={};removed=set()
    for (x,z),h in surfaces.items():
        if (x,z) in protect or not (xmin<=x<=xmax and zmin<=z<=zmax):continue
        di,py,u,v=min((hypot(x-u,z-v),py,u,v) for u,py,v in inner)
        rel=h+1-py
        fold=.75*sin(x*.52+z*.23)+.37*sin(z*.63-x*.38)
        # Only the two old drainage turnouts, and only their near rocky skin.
        # Clear flank erosion, not a pole/arrow or a distant grey skyline.
        if di>4.2+fold or not -2<=rel<=6:continue
        if old[x,h,z] not in ('terracotta','tuff','andesite'):continue
        # Steep off-route shoulders give enough room for a stepped cut.
        # Preserve every signed support and leave the old dry road intact.
        cut=0
        if 1.3<di<3.8 and rel>=4 and sin(z*.59+x*.32)>.1 and (x,h,z) not in preserved:
            cut=1
            if rel>=6 and (x,h-1,z) not in preserved and fold>.38:cut=2
        # Do not create a new walkable passage or move an existing floor.
        # The cut is scenery beyond the walkable throat, not route surgery.
        if cut and ((x,h+1,z) in old_reach or any(
                (x+a,h-cut+1+j,z+b) in old_reach
                for a,b in D for j in (-1,0,1))):
            cut=0
        for y in range(h-cut+1,h+1):removed.add((x,y,z))
        y=h-cut
        # Varied rocky treads keep traces of the red clay; paler fronts are
        # localized mineral exposures rather than strips laid out as stairs.
        stripe=sin((x-.55*z+.72*y)*.61+sin(z/4))
        weather=cos((z-2*x)*.49)+.45*sin((z+x)*.84)
        if di<1.29:
            mat='tuff' if stripe>=-.25 else 'andesite'
            if stripe>.92 and weather>.60:mat='calcite'
        elif rel>2:
            mat='basalt' if weather>.54 else ('tuff' if stripe>-.38 else 'terracotta')
        else:
            mat='tuff' if stripe>.07 else ('andesite' if weather>.80 else 'terracotta')
        if (x,y,z) not in old:raise ValueError('Cut must retain solid backing')
        if old[x,y,z]!=mat:changed[x,y,z]=mat
        # Lower mineral ribs appear on exposed broken edges rather than on
        # every block of the old clay apron.
        if cut and (x,y-1,z) in old and stripe>.78 and weather>.1 and (x,y-1,z) not in preserved:
            changed[x,y-1,z]='calcite'
    if len(removed)<2:
        # Maintain an existing top slab of rock while recessing a one-block
        # slice at its exposed side. No headroom, through-hole or walkable
        # new stance is created by this shallow rain notch.
        for (x,z),h in surfaces.items():
            if (x,z) in protect or not (xmin<=x<=xmax and zmin<=z<=zmax):continue
            u=(x,h-1,z)
            if u in preserved or old.get(u)!='terracotta' or (x,h-2,z) not in old:continue
            di=min(hypot(x-a,z-b) for a,_,b in inner)
            if (1.2<di<3 and sin(.37*x+.24*z)>.6 and
                    any((x+a,h-1,z+b) not in old for a,b in D)):
                removed.add(u)
    need(65<=len(changed)<=360 and 2<=len(removed)<=90,
         f'Not a bounded, shaped bank erosion: {len(changed)} colors/{len(removed)} cuts')
    need(not (removed&preserved) and not ((changed.keys()|removed)&{p for p in old if p[::2] in protect}),
         'Protected old road, bed, Copper or station voxels changed')
    extra={}
    signed={p[::2] for route in paths for p in route}
    need(not (CHEEKS.keys()&(protect|signed)),'Cut cheek obstructs original route')
    for (x,z),height in CHEEKS.items():
        bottom=surfaces[x,z]
        need((x,bottom,z) not in removed,'Added cheek lost its support')
        for dh in range(1,height+1):
            q=(x,bottom+dh,z)
            need(q not in old,'Not a new exact cheek voxel')
            color='tuff' if dh==height else 'basalt'
            mouth=min(hypot(x-p[0],z-p[2]) for p in (NORTH,SOUTH))
            if dh==2 and mouth>=5 and (x+z)%5==1:color='calcite'
            if dh==1 and (x+2*z)%5 in (0,1):color='terracotta'
            if dh==1 and (x+2*z)%5==2:color='andesite'
            extra[q]=color
    model={p:m for p,m in old.items() if p not in removed}|changed|extra
    after=measure(model)
    checks=('numelToBedDryEdges','bedToCinderlineDryEdges','unchangedDirectNumelToCinderline',
            'northRetreat','southRetreat','pins')
    need(all(before[k]==after[k] for k in checks),'Existing ecological timing or retreat changes')
    ga,gb=stance_graph(old),stance_graph(model)
    metrics={}
    for p in (road[0],NORTH,SOUTH,road[-1]):
        _,a=walk(old,ga,p);_,b=walk(model,gb,p)
        need(all(q in a and a[q]==b.get(q) for q in road),'Original road may not be shortened')
    for name,route in zip(('north','south'),paths):
        # The road eye must actually see changed blocks along the real local
        # path, not just an arbitrarily in-scope color patch.
        eyes=[route[-1],route[-2],route[-4],route[-7]]
        hit=[]
        for p in eyes:
            eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
            for x,y,z in route[-13:]:
                support=(x,y-1,z)
                if support in changed and first_hit(model,eye,(x+.5,y-.001,z+.5))==support:
                    hit.append((p,support))
        need(len(set(q for _,q in hit))>=3,'The erosion cue is not visible from original road/downhill treads')
        metrics[name]=dict(oldEyes=eyes,visibleChangedTreads=len(set(q for _,q in hit)))
    return model,dict(realm='moltres',segment='Ashford Channel lower wash',
       colorChanges=len(changed),offRouteErodedBlocks=len(removed),newRootedCheekVoxels=len(extra),occupiedSignedRoadColumnsChanged=0,
       oldRoadComparisons=4*len(road),protectedSpeciesCopperUnchanged=True,
       exactRetreatSteps=[len(r)-1 for r in paths],oldDirectNumelToCinderline=1857,cue=metrics,
       terrainInstalled=False,serverStarted=False,clientVerified=False)
