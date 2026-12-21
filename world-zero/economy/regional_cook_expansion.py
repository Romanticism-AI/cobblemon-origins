"""Exact later-geometry, OFF regional Cook supply expansion; no XP/recipe change."""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json,math
from pathlib import Path
from zipfile import ZipFile

import rushwater_siltbud_cook as rush
import ember_scrape_sootcap_cook as ember
from iceglass_moraine_sill import records,local
from stormfern_usable_repair_reserve import bundle,js,need
from provision_barter import SILT,SOOT

DC8='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
PROGRESSION='14d84b99ecead92404c1292e614bf1c5a824da6d666ff849c783a5c315cce021'
WORLD=Path(__file__).resolve().parents[1]
ROUTE_SOURCE=WORLD/'qa/evidence/Late-Three-Realm-Terrace-V2-Routes.json'
ROUTE_PIN='dacc15566dd3889b8efef987952763c98fdab91c7a84e763b1cedfb70a20cd93'
NS='origins_cook_supply_expansion'
G='owcse_gate';NOW='owcse_now';OWNER='owcse_owner';LEFT='owcse_left';LAST='owcse_last';DUE='owcse_lease';READY='owcse_ready';TAPS='owcse_taps';GRADE='owcse_grade';COUNT='owcse_marks';DELTA='owcse_delta';HIT='owcse_hit';OK='owcse_ok'

@dataclass(frozen=True)
class Site:
    key:str;realm:int;label:str;host:tuple;stand:tuple;soil:str;floor:str

ORIGINALS={
 2:Site('rushwater_original',2,'Rushwater Siltbud',rush.HOST,rush.STAND,'clay','clay'),
 3:Site('ember_original',3,'Ember Scrape Sootcap',ember.HOST,ember.STAND,'basalt','basalt')}
SITES=(
 Site('reedbank',2,'Reedbank Siltbud', (928,70,607),(927,70,607),'clay','tuff'),
 Site('southern_shelf',2,'South Shelf Siltbud',(941,67,613),(940,67,613),'clay','tuff'),
 Site('ashfold',3,'Ashfold Sootcap',(-1029,90,624),(-1028,90,624),'basalt','tuff'),
 Site('basalt_runoff',3,'Basalt Runoff Sootcap',(-1027,93,590),(-1027,93,589),'smooth_basalt','smooth_basalt'),
 Site('cinder_road',3,'Cinder Road Sootcap',(-967,98,590),(-967,98,589),'smooth_basalt','smooth_basalt'))
# Distinct reviewed successor preserves durable site key and claim identity.
RELOCATED_SITES=tuple(s if s.key!='cinder_road' else Site(s.key,3,'Cinder Nook Sootcap',(-963,99,592),(-963,99,591),'smooth_basalt','smooth_basalt') for s in SITES)
RELOCATION={'key':'cinder_road','retainedPriorHost':[-967,98,590],'retainedPriorStand':[-967,98,589],'newHost':[-963,99,592],'newStand':[-963,99,591],'reason':'Cinder Road physical placement lengthened signed global routes; preserve dead-end adjacency at new site'}
AREAS={2:(900,980,550,630),3:(-1080,-950,565,680)}
BASES={2:rush,3:ember};PINS={2:SILT,3:SOOT}
def h(raw):return sha256(raw).hexdigest()
def pos(p):return ' '.join(map(str,p))
def dy(p,y):return (p[0],p[1]+y,p[2])
def expected(s):
    return {dy(s.host,-2):s.soil,dy(s.host,-1):'air',s.host:'air',dy(s.host,1):'air',
        dy(s.stand,-1):s.floor,s.stand:'air',dy(s.stand,1):'air',dy(s.stand,2):'air'}
def footprint(s):return {dy(s.host,-1):'moss_block' if s.realm==2 else 'podzol',s.host:'fern' if s.realm==2 else 'brown_mushroom'}
def center(s):return (s.stand[0]+.5+.35*(s.host[0]-s.stand[0]),s.stand[1],s.stand[2]+.5+.35*(s.host[2]-s.stand[2]))

def native_area(raw,area):
    xmin,xmax,zmin,zmax=area; chunks=defaultdict(set)
    for cx in range(xmin//16,xmax//16+1):
        for cz in range(zmin//16,zmax//16+1):chunks[(cx//32,cz//32)].add((cx,cz))
    out={};regions={}
    with ZipFile(BytesIO(raw)) as z:
        for (rx,rz),cs in sorted(chunks.items()):
            p=f'region/r.{rx}.{rz}.mca'
            if p not in z.namelist():continue
            blob=z.read(p);regions[p]=h(blob);out.update(local(records(blob),cs))
    return out,regions

def dry_pairs(realm,vox,points):
    out=[]
    for a in points:
        if realm==2:
            paths=rush.walk(vox,a);need(all(b in paths for b in points),'bounded wetland waypoint unreachable')
            out.extend((a,b,paths[b]) for b in points)
        else:
            for b in points:
                q=ember.navigate(vox,a,b);need(q,'bounded ashland waypoint unreachable')
                out.append((a,b,len(q)-1))
    return out

def bind(root,dc8,progression,*,relocated=False):
    need(type(relocated) is bool,'explicit reviewed relocation mode required');site_catalog=RELOCATED_SITES if relocated else SITES
    need((h(dc8),h(progression))==(DC8,PROGRESSION),'exact later review terrain lineage required')
    # Re-run original signed source geometry assessments; no archive is repinned.
    originals={2:rush.bind(root,dc8),3:ember.bind(root,dc8)}
    proofs={2:json.loads((root/'hunts/Rushwater-Flats-Hunt-Proof.json').read_bytes()),
            3:json.loads((root/'hunts/Ashford-Ember-Scrape-Proof.json').read_bytes())}
    water=json.loads((root/'hunts/Rushwater-Flats-Retained-Water-Preview.json').read_bytes())['source_cells']
    preview={tuple(p):'water' for p in water}
    route_raw=ROUTE_SOURCE.read_bytes();need(h(route_raw)==ROUTE_PIN,'signed local campaign waypoint source changed')
    waypoints=json.loads(route_raw)['candidateWaypoints']
    result={}
    for realm,area in AREAS.items():
        old,oldregions=native_area(dc8,area);native,regions=native_area(progression,area)
        sites=(ORIGINALS[realm],*(s for s in site_catalog if s.realm==realm))
        proof=proofs[realm]; additions={}
        if realm==2:
            points=[tuple(proof[k]) for k in ('entry','retreat','habitat_center')]+[a[2] for a in rush.ANCHORS]
            protected=list(points)
        else:
            points=[tuple(p) for p in proof['retreat_check']['source_join_feet']]+[tuple(proof[k]) for k in ('field','quiet_ledge')]+[tuple(p) for p in proof['habitat_candidate_cells']]
            protected=points+[tuple(p) for k in ('east_outbound','west_outbound','shelter_spur') for p in proof[k]]
        # Include signed campaign destinations within this exact bounded native graph.
        for w in waypoints:
            pt=tuple(w['feet'])
            if area[0]<=pt[0]<=area[1] and area[2]<=pt[2]<=area[3] and w['realm'].lower()==('zapdos' if realm==2 else 'moltres'):
                points.append(pt);protected.append(pt)
        points=list(dict.fromkeys(points));existing_points=set(points)|{sites[0].stand}
        for s in sites:
            exp=expected(s);need(all(old.get(k,'air')==native.get(k,'air')==v for k,v in exp.items()),'native later terrain changed selected footprint')
            need(math.dist((s.host[0],s.host[2]),(s.stand[0],s.stand[2]))==1,'noncardinal stand')
            need(all(p not in additions and p not in native and p not in preview for p in footprint(s)),'plant overwrites native or preview fluid')
            if s is not ORIGINALS[realm]:
                need(all((s.host[0]-p[0])**2+(s.host[2]-p[2])**2>9 for p in protected),'plant intersects signed/hunt path buffer')
                need(all(math.dist((s.host[0],s.host[2]),(other.host[0],other.host[2]))>=13 for other in sites if other!=s),'resource pockets too close')
            if realm==2:
                distance=min(abs(s.host[0]-a)+abs(s.host[2]-c) for a,_,c in water)
                if s is not ORIGINALS[realm]:need(3<=distance<=12,'not a dry silt-water fringe')
            else:
                x,y,z=s.host;distance=sum(1 for dx in range(-2,3) for dz in range(-2,3) if 0<abs(dx)+abs(dz)<=3 and native.get((x+dx,y+1,z+dz)) in {'basalt','blackstone','smooth_basalt','tuff','cobbled_deepslate'})
                if s is not ORIGINALS[realm]:need(distance>=2,'Sootcap lacks shaded rock niche')
                need(not any(v in ('water','lava') for (x1,_,z1),v in native.items() if abs(x1-x)+abs(z1-z)<=3),'fluid near ash niche')
            additions.update(footprint(s));points.append(s.stand)
        points=list(dict.fromkeys(points));after=native|additions
        before_pairs=dry_pairs(realm,native,points);after_pairs=dry_pairs(realm,after,points)
        def compare(before,after):
            changes=[]
            for (a,b,old),(c,d,new) in zip(before,after,strict=True):
                need((a,b)==(c,d),'route comparison mismatch')
                if a in existing_points and b in existing_points:need(old==new,'combined plant placement changes protected existing paths')
                else:need(0<=new-old<=6,'new food stance detour outside local six-edge bound')
                if old!=new:changes.append([a,b,old,new])
            return changes
        dry_changes=compare(before_pairs,after_pairs)
        preview_pairs=[];wet_changes=[]
        if realm==2:
            original_preview=native|preview;new_preview=after|preview
            preview_pairs=dry_pairs(realm,original_preview,points)
            new_pairs=dry_pairs(realm,new_preview,points);wet_changes=compare(preview_pairs,new_pairs);preview_pairs=new_pairs
        result[str(realm)]={'regions':regions,'sourceRegions':oldregions,'sites':[
            {'key':s.key,'label':s.label,'host':s.host,'stand':s.stand,'expected':list(expected(s).items()),'footprint':list(footprint(s).items()),
             'ecologicalIndicator':min(abs(s.host[0]-a)+abs(s.host[2]-c) for a,_,c in water) if realm==2 else sum(1 for dx in range(-2,3) for dz in range(-2,3) if 0<abs(dx)+abs(dz)<=3 and native.get((s.host[0]+dx,s.host[1]+1,s.host[2]+dz)) in {'basalt','blackstone','smooth_basalt','tuff','cobbled_deepslate'})}
            for s in sites],'protectedPoints':sorted(existing_points),'allMeasuredPoints':points,'dryDistancePairs':after_pairs,'wetPreviewDistancePairs':preview_pairs,
            'newDryStanceDetours':dry_changes,'newWetStanceDetours':wet_changes,
            'originalGeometryRevalidated':True,'addedPlants':len(sites)-1,'allPlantVoxelsNewAir':True,
            'nativeGlobalRouteAudit':False}
    proof={'schema':'origins/regional-cook-later-sites/1','archive':PROGRESSION,'source':DC8,
        'active':False,'visualApproval':False,'nativePlayed':False,'routeSourceSha256':ROUTE_PIN,'realms':result}
    if relocated:proof['relocation']=RELOCATION
    return proof

def guard(s):return 'execute unless '+s+' run return 0'
def call(s):return f'function {NS}:{s}'
def tell(s):return 'tellraw @s '+json.dumps({'text':s})
def score(who,obj,range_):return f'score {who} {obj} matches {range_}'
def sv(who,obj,n):return f'scoreboard players set {who} {obj} {n}'
def op(a,x,oper,b,y):return f'scoreboard players operation {a} {x} {oper} {b} {y}'

def compile_expansion(evidence,*,relocated=False):
    need(type(relocated) is bool and (evidence.get('relocation')==RELOCATION if relocated else 'relocation' not in evidence),'exact explicit relocation evidence required')
    site_catalog=RELOCATED_SITES if relocated else SITES
    need(evidence['schema']=='origins/regional-cook-later-sites/1' and evidence['archive']==PROGRESSION and evidence['source']==DC8 and evidence['routeSourceSha256']==ROUTE_PIN
         and evidence['active'] is False and evidence['nativePlayed'] is False and set(evidence['realms'])=={'2','3'},'wrong site evidence')
    f={};P=f'data/{NS}/function/'
    def put(k,*rows):f[P+k+'.mcfunction']=('\n'.join(rows)+'\n').encode()
    site_id=lambda s:'#cse_'+s.key
    gates=lambda b:(guard(score('#armed',G,'1')),guard(score('#armed',b.G,'1')),guard(f'function {b.NS}:expansion_link'))
    load=[*(f'scoreboard objectives add {o} dummy' for o in (G,NOW,OWNER,LEFT,LAST,DUE,READY,TAPS,GRADE,COUNT,DELTA,HIT,OK)),
          sv('#armed',G,0),f'scoreboard players add #prior {NOW} 0']
    tick=['execute store result score #clock '+NOW+' run time query gametime',
          f'execute unless score #clock {NOW} matches 0..2147482500 run return run '+call('operator/disarm'),
          f'execute if score #clock {NOW} < #prior {NOW} run return run '+call('operator/disarm'),op('#prior',NOW,'=','#clock',NOW)]
    disarm=[sv('#armed',G,0)]
    plant=[guard('dimension minecraft:overworld'),guard(score('#armed',G,'0')),'execute if entity @a run return 0',
        *(guard(score('#armed',k,'1')) for k in ('owca_gate','owpa_gate','owxt_gate'))]
    arm=[guard('dimension minecraft:overworld')]
    for realm,b in BASES.items():
        # Link handshake must be exposed by the exact base peer transformer.
        arm.extend((guard(score('#armed',b.G,'1')),guard(f'function {b.NS}:expansion_link'),guard(f'function {b.NS}:shape')))
        plant.append(guard(f'function {b.NS}:expansion_link'))
        others=[s for s in site_catalog if s.realm==realm]
        need([row['key'] for row in evidence['realms'][str(realm)]['sites']]==[ORIGINALS[realm].key,*[s.key for s in others]],'exact site roster changed')
        put(f'lease/{realm}/original',*(f'execute if score {site_id(s)} {OWNER} = @s owze_id if score {site_id(s)} {DUE} > #clock {NOW} run return 0' for s in others),'return 1')
        for s in others:
            k=s.key;n=site_id(s);marker=f'owcse.{k}'
            sel=f'@e[type=minecraft:interaction,tag={marker},distance=..0.14]'
            scope='execute in minecraft:overworld positioned '+pos(center(s))+' '
            declared=next(row for row in evidence['realms'][str(realm)]['sites'] if row['key']==k)
            need(dict((tuple(p),v) for p,v in declared['expected'])==expected(s),'site expected proof changed')
            exp=expected(s);fp=footprint(s)
            shape=[guard(f'loaded {pos(p)}') for p in exp]+[guard(f'block {pos(p)} minecraft:{v}') for p,v in exp.items() if p not in fp]
            put(k+'/preplant',*shape,*(f'execute unless block {pos(p)} minecraft:air unless block {pos(p)} minecraft:{v} run return 0' for p,v in fp.items()),
                *(f'execute positioned {pos(p)} if entity @e[dx=0,dy=1,dz=0] run return 0' for p in fp),'return 1')
            plant.append(guard(call(k+'/preplant')))
            put(k+'/plant',guard(call(k+'/preplant')),*(f'execute if block {pos(p)} minecraft:air run setblock {pos(p)} minecraft:{v} keep' for p,v in fp.items()),guard(call(k+'/shape')),'return 1')
            put(k+'/shape',*shape,*(guard(f'block {pos(p)} minecraft:{v}') for p,v in fp.items()),'return 1')
            arm.append(guard(call(k+'/shape')))
            load.extend((f'scoreboard players add {n} {READY} 0',scope+'run kill '+sel,call(k+'/release')))
            disarm.extend((scope+'run kill '+sel,call(k+'/release')))
            tick.extend((f'execute if score {n} {OWNER} matches 1.. if score {n} {DUE} <= #clock {NOW} run '+call(k+'/release'),
                         f'execute if score {n} {READY} matches 1.. if score {n} {READY} <= #clock {NOW} run '+sv(n,READY,0),
                         scope+f'unless score #armed {G} matches 1 run kill {sel}',
                         scope+f'unless score #armed {b.G} matches 1 run kill {sel}',
                         scope+f'unless function {b.NS}:expansion_link run kill {sel}',
                         scope+f'if score #armed {G} matches 1 if score #armed {b.G} matches 1 if function {b.NS}:expansion_link run '+call(k+'/node')))
            put(k+'/release',*(sv(n,o,0) for o in (OWNER,LEFT,LAST,DUE,TAPS,GRADE)))
            put(k+'/eligible',*gates(b),guard(f'function {b.NS}:eligible'),guard(call(k+'/shape')),
                guard(f'entity @s[x={s.stand[0]+.5},y={s.stand[1]},z={s.stand[2]+.5},distance=..0.76]'),
                'execute if items entity @s weapon.mainhand * run return 0','return 1')
            blocker=[f'execute if score #site {b.OWNER} = @s owze_id if score #site {b.DUE} matches 1.. run return run '+tell('Finish your first food resource claim before taking another.')]
            blocker.extend(f'execute if score {site_id(other)} {OWNER} = @s owze_id if score {site_id(other)} {DUE} > #clock {NOW} run return run '+tell('Finish your current food resource claim first.') for other in others if other!=s)
            put(k+'/first',*blocker,op(n,OWNER,'=','@s','owze_id'),op(n,LEFT,'=','@s','owrp_leaves'),op(n,LAST,'=','#clock',NOW),
                op(n,DUE,'=','#clock',NOW),f'scoreboard players add {n} {DUE} {b.LEASE}',sv(n,TAPS,1),sv(n,GRADE,1),
                tell('Food resource claimed. Follow the sparks.'),'return 1')
            window='8..14' if realm==2 else '7..11';min_hit=6 if realm==2 else 5
            taps=[guard(call(k+'/eligible')),guard(score(n,READY,'0')),guard(score(n,COUNT,'1')),
                  'scoreboard players add @s owrp_leaves 0',
                  f'execute if score {n} {OWNER} = @s owze_id unless score {n} {LEFT} = @s owrp_leaves run '+call(k+'/release'),
                  f'execute if score {n} {OWNER} matches 0 run return run '+call(k+'/first'),
                  guard(f'score {n} {OWNER} = @s owze_id'),guard(f'score {n} {LEFT} = @s owrp_leaves'),
                  op('@s',DELTA,'=','#clock',NOW),op('@s',DELTA,'-=',n,LAST),guard(score('@s',DELTA,f'{min_hit}..'))]
            if realm==3:taps.extend((guard(score(n,TAPS,'1..2')),f'execute if score {n} {TAPS} matches 1 run return run '+call(k+'/second')))
            else:taps.append(guard(score(n,TAPS,'1')))
            taps.extend((sv('@s',OK,0),op('@s',GRADE,'=',n,GRADE),f'execute if score @s {DELTA} matches {window} run scoreboard players add @s {GRADE} 1',
                *(f'execute if score @s {GRADE} matches {q} run '+call(k+f'/deliver/{q}') for q in ((1,2) if realm==2 else (1,2,3))),
                f'execute unless score @s {OK} matches 1 run return run '+tell('Free one inventory slot. No resource or stock spent.'),
                op('@s',b.WITNESS,'=','@s','owze_id'),op(n,READY,'=','#clock',NOW),f'scoreboard players add {n} {READY} {b.COOLDOWN}',
                call(k+'/release'),tell('One genuine food resource gathered. Use the existing local Cook recipe.')))
            put(k+'/take',*taps)
            if realm==3:put(k+'/second',f'execute if score @s {DELTA} matches {window} run scoreboard players add {n} {GRADE} 1',
                sv(n,TAPS,2),op(n,LAST,'=','#clock',NOW),op(n,DUE,'=','#clock',NOW),f'scoreboard players add {n} {DUE} {b.LEASE}',tell('One tap remains. Follow the sparks.'))
            for q in ((1,2) if realm==2 else (1,2,3)):
                put(k+f'/deliver/{q}',*(f'execute if score @s {OK} matches 0 unless items entity @s {slot} * store success score @s {OK} run item replace entity @s {slot} with {b.plant(q)} 1' for slot in b.SLOTS))
            put(k+'/read',sv('#hit',HIT,-1),f'execute if data entity @s attack.timestamp store result score #hit {HIT} run data get entity @s attack.timestamp 1',
                op('#hit',DELTA,'=','#clock',NOW),op('#hit',DELTA,'-=','#hit',HIT),
                f'execute if data entity @s attack if score #hit {DELTA} matches 0..1 on attacker at @s run '+call(k+'/take'),
                'execute if data entity @s attack run data remove entity @s attack')
            put(k+'/node',f'execute unless {call(k+"/shape")} run kill {sel}',
                f'execute if {call(k+"/shape")} if entity @a[distance=..12,gamemode=adventure,scores={{owz_realm={realm}}}] unless entity {sel} run summon minecraft:interaction ~ ~ ~ {{width:0.52f,height:0.9f,response:1b,Tags:["{marker}"]}}',
                sv(n,COUNT,0),f'execute as {sel} run scoreboard players add {n} {COUNT} 1',
                f'execute unless score {n} {COUNT} matches 1 as {sel} if data entity @s attack run data remove entity @s attack',
                guard(score(n,COUNT,'1')),guard(call(k+'/shape')),
                op(n,DELTA,'=','#clock',NOW),op(n,DELTA,'-=',n,LAST),
                f'execute if score {n} {OWNER} matches 1.. if score {n} {DELTA} matches {window} run particle minecraft:crit ~ ~0.4 ~ .07 .08 .07 0 1 normal @a[distance=..7]',
                f'execute as {sel} run '+call(k+'/read'))
    plant.extend(call(s.key+'/plant') for s in site_catalog);plant.extend(guard(call(s.key+'/shape')) for s in site_catalog);plant.append('return 1')
    arm.extend((sv('#armed',G,1),'return 1'))
    put('operator/plant',*plant);put('operator/arm',*arm);put('operator/disarm',*disarm,'return 1')
    put('load',*load);put('tick',*tick)
    f['pack.mcmeta']=js({'pack':{'pack_format':48,'description':'OFF regional Cook expansion; exact linked base peers required'}})
    for event in ('load','tick'):f[f'data/minecraft/tags/function/{event}.json']=js({'values':[NS+':'+event]})
    f['origins-regional-cook-expansion.json']=js({'schema':'origins/regional-cook-expansion/1','active':False,'sourceEvidenceSha256':h(js(evidence)),'sourceEvidence':evidence,
        'extraPoolsByRealm':{'Zapdos':2,'Moltres':3},'totalLinkedPools':{'Zapdos':3,'Moltres':4},'basePeerSha256':{str(k):v for k,v in PINS.items()},
        'cooldownsUnchanged':{'Zapdos':rush.COOLDOWN,'Moltres':ember.COOLDOWN},'recipesAndXpUnchanged':True,'oneLiveClaimPerPlayerPerRealm':True})
    return bundle(f)

def _link_files(f,realm):
    # Structural fixture helper. Only link_base below qualifies an archive.
    f=dict(f);b=BASES[realm]
    path=b.B+'node/take.mcfunction';body=f[path].decode()
    old=f'execute if score #site {b.OWNER} matches 0 run return run function {b.NS}:node/first'
    need(body.count(old)==1,'exact original single-pool claim boundary changed')
    prior=f'execute if score #site {b.OWNER} matches 0 unless function {NS}:lease/{realm}/original run return run '+tell('Finish your other food resource claim first.')
    f[path]=body.replace(old,prior+'\n'+old).encode()
    link=b.B+'expansion_link.mcfunction';need(link not in f,'existing peer link collision')
    f[link]=b'return 1\n'
    f['origins-cook-expansion-peer.json']=js({'schema':'origins/cook-expansion-peer/1','predecessor':PINS[realm],'active':False})
    return bundle(f)

def link_base(raw,realm):
    """Only exact unmodified signed single-pool original can be linked."""
    need(realm in BASES and h(raw)==PINS[realm],'exact historical single-pool Cook peer required, no repin')
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate single-pool peer entries')
        return _link_files({k:z.read(k) for k in z.namelist()},realm)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('root','dc8','progression','out','proof'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--relocated',action='store_true',help='Generate separate Cinder Nook successor; old archive remains immutable.')
    a=p.parse_args();proof=bind(a.root,a.dc8.read_bytes(),a.progression.read_bytes(),relocated=a.relocated);raw=compile_expansion(proof,relocated=a.relocated)
    with a.proof.open('x') as f:json.dump(proof,f,indent=2)
    with a.out.open('xb') as f:f.write(raw)
    print(h(raw))
