"""Standalone OFF-by-default Fulgar inspection; no integration into shipped archives."""
import argparse
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sparse_world import bounded_read, parse_job, parse_masks, strict
from moltres.ashford_channel import independent_walk

NS='origins_fulgar_grounding'
CTL='ofrw_ctl'
STEP='ofrw_step'
PROOF='4e993e54ff8fe0072200daec1a1d264b01e23a77c98128b9a87f5ea5ddc914e8'
JOB='d85c95e09a53891ed865f377b99f46b4fb8b54002b15417f4f0fbe9afbaae3d5'
MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
GATES=('owca_gate','owpa_gate')
ELIGIBLE='@s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},scores={owz_realm=2,owpa_home=2,owpa_slot1=1,owzp_class=1..5,owzp_lv=6..,owca_death=0},distance=..1.7]'


@dataclass(frozen=True)
class Station:
    anchor: tuple
    floor: str
    roof: tuple
    planned_anchor: str


STATIONS={
    'load':Station((2381,113,227),'tuff_bricks',(119,'andesite'),'prepare'),
    'court':Station((2402,115,219),'polished_tuff',(121,'basalt'),'test'),
    'release':Station((2417,113,227),'stone_bricks',(119,'andesite'),'combine'),
}
# Distinct hitboxes on either side of the same reviewed catwalk board.
# They are not two additional movement stages or actual high-voltage equipment.
PORTS={
    'intake':('load',0,'Inspect Intake','gold',0),
    'ground':('court',1,'Ground Bus','aqua',1),
    'bypass':('court',-1,'Live Bypass','red',None),
    'release':('release',0,'Release Residual Charge','gold',2),
}
HINTS=(
    'Next: Inspect Intake on the tuff-brick deck in Load Bay.',
    'Next: on the raised catwalk in Conductor Court, use the blue Ground Bus. Leave the red Live Bypass alone.',
    'Next: Release Residual Charge at the stone-brick threshold of Runworks Chamber.',
)
SUCCESS=(
    'Intake isolated. The bus still carries residual charge. Next: use the blue Ground Bus on the raised Conductor Court catwalk.',
    'Bus grounded. The discharge interlock is ready. Next: Release Residual Charge at the Runworks Chamber threshold.',
    'Residual charge released. Fulgar inspection complete for you. This does not clear the dungeon. Either dry way out remains open.',
)
COMPLETE='Your Fulgar inspection is already complete for this session. Nothing else was changed.'
WRONG='Live Bypass left untouched. You need the blue Ground Bus beside it. Your inspection progress is unchanged.'


def packed_xyz(p):
    return ' '.join(str(n) for n in p)


def centered(p,dy=0):
    x,y,z=p
    return x+.5,y+dy,z+.5


def offset(key):
    name,shift,*_=PORTS[key]
    x,y,z=STATIONS[name].anchor
    return x+shift,y,z


def transition(step,key):
    """Describe the exact compiled click path; no state changes on rejection."""
    expected=PORTS[key][-1]
    if step==3:return step,COMPLETE
    if step!=expected:
        return step,WRONG if key=='bypass' and step==1 else HINTS[step]
    return step+1,SUCCESS[step]


def verify(mask,job,proof):
    m=bounded_read(mask);j=bounded_read(job);p=bounded_read(proof)
    if tuple(sha256(v).hexdigest() for v in (m,j,p))!=(MASK,JOB,PROOF):
        raise ValueError('Requires the exact reviewed canonical Fulgar mask, sparse job and proof')
    evidence=strict(p)
    if (evidence.get('realm')!='zapdos' or evidence.get('level')!=6 or
        evidence.get('both_alternatives_verified_with_closed_freight') is not True):
        raise ValueError('Fulgar review scope changed')
    code,chunks=parse_job(strict(j),MASK,parse_masks(strict(m)))
    if code!='fulgar_l6' or any(c.realm!='zapdos' for c in chunks):
        raise ValueError('Unexpected canonical geometry ownership')
    blocks={(c.cx*16+x,y,c.cz*16+z):mat.removeprefix('minecraft:')
            for c in chunks for (x,y,z),mat in c.cells.items()}
    witnesses={}
    for name,station in STATIONS.items():
        x,y,z=station.anchor
        if tuple(evidence['anchors'][station.planned_anchor])!=station.anchor:
            raise ValueError(('Updated station anchor is unreviewed',name))
        if blocks.get((x,station.roof[0],z))!=station.roof[1]:
            raise ValueError(('Physical head witness changed',name))
    for key,(name,_,_,_,_) in PORTS.items():
        x,y,z=offset(key)
        f=STATIONS[name].floor
        if blocks.get((x,y-1,z))!=f or any((x,y+i,z) in blocks for i in range(3)):
            raise ValueError(('No unchanged dry support and display clearance here',key))
        witnesses[key]={'feet':[x,y,z],'floor':f}
    guardian=tuple(evidence['anchors']['guardian'])
    if any(offset(key)==guardian for key in PORTS):
        raise ValueError('Guardian position cannot host an inspection station')
    start=tuple(evidence['first_new_foot'])
    retreat=tuple(evidence['anchors']['return'])
    points=[v.anchor for v in STATIONS.values()]
    fwd=independent_walk(blocks,start,retreat,points)
    rev=independent_walk(blocks,retreat,start,points)
    if fwd['shortest_four_neighbour_steps']!=rev['shortest_four_neighbour_steps']:
        raise ValueError('Inspection and reverse path are not reciprocal')
    closed=dict(blocks)
    for z in range(224,231):
        for y in range(113,117):closed[2418,y,z]='stone'
    closedRetreat=independent_walk(closed,retreat,start,points)
    freight_closed=dict(blocks)
    for z in range(226,229):
        for y in range(113,117):freight_closed[2396,y,z]='stone'
    low=(2404,111,235)
    upper=STATIONS['court'].anchor
    transfer=STATIONS['release'].anchor
    freight_alternates=independent_walk(freight_closed,STATIONS['load'].anchor,transfer,[upper,low])

    return {'schema':'origins/private-fulgar-grounding/1','active_by_default':False,'scope':'per_player',
            'pins':{'mask':MASK,'job':JOB,'proof':PROOF},'stations':{k:asdict(v) for k,v in STATIONS.items()},
            'ports':witnesses,'reserved_guardian':guardian,'retreat_inside_steps_normal':rev['shortest_four_neighbour_steps'],
            'retreat_inside_steps_when_encounter_gate_blocked':closedRetreat['shortest_four_neighbour_steps'],
            'both_catwalks_reachable_with_freight_closed':len(freight_alternates['checked_decision_sites'])==2,
            'first_dungeon_foot':start,'retreat_foot':retreat,'changes_world_blocks':False,
            'grants_rewards':False,'runtime_client_verified':False}


def build():
    files={}
    def obj(path,data):files[path]=json.dumps(data,separators=(',',':'))+'\n'
    def fn(name,*lines):files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def call(name):return f'function {NS}:{name}'
    def said(text,color='yellow'):
        return 'tellraw @s '+json.dumps({'text':text,'color':color},separators=(',',':'))
    def claim(port,kind):
        return f'ofrw.{kind}.{port}'
    def require(test):
        return f'execute unless {test} run return 0'
    gate=[require(f'score #armed {q} matches 1') for q in (*GATES,CTL)]
    authority=[require(f'score #armed {q} matches 1') for q in GATES]
    no_players='execute in minecraft:overworld'
    kill=[f'{no_players} run kill @e[type={kind},tag=ofrw.fixture]' for kind in ('text_display','interaction')]
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'Private Fulgar Grounding Inspection (OFF)'}})
    for name in ('load','tick'):obj(f'data/minecraft/tags/function/{name}.json',{'values':[f'{NS}:{name}']})
    fn('load',f'scoreboard objectives add {CTL} dummy',f'scoreboard objectives add {STEP} dummy',call('operator/disarm'))
    fn('operator/arm',*authority,f'scoreboard players set #armed {CTL} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #armed {CTL} 0',f'scoreboard players reset * {STEP}',*kill,'return 1')
    fn('cleanup',*kill)
    dependencies_off=[f'execute unless score #armed {q} matches 1 run return run '+call('operator/disarm')
                      for q in GATES]
    fn('tick',f'execute unless score #armed {CTL} matches 1 run return run '+call('cleanup'),
       *dependencies_off,*(f'{no_players} run '+call('maintain/'+key) for key in PORTS))
    fn('hint',
       *(f'execute if score @s {STEP} matches {i} run return run '+said(msg) for i,msg in enumerate(HINTS)),
       said(COMPLETE,'gray'))
    for key,(name,_,label,color,expected) in PORTS.items():
        station=STATIONS[name]
        ax,ay,az=station.anchor
        x,y,z=offset(key)
        ix,dx=packed_xyz(centered((x,y,z))),packed_xyz(centered((x,y,z),1.5))
        tag,display=claim(key,'port'),claim(key,'label')
        hit=f'@e[type=minecraft:interaction,tag={tag},distance=..0.1]'
        text=f'@e[type=minecraft:text_display,tag={display},distance=..0.1]'
        fn('geometry/'+key,
           require(f'loaded {x} {y} {z}'),
           require(f'block {x} {y-1} {z} minecraft:{station.floor}'),
           *(require(f'block {x} {y+i} {z} minecraft:air') for i in range(3)),
           require(f'block {ax} {station.roof[0]} {az} minecraft:{station.roof[1]}'),'return 1')
        fn('remove/'+key,
           f'kill @e[type=minecraft:interaction,tag={tag},tag=ofrw.fixture]',
           f'kill @e[type=minecraft:text_display,tag={display},tag=ofrw.fixture]')
        text_component=json.dumps({'text':label,'color':color},separators=(',',':'))
        fn('maintain/'+key,
           require(f'loaded {x} {y} {z}'),
           f'execute unless {call("geometry/"+key)} run return run '+call('remove/'+key),
           f'execute positioned {ix} unless entity @a[distance=..24] run return run '+call('remove/'+key),
           f'execute positioned {ix} unless entity {hit} run summon minecraft:interaction ~ ~ ~ {{Tags:["ofrw.fixture","{tag}"],width:0.55f,height:1.35f,response:1b}}',
           f"""execute positioned {dx} unless entity {text} run summon minecraft:text_display ~ ~ ~ {{Tags:["ofrw.fixture","{display}"],billboard:"center",alignment:"center",text:'{text_component}'}}""")
        obj(f'data/{NS}/advancement/{key}.json',
            {'criteria':{'press':{'trigger':'minecraft:player_interacted_with_entity',
             'conditions':{'entity':{'type':'minecraft:interaction','nbt':'{Tags:["ofrw.fixture","'+tag+'"]}'}}}},
             'rewards':{'function':NS+':press/'+key}})
        fn('press/'+key,
           f'advancement revoke @s only {NS}:{key}',*gate,
           'execute at @s unless dimension minecraft:overworld run return 0',require(call('geometry/'+key)),
           f'execute at @s positioned {ix} if entity {hit} if entity {ELIGIBLE} run '+call('event/'+key))
        common=[f'scoreboard players add @s {STEP} 0',
                f'execute if score @s {STEP} matches 3 run return run '+said(COMPLETE,'gray')]
        if expected is None:
            fn('event/'+key,*common,
               f'execute if score @s {STEP} matches 1 run return run '+said(WRONG),call('hint'))
        else:
            fn('event/'+key,*common,
               f'execute unless score @s {STEP} matches {expected} run return run '+call('hint'),
               f'scoreboard players set @s {STEP} {expected+1}',said(SUCCESS[expected],'aqua'))
    return files


def export(mask,job,proof,output):
    audit=verify(mask,job,proof)
    files=build()
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for key,value in sorted(files.items()):
            info=ZipInfo(key,date_time=(2024,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,value)
    return audit


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('mask','job','proof','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(export(a.mask,a.job,a.proof,a.output),indent=2))
