"""Rebuild independent nine-return physical proof from exact Stage33 Anvil.
No game start; never turns a prior scope into activated Stage33.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json,sys
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'encounters'),str(ROOT/'continental'),str(ROOT/'wildlife/native/capstone_return')]
from stage33_return_routes import ROUTES,CATALOG_SHA,GEOMETRY_PROOF_SHA
from check_stage33_guardian_witnesses import STAGE,GEOMETRY,PACKSET,PREFIX
from rimecross_valley import records,payload,floors,neighbors
from offline_anvil import parse_chunk,WETLAND_PLANTS,COOK_PLANTS
from verify_capstone_return_routes import find_path,route
from verify_ashen_return_route import PROOF,JOB,pinned,verify_path
COMPARISON='4dd444a27d7f2fca1c92cfccc7abf8cb3c800fdb91a87b7ce90a9f52b5543cea'
EDGES=dict(moraine=1,reedglass=15,cinderline=1,iceglass=1,fulgar=12,blackglass=1,whiteout=172,thunderhead=70,ashencrown=146)
def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(raw):return sha256(raw).hexdigest()
def read_exact(raw,region):
    cells={}
    forbidden={'minecraft:water','minecraft:spruce_leaves'}|WETLAND_PLANTS|COOK_PLANTS
    for i,p in records(raw).items():
        cx,cz=region[0]*32+i%32,region[1]*32+i//32
        chunk=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,
                          cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=True)
        for (x,y,z),m in chunk.items():
            # Such cells are obstacles and can never be native standing
            # support. The established reciprocal graph excludes leaves
            # as support and preserves them as actual occupied headroom.
            cells[cx*16+x,y,cz*16+z]='spruce_leaves' if m in forbidden else m.removeprefix('minecraft:')
    return cells
def inspect(site,blocks,*,ashen_proof=None,ashen_job=None):
    kind,pads=ROUTES[site]
    anchors=tuple(((x,y,z),m) for x,y,z,m in pads)
    require(all(blocks.get((x,y-1,z))==m and (x,y,z) not in blocks and (x,y+1,z) not in blocks
                for (x,y,z),m in anchors),'changed exact return pad: '+site)
    if site=='ashencrown':
        require(ashen_proof is not None and ashen_job is not None,'exact original Ashen proof/job required')
        plan=json.loads(pinned(ashen_proof,PROOF));raw=json.loads(pinned(ashen_job,JOB))
        spur=plan['room_return_spurs'][2];rim=plan['return_route']
        require(spur[0]==plan['anchors']['combine'] and spur[-1]==rim[0] and
                plan['anchors']['return']==[105,165,2160] and plan['source_road_joins'][1]==[104,165,2160],'wrong authored Ashen egress')
        path=tuple(map(tuple,spur+rim[1:rim.index(plan['source_road_joins'][1])+1]))
        indices=[path.index(p) for p,_ in anchors]
        require(indices==sorted(set(indices)) and indices[0]==0 and indices[-1]==len(path)-1,'changed authored Ashen checkpoint sequence')
        source={}
        wanted={(x,y+h,z) for (x,y,z),_ in anchors[:-1] for h in (-1,0,1)}
        for c in raw['chunks']:
            for x,z,lo,hi,m in c['columns']:
                for y in range(lo,hi+1):
                    p=c['cx']*16+x,y,c['cz']*16+z
                    if p in wanted:source[p]=m
        require(all(source.get((x,y-1,z))==m and all((x,y+h,z) not in source for h in (0,1)) for (x,y,z),m in anchors[:-1]),'changed Ashen source job')
        verify_path(blocks,path);verify_path(blocks|{tuple(plan['entry']):'basalt'},path)
    elif site in ('whiteout','thunderhead'):
        path=route(site.upper(),blocks,anchors)
    else:
        path=find_path(blocks,floors(blocks),anchors[0][0],anchors[1][0])
    require(len(path)-1==EDGES[site],'unexpected reviewed reciprocal edge count: '+site)
    return path
def verify(archive,*,ashen_proof,ashen_job):
    archive=Path(archive);pin=digest(archive.read_bytes())
    require(pin in (STAGE,GEOMETRY),'exact Stage33 or underlying physical archive required')
    prefix=PREFIX if pin==STAGE else ''
    retained=Path(__file__).with_name('stage33-guardian-witness-comparison.json').read_bytes()
    require(digest(retained)==COMPARISON,'wrong separate Stage33 region inventory')
    comparison=json.loads(retained);regions=comparison['stageRegions'];rows=[]
    require(comparison['stageArchiveSha256']==STAGE and comparison['mapGeometrySha256']==GEOMETRY and comparison['stagePacksetSha256']==PACKSET,'wrong scope')
    with ZipFile(archive) as z:
        require(len(z.namelist())==len(set(z.namelist())),'duplicate archive member')
        for site,(kind,pads) in ROUTES.items():
            rs={(x//512,z//512) for x,y,z,m in pads}
            require(len(rs)==1,'return crosses an unreviewed region')
            rc=next(iter(rs));name=f'region/r.{rc[0]}.{rc[1]}.mca'
            raw=z.read(prefix+name);require(digest(raw)==regions[name],'wrong exact native region '+name)
            blocks=read_exact(raw,rc)
            path=inspect(site,blocks,ashen_proof=ashen_proof,ashen_job=ashen_job)
            # Occupying the final witnessed native block must fail before any path search.
            last=tuple(pads[-1][:3])
            try:inspect(site,blocks|{last:'basalt'},ashen_proof=ashen_proof,ashen_job=ashen_job)
            except ValueError as ex:require(str(ex).startswith('changed exact return pad'),'wrong obstruction refusal')
            else:raise ValueError('obstructed native return accepted')
            rows.append(dict(site=site,qualification=kind,region=name,regionSha256=regions[name],
                witnessedPads=[[*p] for p in pads],checkedNativeCells=3*len(pads),reciprocalDryEdges=len(path)-1,
                routeSha256=digest(json.dumps(path,separators=(',',':')).encode()),
                independentPrimaryCut=kind=='egg'))
            del blocks
    require(sum(x['checkedNativeCells'] for x in rows)==90,'incomplete native pad coverage')
    return dict(schema='origins/stage33-nine-return-geometry-review/1',stageArchiveSha256=STAGE,mapGeometrySha256=GEOMETRY,
        stagePacksetSha256=PACKSET,padCatalogSha256=CATALOG_SHA,comparisonSha256=COMPARISON,rows=rows,approval=False,activation=False,nativeInstalled=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--ashen-proof',type=Path,required=True);p.add_argument('--ashen-job',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=verify(a.archive,ashen_proof=a.ashen_proof,ashen_job=a.ashen_job)
    data=json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'
    require(digest(data)==GEOMETRY_PROOF_SHA,'exact return geometry proof changed')
    with a.out.open('xb') as f:f.write(data)
    print(digest(data),len(result['rows']),'sites, 90 native cells')
