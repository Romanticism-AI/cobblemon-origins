"""Independent native geometry proof of 42 signed routes and 72 raw slot witnesses.
No stage33 scope transfer, no swimming/fishing runtime or authentication claim.
"""
from argparse import ArgumentParser
from array import array
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','continental','qa','platform','moltres','wildlife','wildlife/renewable_population','economy','articuno')]
from rimewood_coldwater_pool import BASE,REGION,PACKET,need,h,OBS,SHORE,wet_packet
from offline_anvil import parse_chunk,RIMEWOOD_POOL_SOURCES,MELTWATER_SOURCES
from galespine_lee_spall import records,payload
from compare_landscape_routes import CENTRAL
from compact_realm_access_routes import REGION as REGION_NAME,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from verify_acreage_cohort import old_sites,geom,row,tread,add_rays,sense,OLD,OLD_POLICY
from verify_mid_late_cohort import foot
from verify_seventy_two_wet_geometry import SOURCES,SIGNED
from verify_rimewood_wet_codec import FULL
COVERAGE='8e405443c1202b720da80d5fcd4f9879dbc7a0174be5db583f20dacd33c56c7a'
class RimewoodGraph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(h(archive.read_bytes())==FULL,'wrong exact reviewed native graph')
        self.masks=[0];self.feet=[0];self.chunks={};self.water=set();unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                m=REGION_NAME.fullmatch(name)
                if not m:continue
                rx,rz=map(int,m.groups())
                for i,p in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,
                        commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)},
                        stormfern_hosts=(rx,rz)==(1,1),meltwater_sources=(cx,cz)==(-81,-28),
                        rimewood_pool_sources=(cx,cz)==(-105,-96))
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
        need(self.water==MELTWATER_SOURCES|RIMEWOOD_POOL_SOURCES,'wrong exact two independent source scopes')
def proof_slots(candidate,coverage,old,old_policy,sources):
    # Independently reconstruct formerly signed solid/air witnesses from
    # every original lineage source, not from a newly written result alone.
    need(h(old.read_bytes())==OLD and h(old_policy.read_bytes())==OLD_POLICY and h(coverage.read_bytes())==COVERAGE,'wrong prior population source')
    oldproof=json.loads(coverage.read_text());previous={r['site']:r for r in oldproof['rows']};policy={r['family']:r for r in json.loads(old_policy.read_text())['slots']}
    found=[];union=set()
    def save(source,site,family,species,realm,level,bed,observer,cells,before,after):
        w=row(before,after,source,site,family,species,realm,level,bed,observer,cells);known=previous[site]
        need((family,species,realm,level,list(bed),list(observer),w['cellWitness'],w['uniqueCells'])==
            (known['family'],known['species'],known['realm'],known['level'],known['bed'],known['observer'],known['cellWitness'],known['uniqueCells']),
            'prior exact bed witness changed '+site)
        need(w['insertionEnvelopeComplete'],'lost ±8 native insertion envelope')
        found.append(w);union.update(cells)
    with ZipFile(candidate) as z:
        after=geom(z)
        with ZipFile(old) as original:
            before=geom(original)
            for family,data in old_sites().items():
                p=policy[family];save(OLD,p['site'],family,p['species'],p['realm'],p['level'],data['bed'],data['observer'],data['cells'],before,after)
        for (label,pin,key,sub,num),source in zip(SOURCES,sources,strict=True):
            need(h(source.read_bytes())==pin,'wrong exact source '+label)
            with ZipFile(source) as zs:
                before=geom(zs);r=json.loads(zs.read('geometry-receipt.json'))['composition'][key];groups=r[sub] if sub else r;count=0
                for name,data in groups.items():
                    realm=data.get('realm',name.title());group=data.get('name',name)
                    for x in data['beds']:
                        f,sp,lv=x['family'],x['species'],x['level'];b=tuple(x['bed']);o=tuple(x['observer']);cells={}
                        rad=x.get('bedRadius',1 if label=='starter' else 2)
                        for X in range(b[0]-rad,b[0]+rad+1):
                            for Z in range(b[2]-rad,b[2]+rad+1):
                                tread(cells,(X,b[1],Z,'minecraft:'+x['bedSupport']))
                                if label!='starter':cells[X,b[1]+3,Z]='minecraft:air'
                        for path in (x['retreatA'],x['retreatB']):
                            for p in path:
                                if label=='starter':
                                    a,y,c=p;tread(cells,(*p,before[0]((a,y-1,c))['Name']))
                                else:foot(cells,before[0],p)
                        add_rays(cells,sense(o,b)[1])
                        site=x.get('slot',group.lower().replace(' ','-')+'-'+sp.lower())
                        save(pin,site,f,'cobblemon:'+sp.lower(),realm,lv,b,o,cells,before,after);count+=1
                need(count==num,'source population census changed')
    need(len(found)==72 and set(previous)=={r['site'] for r in found} and len(union)==oldproof['uniqueProtectedCells']==19141,'wrong protected 72-cell census')
    need(Counter(r['realm'] for r in found)=={'Articuno':24,'Zapdos':24,'Moltres':24},'physical realm imbalance')
    return found,previous,len(union)
def verify(base,candidate,signed,coverage,old,old_policy,sources):
    need(h(base.read_bytes())==BASE and h(candidate.read_bytes())==FULL and h(signed.read_bytes())==SIGNED,'wrong exact candidate inputs')
    # Independent raw changed packet/region comparison. No other historical
    # route, provisioning, sanctuary or fishing region may be touched.
    with ZipFile(base) as a,ZipFile(candidate) as b:
        ma,mb=(json.loads(z.read('geometry-receipt.json')) for z in (a,b))
        need(ma['regions'].keys()==mb['regions'].keys() and len(ma['regions'])==55,'map roster differs')
        need({n for n in ma['regions'] if a.read(n)!=b.read(n)}=={REGION},'nonlocal region changed')
        x,y=records(a.read(REGION)),records(b.read(REGION))
        need(x.keys()==y.keys() and {n for n in x if x[n]!=y[n]}=={PACKET},'unexpected packet delta')
        expected,oldcells,newcells,removed=wet_packet(x[PACKET]);need(y[PACKET]==expected,'exact native packet differs')
        need(ma['terrain_chunks']==mb['terrain_chunks']==16909 and mb['source_water']==113 and ma['dry_blocks']-mb['dry_blocks']==166,'wrong native hydrology census')
        carry=dict(mb['composition']);carry.pop('rimewoodColdwaterPool');need(carry==ma['composition'],'old composition metadata changed')
    found,prior,protected=proof_slots(candidate,coverage,old,old_policy,sources)
    print('72 exact protected-site witnesses passed, starting native graph',file=sys.stderr,flush=True)
    g=RimewoodGraph(candidate)
    waypoints=json.loads(signed.read_text())['candidateWaypoints']
    center=g.distances(CENTRAL,{tuple(w['feet']) for w in waypoints}|{(-1289,105,-441),(-1287,105,-440)})
    rows=[];count=0;homes={}
    for realm in ('Articuno','Zapdos','Moltres'):
        ww=[r for r in waypoints if r['realm']==realm.lower()]
        home=next(tuple(r['feet']) for r in ww if r['category']=='sanctuary')
        rr=[r for r in found if r['realm']==realm];targets={tuple(r['feet']) for r in ww}|{tuple(r[k]) for r in rr for k in ('bed','observer')}
        if realm=='Articuno':targets|={SHORE,OBS}
        d=g.distances(home,targets)
        for r in ww:
            p=tuple(r['feet']);need((center[p],d[p])==(r['steps_from_archive'],r['steps_from_sanctuary']),'signed route changed '+r['name']);count+=2
        for r in rr:
            b,o=tuple(r['bed']),tuple(r['observer']);q=prior[r['site']]
            need((d[b],d[o])==(q['homeToBed'],q['homeToObserver']),'primary home-to-site path changed '+r['site'])
            rows.append({'site':r['site'],'realm':realm,'homeToBed':d[b],'homeToObserver':d[o],'exactCellWitness':r['cellWitness']})
        if realm=='Articuno':homes={'shore':d[SHORE],'observer':d[OBS]}
    need(count==42 and len(rows)==72,'missing signed/physical paths')
    need((center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'original fishing bank route changed')
    for x,y,z in g.water:
        i=g.chunks[x//16,z//16][x%16+16*(z%16)];need(not(g.feet[i]&(1<<(y+1+OFF))),'water treated as dry footing')
    return {'base':BASE,'archive':FULL,'nativeChunks':len(g.chunks),'preservedSignedDistances':42,
            'preservedHomeToBedAndObserverDistances':144,'priorPhysicalSlots':72,'byRealm':{'Articuno':24,'Zapdos':24,'Moltres':24},
            'rawProtectedCellsExact':protected,'waterSources':113,'waterForbiddenAsDryFooting':113,'originalFishingBankDistances':[1673,1670],
            'newBankHomePaths':homes,'onlyOneNativePacketChanged':True,'rows':rows,'runtimeActivated':False,'nativePlayed':False,
            'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','signed','coverage','old','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
