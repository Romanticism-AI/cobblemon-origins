"""Separate privately armed Stormlee Herbalist qualification, never a harvest provider."""
from argparse import ArgumentParser
from dataclasses import dataclass,replace
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from canonical_arrival import inputs
from canonical_stormfern import TOOL as ORIGINAL_TOOL,wrap
from gustbreak_private_habitats import read_region
from slagveil_private_habitat import pin
from wildlife_bridge import export

NS='origins_stormlee_herbalist_tier2'
CMD=423274
NAME='Rootweave Shears'
TRIGGER='owhb_qualify'
RANK='owhb_rank'
BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
REGION='region/r.1.0.mca'
SHA='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
STORMLEE=(672,79,290)
REQUIRES=(('#armed','owca_gate'),('#armed','owpa_gate'),('#armed','owxt_gate'),
          ('#zapdos','owxw_gate'),('#zapdos','owrp_gate'),('#armed','owxsf_gate'))
ACTOR=('entity @s[type=minecraft:player,gamemode=adventure,tag=owxt.issued,tag=owrh.issued2,'
       'nbt={OnGround:1b,DeathTime:0s},scores={owz_realm=2,owz_entry_safe=..0,owrh_id=1..,'
       'owrh_rank=1..,owrh_uses2=0..12,owxw_r2=4,owrp_2_art=3..}]')
TRANSIENT=('owhb_seen','owhb_session',TRIGGER)
PROVENANCE='origins_herbalist_tier2'
STORE=NS+':local'

@dataclass(frozen=True)
class Transaction:
    armed: bool=True
    eligible: bool=True
    fresh: bool=True
    identity: int=1
    stamped_identity: int=1
    existing: int=0
    paid_service: bool=True
    artisan_crafts: int=3
    original_shears: bool=True
    offhand_grade: int=2
    offhand_count: int=1
    reserve_q1: int=1
    wear: int=6
    already_has_trial_tool: bool=False
    inline_swap_ok: bool=True
    tool_owner_after: int=0


def paper_transaction(s):
    """Reference for the single synchronous swap; no delayed grant or recovery."""
    if (not (s.armed and s.eligible and s.fresh and s.paid_service and s.original_shears and s.inline_swap_ok)
            or s.identity<=0 or s.identity!=s.stamped_identity or s.existing!=0 or s.artisan_crafts<3
            or s.offhand_grade!=2 or s.offhand_count!=1 or s.reserve_q1<1 or not 0<=s.wear<=12
            or s.already_has_trial_tool):
        return s
    return replace(s,existing=2,offhand_grade=0,offhand_count=0,tool_owner_after=s.identity)


def survey(archive,canonical):
    pin(archive,BASE)
    c=inputs(canonical/'landmarks',canonical/'neutral')[0]['zapdos']
    if c['code']!=2 or tuple(c['anchor'])!=STORMLEE or len(c['pad'])!=9:
        raise ValueError('Only the existing approved Stormlee workshop can issue')
    with ZipFile(archive) as z:
        raw=z.read('ORIGINS-Private-Rehearsal/'+REGION)
        if sha256(raw).hexdigest()!=SHA:raise ValueError('Wrong original Stormlee territory')
        # Bind the actual canonical proof chain, not convenient lookalike recipe or material tags.
        parts=z.read('ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Workshops-OFF.zip')
        if sha256(parts).hexdigest()!='aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562':
            raise ValueError('Wrong exact workshop reserve logic')
    b=read_region(raw,1,0)
    for x,y,z,m in c['pad']:
        if b.get((x,y,z))!=m.removeprefix('minecraft:') or any((x,y+i,z) in b for i in (1,2,3)):
            raise ValueError('Exact dry legal bench pad differs')
    return dict(archive=BASE,region=SHA,court=STORMLEE,benchPins=c['pad'],issuedCMD=CMD,
                startsOff=True,itemModelOverridesAdded=False,toolUsableByCanonicalTier1=False,
                inventoryPayment='one genuine crafted Stormfern Wrap Q2, singleton offhand',
                preservedReserve='at least one authentic Stormfern Wrap Q1, both canonical shears and wear unchanged',
                earnedMinimum=['paid first Stormfern service','three existing Artisan craft completions'],
                qualificationLedger=RANK,canonicalHerbalistRankModified=False,
                noHarvestProvider=True,noRefillOrReplacement=True,liveTested=False)


# Current baseline region archive; optional terrain is a separate review.
CURRENT_GEOMETRY='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'


def survey_current(geometry, canonical, workshops):
    """Bind the default current Workshop and dry bench to the exact reviewed terrain."""
    from canonical_workshops import build as workshop_build, write as workshop_write, recipes
    pin(geometry,CURRENT_GEOMETRY)
    realms, archive=inputs(canonical/'landmarks',canonical/'neutral')
    c=realms['zapdos']
    if c['code']!=2 or tuple(c['anchor'])!=STORMLEE or len(c['pad'])!=9:
        raise ValueError('Only the existing exact Stormlee workshop can issue')
    reconstructed=BytesIO()
    workshop_write(reconstructed,realms,workshop_build(json.loads(recipes.BASE.read_text()),realms))
    expected=reconstructed.getvalue()
    if workshops.stat().st_size!=len(expected) or workshops.read_bytes()!=expected:
        raise ValueError('Wrong current stock Workshop bytes; optional variants are separate')
    with ZipFile(geometry) as z:
        raw=z.read(REGION)
    b=read_region(raw,1,0)
    for x,y,z,m in c['pad']:
        if b.get((x,y,z))!=m.removeprefix('minecraft:') or any((x,y+i,z) in b for i in (1,2,3)):
            raise ValueError('Exact dry legal current bench pad differs')
    return dict(source='current_canonical_baseline',geometry=CURRENT_GEOMETRY,region=sha256(raw).hexdigest(),
                arrivalGeometry=archive,workshops=sha256(expected).hexdigest(),court=STORMLEE,
                benchPins=c['pad'],issuedCMD=CMD,startsOff=True,noHarvestProvider=True,
                requiresSeparateRootweaveBankVariant=True,liveTested=False)


def build(proof):
    f={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'Stormlee Tier II Herbalist qualification (OFF)'}}),
       'origins-stormlee-herbalist-tier2.json':json.dumps(proof,sort_keys=True)}
    def put(k,*rows):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(rows)+'\n'
    def call(k):return f'function {NS}:{k}'
    def req(s):return f'execute unless {s} run return 0'
    def say(s):return 'tellraw @s '+json.dumps({'text':s})
    def set_(k,n,target='@s'):return f'scoreboard players set {target} {k} {n}'
    def dim():return 'dimension minecraft:overworld'
    gate='score #armed owhb_gate matches 1'
    prerequisites=tuple(req(f'score {a} {b} matches 1') for a,b in REQUIRES)
    near='entity @s[x=672.5,y=79,z=290.5,distance=..0.75]'
    wipes=tuple(f'scoreboard players reset * {o}' for o in TRANSIENT)
    for k in ('load','tick'):f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[f'{NS}:{k}']})
    put('load',*(f'scoreboard objectives add {n} {t}' for n,t in (
        ('owhb_gate','dummy'),(TRIGGER,'trigger'),(RANK,'dummy'),('owhb_owner','dummy'),
        ('owhb_seen','dummy'),('owhb_session','dummy'),('owhb_delta','dummy'),('owhb_logout','minecraft.custom:minecraft.leave_game'),
        ('owhb_audit','dummy'),('owhb_stock','dummy'),('owhb_result','dummy'))),call('operator/disarm'))
    put('operator/disarm',set_('owhb_gate',0,'#armed'),*wipes,
        f'data remove storage {STORE} claim','return 1')
    put('operator/arm',req(dim()),*prerequisites,req(call('court')),
        f'execute if {gate} run return 0',*wipes,set_('owhb_gate',1,'#armed'),'return 1')
    court=[]
    for x,y,z,m in proof['benchPins']:
        court.extend((req(f'loaded {x} {y} {z}'),req(f'block {x} {y} {z} {m}'),
                      *(req(f'block {x} {y+i} {z} minecraft:air') for i in (1,2,3))))
    put('court',req(dim()),*court,'return 1')
    put('access',req(dim()),req(gate),*prerequisites,req(ACTOR),req(near),req(call('court')),'return 1')
    put('eligible',req(call('access')),*(f'execute if score @s {k} matches {n} run return 0' for k in (RANK,'owhb_owner') for n in ('1..','..-1')),'return 1')
    put('tick',req(gate),
        *(f'execute unless score {a} {b} matches 1 run return run {call("operator/disarm")}' for a,b in REQUIRES),
        'execute store result score #now owhb_seen run time query gametime',
        f'execute as @a at @s if function {NS}:eligible run {call("player")}',
        *(f'scoreboard players reset @a[scores={{{TRIGGER}={r}}}] {TRIGGER}' for r in ('1..','..-1')))
    put('fresh',req('score @s owhb_seen matches 0..'),
        'scoreboard players operation @s owhb_delta = #now owhb_seen',
        'scoreboard players operation @s owhb_delta -= @s owhb_seen',
        req('score @s owhb_delta matches 1..2'),req('score @s owhb_session = @s owhb_audit'),'return 1')
    put('session/read',set_('owhb_audit',0),
        'execute if score @s owhb_logout matches 0.. run scoreboard players operation @s owhb_audit = @s owhb_logout','return 1')
    put('player',req(call('eligible')),call('session/read'),
        f'execute if score @s {TRIGGER} matches 1 if function {NS}:fresh run {call("pay")}',
        req(call('eligible')),
        'scoreboard players operation @s owhb_seen = #now owhb_seen',
        'scoreboard players operation @s owhb_session = @s owhb_audit',
        f'scoreboard players enable @s {TRIGGER}',
        'title @s actionbar '+json.dumps({'text':'Tier II Herbalist | One Q2 Wrap offhand; keep a Q1 repair reserve. /trigger '+TRIGGER}),
        'return 1')
    typed=f'minecraft:shears[custom_model_data={CMD},custom_data~{{{PROVENANCE}:{{realm:2,tier:2,issued:1b}}}}]'
    def fail(when,msg):
        return f'execute unless {when} run return run {call("refuse/"+msg)}'
    for key,text in (("original","Hold your issued Stormkeeper Shears."),("grade","Offer a genuine Stormfern Wrap Q2."),
                     ("singleton","Split the offhand wrap to exactly one."),("reserve","Keep an authentic Q1 Wrap as your repair reserve.")):
        put('refuse/'+key,say(text),'return 0')
    put('stock',
        fail(f'items entity @s weapon.mainhand {ORIGINAL_TOOL}','original'),
        fail(f'items entity @s weapon.offhand {wrap(2)}','grade'),
        fail('data entity @s Inventory[{Slot:-106b,id:"minecraft:paper",count:1}]','singleton'),
        set_('owhb_stock',0),
        f'execute store result score @s owhb_stock run clear @s {wrap(1)} 0',
        fail('score @s owhb_stock matches 1..','reserve'),
        set_('owhb_stock',0),f'execute store result score @s owhb_stock run clear @s {typed} 0',
        req('score @s owhb_stock matches 0'),'return 1')
    # Fresh ownership is fetched inside the same call; it is not a player-supplied NBT or second request.
    put('pay',req(call('eligible')),req(call('fresh')),req(f'score @s {TRIGGER} matches 1'),
        req(call('stock')),f'data remove storage {STORE} claim',
        f'execute store result storage {STORE} claim.owner int 1 run scoreboard players get @s owrh_id',
        f'function {NS}:commit with storage {STORE} claim',
        f'data remove storage {STORE} claim','return 1')
    tag='{"text":"Rootweave Shears · Tier II","italic":false}'
    spec=f'minecraft:shears[custom_model_data={CMD},custom_data={{{PROVENANCE}:{{realm:2,tier:2,issued:1b,owner:$(owner)}}}},custom_name=\'{tag}\',unbreakable={{}}]'
    put('commit',req(call('eligible')),req(call('fresh')),req(f'score @s {TRIGGER} matches 1'),
        '$'+req('score @s owrh_id matches $(owner)'),req(call('stock')),set_('owhb_result',0),
        '$'+f'execute store success score @s owhb_result run item replace entity @s weapon.offhand with {spec} 1',
        req('score @s owhb_result matches 1'),
        'scoreboard players operation @s owhb_owner = @s owrh_id',set_(RANK,2),
        f'scoreboard players reset @s {TRIGGER}',say('Tier II Herbalist recorded. The Q2 Wrap paid for your bound Rootweave Shears. Your original shears and wear did not change.'),'return 1')
    # Portable future resource guard only; this observes the existing admitted profile and held serial,
    # and knows nothing about pools, rewards, tier-I stock or the dry work face.
    put('held_tier2',req(dim()),req(gate),*prerequisites,req(ACTOR),
        req(f'score @s {RANK} matches 2'),req('score @s owrh_uses2 matches 1..12'),req('score @s owhb_owner = @s owrh_id'),
        f'data remove storage {STORE} claim',
        f'execute store result storage {STORE} claim.owner int 1 run scoreboard players get @s owrh_id',
        f'execute store result score @s owhb_result run function {NS}:held/ticket with storage {STORE} claim',
        f'data remove storage {STORE} claim',
        'return run scoreboard players get @s owhb_result')
    put('held/ticket','$'+req('score @s owrh_id matches $(owner)'),
        '$'+req(f'items entity @s weapon.mainhand minecraft:shears[custom_model_data={CMD},custom_data~{{{PROVENANCE}:{{realm:2,tier:2,issued:1b,owner:$(owner)}}}}]'),'return 1')
    return f


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for n in ('canonical','out'):a.add_argument('--'+n,type=Path,required=True)
    source=a.add_mutually_exclusive_group(required=True)
    source.add_argument('--archive',type=Path)
    source.add_argument('--current-geometry',type=Path)
    a.add_argument('--current-workshops',type=Path)
    a.add_argument('--private-off',action='store_true',required=True)
    v=a.parse_args()
    if v.out.exists() or not v.out.name.endswith('-OFF.zip'):a.error('Expected a fresh OFF filename')
    if bool(v.current_geometry)!=bool(v.current_workshops):
        a.error('Current qualification requires current geometry and exact stock workshops')
    proof=survey(v.archive,v.canonical) if v.archive else survey_current(v.current_geometry,v.canonical,v.current_workshops)
    export(build(proof),v.out)
