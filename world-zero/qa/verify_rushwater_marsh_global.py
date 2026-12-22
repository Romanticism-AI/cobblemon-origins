"""Exact read of third independent native hydrology scope and 72 protected sites."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','platform','continental','qa','moltres','wildlife','wildlife/renewable_population','economy','zapdos','articuno')]
from rushwater_marsh_backswale import BASE,REGION,need,h,OBS,SHROOMISH,BOUNDS,read,design
from offline_anvil import parse_chunk,RIMEWOOD_POOL_SOURCES,MELTWATER_SOURCES,RUSHWATER_MARSH_SOURCES
from galespine_lee_spall import records,payload
from compare_landscape_routes import CENTRAL
from compact_realm_access_routes import REGION as REGION_NAME,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from verify_rimewood_pool_global import proof_slots
from rimewood_coldwater_pool import SHORE as RIME_SHORE,OBS as RIME_OBS
from verify_seventy_two_wet_geometry import SIGNED
from verify_rushwater_marsh_codec import FULL
class MarshGraph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes())==FULL,'wrong exact marsh candidate')
        self.masks=[0];self.feet=[0];self.chunks={};self.water=set();unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                m=REGION_NAME.fullmatch(name)
                if not m:continue
                rx,rz=map(int,m.groups())
                for i,p in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
                        commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)},stormfern_hosts=(rx,rz)==(1,1),
                        meltwater_sources=(cx,cz)==(-81,-28),rimewood_pool_sources=(cx,cz)==(-105,-96),
                        rushwater_marsh_sources=(cx,cz) in {(57,34),(57,35),(58,34),(58,35)})
                    masks=[0]*256;forbidden=[0]*256
                    for (x,y,z0),v in vox.items():
                        col=x+16*z0
                        if v not in flora:masks[col]|=1<<(y+OFF)
                        if v=='minecraft:water':forbidden[col]|=1<<(y+1+OFF);self.water.add((cx*16+x,y,cz*16+z0))
                    ids=array('I')
                    for v,f in zip(masks,forbidden,strict=True):
                        a=unique.get((v,f))
                        if a is None:a=len(self.masks);unique[v,f]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1)&~f)
                        ids.append(a)
                    self.chunks[cx,cz]=ids
        need(self.water==MELTWATER_SOURCES|RIMEWOOD_POOL_SOURCES|RUSHWATER_MARSH_SOURCES,'wrong three independent exact water scopes')
def verify(base,candidate,signed,coverage,old,old_policy,sources):
    need(h(base.read_bytes())==BASE and h(candidate.read_bytes())==FULL and h(signed.read_bytes())==SIGNED,'wrong exact map inputs')
    with ZipFile(base) as a,ZipFile(candidate) as b:
        ma,mb=(json.loads(z.read('geometry-receipt.json')) for z in (a,b))
        need(ma['regions'].keys()==mb['regions'].keys() and len(ma['regions'])==55,'map inventory differs')
        need({n for n in ma['regions'] if a.read(n)!=b.read(n)}=={REGION},'unexpected changed region')
        ap,bp=records(a.read(REGION)),records(b.read(REGION))
        need(ap.keys()==bp.keys() and {n for n in ap if ap[n]!=bp[n]}=={89,90,121,122},'unexpected changed native packet')
        before=read(a,BOUNDS);after=read(b,BOUNDS,wet=True);expected,diff,_=design(before)
        need(after==expected and len(diff)==185,'actual local marsh state/axis differ')
        need(ma['terrain_chunks']==mb['terrain_chunks']==16909 and ma['dry_blocks']-mb['dry_blocks']==96 and mb['source_water']==228,'wrong exact counts')
        composition=dict(mb['composition']);composition.pop('rushwaterMarshBackswale');need(composition==ma['composition'],'previous geometry scope changed')
    rows,prior,protected=proof_slots(candidate,coverage,old,old_policy,sources)
    print('all original 72 raw protected witnesses verified; reading native graph',file=sys.stderr,flush=True)
    g=MarshGraph(candidate);wp=json.loads(signed.read_text())['candidateWaypoints']
    center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)})
    original=[];count=0;bank={}
    for realm in ('Articuno','Zapdos','Moltres'):
        ww=[r for r in wp if r['realm']==realm.lower()];home=next(tuple(r['feet']) for r in ww if r['category']=='sanctuary')
        rr=[r for r in rows if r['realm']==realm]
        targets={tuple(r['feet']) for r in ww}|{tuple(r[k]) for r in rr for k in ('bed','observer')}
        if realm=='Articuno':targets|={RIME_SHORE,RIME_OBS}
        if realm=='Zapdos':targets|={SHROOMISH,OBS}
        d=g.distances(home,targets)
        for r in ww:
            p=tuple(r['feet']);need((center[p],d[p])==(r['steps_from_archive'],r['steps_from_sanctuary']),'signed route changed '+r['name']);count+=2
        for r in rr:
            b,o=tuple(r['bed']),tuple(r['observer']);q=prior[r['site']]
            need((d[b],d[o])==(q['homeToBed'],q['homeToObserver']),'primary home path changed '+r['site'])
            original.append({'site':r['site'],'realm':realm,'homeToBed':d[b],'homeToObserver':d[o],'exactCellWitness':r['cellWitness']})
        if realm=='Articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood bank paths changed')
        if realm=='Zapdos':bank={'shroomishDryBed':d[SHROOMISH],'marshObserver':d[OBS]}
    need(count==42 and len(original)==72,'wrong path census')
    need((center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'old fishing-bank route changed')
    for x,y,z in g.water:
        i=g.chunks[x//16,z//16][x%16+16*(z%16)];need(not(g.feet[i]&(1<<(y+1+OFF))),'water was interpreted as dry footing')
    return {'base':BASE,'archive':FULL,'nativeChunks':len(g.chunks),'preservedSignedDistances':42,
            'preservedHomeToBedAndObserverDistances':144,'physicalSlots':72,'byRealm':{'Articuno':24,'Zapdos':24,'Moltres':24},
            'rawProtectedCellsExact':protected,'waterSources':228,'waterDryFeetForbidden':228,'originalFishingBankDistances':[1673,1670],
            'rimewoodBankDistances':[3178,3183],'newBankHomeDistances':bank,'changedPackets':[89,90,121,122],
            'rows':original,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','signed','coverage','old','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
