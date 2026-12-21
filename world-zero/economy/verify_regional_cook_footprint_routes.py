"""Officially decoded candidate; exact pooled dry route graph with mushroom flora opt-in."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json,sys
from author_regional_cook_footprints import decode,need,expansion,SITES
WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD/'qa'))
from pooled_native_route_graph import PooledNativeRouteGraph
from compact_realm_access_routes import REGION,OFF,PASSABLE
from compare_landscape_routes import CENTRAL
from galespine_lee_spall import records,payload

CANDIDATE='0d98a590eec578920664beffaa300d1d235543798d0e03049906bd5aac58d3ea' # rejected full seven-site diagnostic
SAFE='3d61e2778228e37bfd2e14a4e039383a4159c890277bbf55037029d1035ce0e6'
NOOK='da082914d2df388e4997d63293037c849df42f477a9ed57218cf052b1850acc7'
V3_NOOK='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
LEEGRASS_V3_NOOK='a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301'
STARTERS_V3_NOOK='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
LEEGRASS_DETAIL='b6cf3a43cfde35c5cdc5aa5519b376979ecd1a847ee4c3f74fba346649b3c8c2'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'

class CookRouteGraph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(expansion.h(archive.read_bytes())in (CANDIDATE,SAFE,NOOK,V3_NOOK,LEEGRASS_V3_NOOK,STARTERS_V3_NOOK,LEEGRASS_DETAIL),'only exact Cook candidate geometry')
        self.masks=[0];self.feet=[0];self.chunks={};unique={0:0}
        # Same established graph semantics, with explicit non-solid brown
        # mushroom. The new podzol support remains a solid collision block.
        flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                match=REGION.fullmatch(name)
                if not match:continue
                rx,rz=map(int,match.groups())
                for i,packet in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32;vox=decode(payload(packet),cx,cz,cooked=True);masks=[0]*256
                    for (x,y,t),m in vox.items():
                        if m not in flora:masks[x+16*t]|=1<<(y+OFF)
                    ids=array('I')
                    for m in masks:
                        v=unique.get(m)
                        if v is None:
                            v=len(self.masks);unique[m]=v;self.masks.append(m);self.feet.append((m<<1)&~m&~(m>>1))
                        ids.append(v)
                    self.chunks[cx,cz]=ids

def audit(candidate,signed):
    raw=signed.read_bytes();need(expansion.h(raw)==SIGNED,'exact signed all-realm route source required');rows=json.loads(raw)['candidateWaypoints'];need(len(rows)==len({tuple(w['feet']) for w in rows})==21,'wrong signed roster')
    graph=CookRouteGraph(candidate);targets={tuple(w['feet']) for w in rows};central=graph.distances(CENTRAL,targets);out=[];differences=[]
    for realm in ('articuno','zapdos','moltres'):
        rr=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in rr if w['category']=='sanctuary');distance=graph.distances(home,{tuple(w['feet']) for w in rr})
        for w in rr:
            p=tuple(w['feet']);actual=(central[p],distance[p]);expected=(w['steps_from_archive'],w['steps_from_sanctuary']);
            if actual!=expected:differences.append({'name':w['name'],'expected':expected,'actual':actual})
            out.append({'name':w['name'],'realm':realm,'feet':p,'fromArchive':actual[0],'fromSanctuary':actual[1]})
    return {'schema':'origins/regional-cook-footprints-global-routes/1','geometry':expansion.h(candidate.read_bytes()),'signedSource':SIGNED,'signedDestinations':len(out),'preservedSignedDistances':2*len(out)-sum(sum(x!=y for x,y in zip(d['expected'],d['actual'])) for d in differences),'differences':differences,'allSignedDistancesPreserved':not differences,'nativeChunks':len(graph.chunks),'uniqueColumnMasks':len(graph.masks),'brownMushroomPassable':True,'podzolSolid':True,'nativePlayed':False,'runtimeActivated':False,'destinations':out}

def isolate_cinder_route(candidate):
    """Read exact rejected candidate; undo only its seven added solid bits in memory."""
    need(expansion.h(candidate.read_bytes())==CANDIDATE,'isolation requires rejected seven-site bytes')
    g=CookRouteGraph(candidate);present={s.key:g.chunks[s.host[0]//16,s.host[2]//16][s.host[0]%16+16*(s.host[2]%16)] for s in SITES};absent={}
    for s in SITES:
        x,y,z=s.host;bit=1<<(y-1+OFF);m=g.masks[present[s.key]];need(m&bit,'missing added support')
        m&=~bit;i=len(g.masks);g.masks.append(m);g.feet.append((m<<1)&~m&~(m>>1));absent[s.key]=i
    allkeys=set(present);mol={s.key for s in SITES if s.realm==3};zap=allkeys-mol;rows={};start=(-1009,87,614);home=(-896,104,673)
    def run(label,keys):
        for s in SITES:
            x,y,z=s.host;g.chunks[x//16,z//16][x%16+16*(z%16)]=present[s.key] if s.key in keys else absent[s.key]
        d=g.distances(start,{home,CENTRAL});rows[label]={'fromSanctuary':d[home],'fromArchive':d[CENTRAL]}
    run('all',allkeys);run('zap_only',zap)
    for k in sorted(mol):run('without_'+k,allkeys-{k})
    need(rows['all']=={'fromSanctuary':226,'fromArchive':1666} and rows['without_cinder_road']==rows['zap_only']=={'fromSanctuary':224,'fromArchive':1664} and all(rows['without_'+k]==rows['all'] for k in mol-{'cinder_road'}),'culprit isolation differs')
    return {'schema':'origins/regional-cook-cinder-road-isolation/1','source':CANDIDATE,'modeledNativeColumnMaskOnly':True,'notTerrainWrite':True,'isolatedSite':'cinder_road','distances':rows,'nativePlayed':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('candidate',type=Path);p.add_argument('signed',type=Path);p.add_argument('out',type=Path);p.add_argument('--isolate',action='store_true');a=p.parse_args();proof=isolate_cinder_route(a.candidate) if a.isolate else audit(a.candidate,a.signed)
    with a.out.open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k!='destinations'},sort_keys=True));need(a.isolate or proof['allSignedDistancesPreserved'],'changed signed route distances; candidate stays OFF')
