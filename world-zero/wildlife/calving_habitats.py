"""Two exact Calving Basin habitat trials, with no ambient spawning or progression."""
from argparse import ArgumentParser
import json
from math import dist
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from calving_basin import APPROACH, OUTWASH, TERRACE, REGION, SOURCE
from rimecross_valley import digest, distances, floors, line, neighbors, read, req, top
from gustbreak_private_habitats import CAT
from outwash_starter_habitats import MOD, sense
from rushwater_private_pilot import render
from wildlife_bridge import export

HOST='46eb862fe1d49961944d3a7fad944d9139a51bd64da01fae2e6be5a9cddc6a95'
CANDIDATE='46be6395d64a6132d34fdeccf84e1fa6e85f25588a4e445d212242f3a411874d'
NATIVE='c7aa905efe15afdbac1759921267d60f5ec989719633031c4cba8d4926ef720e'
DRY={'snow_block','stone','tuff','andesite','calcite','cobblestone','packed_ice','blue_ice'}
ICE={'packed_ice','blue_ice'}
SITES={
    'snowcap':dict(name='Snowcap Terrace', root='Snom', family='F023', generation=8, level=5,
        role='Mage', approval='agent_reviewed', types=('ice','bug'), bed=(-1847,142,-1882),
        retreat=((-1842,144,-1880),(-1842,144,-1879),(-1842,144,-1878),(-1842,143,-1877),
            (-1842,143,-1876),(-1842,142,-1875),(-1842,142,-1874),(-1842,142,-1873),
            (-1842,142,-1872),(-1842,142,-1871)), ecological='wind-loaded snow above calcite'),
    'icewash':dict(name='Split-Ice Wash', root='Bergmite', family='F008', generation=6, level=6,
        role='Guardian', approval='user_approved', types=('ice',None), bed=(-1870,116,-1826),
        retreat=((-1864,116,-1828),(-1864,115,-1829),(-1864,114,-1830),(-1864,113,-1831),
            (-1864,112,-1832),(-1864,111,-1833),(-1864,110,-1834),(-1864,110,-1835),
            (-1864,110,-1836),(-1863,110,-1836)), ecological='incised glacial ice bank'),
}


def pin(path, expected):
    raw=path.read_bytes()
    req(digest(raw)==expected,f'Wrong exact input: {path.name}')
    return raw


def site_geometry(blocks,old,site,trail,reachable,top_y,stands):
    bed=site['bed']
    route=site['retreat']
    stand,end=route[0],route[-1]
    protected={(x,z) for x,_,z in trail}|{(x,z) for x,_,z in old}
    protected.update((x,z) for (x,_,z),m in blocks.items()
                     if m in {'copper_block','stone_bricks','deepslate_bricks'} or m.endswith('_ore'))
    req(end in trail and all(p in reachable for p in (bed,*route)), 'Lost signed terrain access')
    req(all(b in neighbors(blocks,stands,a) and a in neighbors(blocks,stands,b)
            for a,b in zip(route,route[1:])), 'Retreat is not traversable in both directions')
    def support(p):
        x,y,z=p
        m=blocks.get((x,y-1,z))
        req(m in DRY and all((x,y+a,z) not in blocks for a in range(3)),f'Unsafe footing {p}')
        return (*p,m)
    x,y,z=bed
    pads=[(a,y,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
    pins=[support(p) for p in (stand,*pads)]
    retreat=[support(p) for p in route[1:]]
    req(not any(p[3] in ICE for p in (pins[0],*retreat)),'Retreat cannot depend on sliding ice')
    margin=min(abs(a-u)+abs(b-v) for a,_,b in pads for u,v in protected)
    req(margin>=5 and all(p[::2] not in protected for p in route[:-1]),'Threatens protected campaign route')
    eye,ray=sense(stand,bed)
    safe_ray=sense(end,bed)[1]
    cover=next((p for p in safe_ray if p in blocks),None)
    req(5<eye<8 and dist(stand,bed)>4.5 and all(p not in blocks for p in ray)
        and cover is not None, 'Clear view or withdrawal cover failed')
    ground=[blocks[a,top_y[a,b],b] for a in range(x-5,x+6) for b in range(z-5,z+6) if (a,b) in top_y]
    needed={'Snom':('snow_block',),'Bergmite':tuple(ICE)}[site['root']]
    req(sum(ground.count(m) for m in needed)>=30,'Wrong local ecology')
    return dict(site=site['name'],ecology=site['ecological'],family=site['family'],species=site['root'],
        stageII=site['approval'],role=site['role'],level=site['level'],nativeTypes=[t for t in site['types'] if t],
        bed=bed,stand=stand,retreat=retreat,pins=pins,approachEdges=reachable[stand],
        retreatEdges=len(route)-1,protectMargin=margin,eyeDistance=round(eye,3),sightRay=ray,
        cover=(*cover,blocks[cover]),ecologyColumns=sum(ground.count(m) for m in needed),
        terrain=CANDIDATE,sourceRegion=SOURCE,candidateRegion=NATIVE,defaultOff=True,
        nativeRuntimeTested=False,ambientSpawning=False,scriptedAggression=False,
        progression=False,payouts=False,catchable=False)


def verify(host, candidate, catalog, mod):
    pin(host,HOST);pin(candidate,CANDIDATE)
    rows={r['id']:r for r in json.loads(pin(catalog,CAT))['registry']}
    pin(mod,MOD)
    with ZipFile(host) as h,ZipFile(candidate) as c,ZipFile(mod) as jar:
        prior,current=h.read(REGION),c.read(REGION)
        req(digest(prior)==SOURCE and digest(current)==NATIVE,'Wrong signed native region')
        proof={}
        _,blocks=read(current,(-4,-4));_,old=read(prior,(-4,-4))
        req(all(blocks.get(p)==m for p,m in old.items()),'Prior region not preserved')
        trail=set(line(OUTWASH))|set(line(TERRACE))
        stand= floors(blocks)
        reachable=distances(blocks,stand,APPROACH)
        top_y=top(blocks)
        for key,s in SITES.items():
            r=rows[s['family']]
            native=json.loads(jar.read(f"data/cobblemon/species/generation{s['generation']}/{s['root'].lower()}.json"))
            req(('Articuno' in r['realms'] and (r['species'],r['class'],r['approval'])==
                 (s['root'],s['role'],s['approval'])) and native['implemented'] and
                (native['name'],native['primaryType'],native.get('secondaryType'))==(s['root'],*s['types']),
                'Species differs from pinned canonical registry or Cobblemon runtime')
            proof[key]=site_geometry(blocks,old,s,trail,reachable,top_y,stand)
        req(dist(*(p['bed'] for p in proof.values()))>45,'Populations overlap')
    return proof


NS='origins_calving_icewash'
def icewash_pack(proof, *, stock=False):
    s=SITES['icewash']
    req(proof['stageII']=='user_approved','No specimen provider for a proposed species role')
    out=render(proof,stand=tuple(proof['stand']),bed=tuple(proof['bed']),species='bergmite',
           namespace=NS,prefix='owcb',name=s['name'],realm=1,stock=stock,level=s['level'],extra_floor=DRY)
    def fn(name):return f'data/{NS}/function/{name}.mcfunction'
    eligible=out[fn('eligible')]
    # Recheck terrain at the actual player position before request and again
    # before any one-shot consumption, without allowing Creative or stale IDs.
    extra=['execute unless entity @s[tag=owze.issued,nbt={OnGround:1b},scores={owze_id=1..,owzp_lv=6..10}] run return 0']
    for x,y,z,material in proof['retreat']:
        extra += [f'execute unless loaded {x} {y} {z} run return 0',
                  f'execute unless block {x} {y-1} {z} minecraft:{material} run return 0']
        extra += [f'execute unless block {x} {y+i} {z} minecraft:air run return 0' for i in range(3)]
    extra += [f'execute unless block {x} {y} {z} minecraft:air run return 0' for x,y,z in proof['sightRay']]
    x,y,z,m=proof['cover']
    extra += [f'execute unless block {x} {y} {z} minecraft:{m} run return 0']
    out[fn('eligible')]='\n'.join([*extra,eligible.rstrip()])+'\n'
    if not stock:
        # The only emitted native provider is the approved literal base root.
        out[fn('native_spawn')]='spawnpokemon bergmite level=6 uncatchable\n'
        bed=out[fn('bed')].replace(' {species:"bergmite"}','').replace('Species:"cobblemon:bergmite",','Species:"cobblemon:bergmite",Level:6,')
        out[fn('bed')]=bed
    return out


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('host','candidate','catalog','mod','out'):p.add_argument(name,type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    proof=verify(a.host,a.candidate,a.catalog,a.mod)
    a.out.mkdir()
    (a.out/'Calving-Habitat-Proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    export(icewash_pack(proof['icewash']),a.out/'Split-Ice-Wash-OFF.zip')
    export(icewash_pack(proof['icewash'],stock=True),a.out/'Split-Ice-Wash-PARSER-DO-NOT-INSTALL.zip')
