"""Build/stage a separate, exact private Legacy Guardian selection trial. Never boots a server."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

BASE = 'd209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296'
CLASS = '3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5'
GUARD_LINK = '4fc2280df88eea19da4e0fb7d918b4c48b32229b7f3012254bfee7e0bc2fc3a4'
DIR = 'ORIGINS-Private-Rehearsal/datapacks'
CLASS_PATH = DIR+'/ORIGINS-Canonical-Class-OFF.zip'
OUT = 'ORIGINS-Private-Legacy-Guardian-OFF.zip'
LINK = 'ORIGINS-Private-Guard-Link-OFF.zip'
NS = 'origins_private_guardian_selection'
LEASE = 'score #scope owgs_gate matches 84196'
ARMED = 'score #armed owgs_gate matches 1'
BASE_SCOPE = (
    'score #armed owca_gate matches 1',
    'score #armed owpa_gate matches 1',
    'dimension minecraft:overworld',
    'entity @s[type=minecraft:player,gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},'
    'scores={owz_realm=1,owz_entry_safe=0},x=-1175.5,y=116,z=-501.5,distance=..2]',
    'function origins_canonical_class:court',
    'function origins_canonical_arrival:pad/articuno',
)
PROFILE = ('owzp_class','owpa_home','owpa_slot1','owzc_class','owzp_lv','owzp_xp','owzp_pt',
           'owzp_t2','owzp_t4','owzp_t7','owzp_t10')
def digest(payload):
    return sha256(payload).hexdigest()

def pinned(path, expected):
    payload=path.read_bytes()
    if digest(payload)!=expected:
        raise ValueError('outside the exact private fixture scope: '+path.name)
    return payload

def build(raw):
    if digest(raw)!=BASE:
        raise ValueError('outside the exact private fixture scope')
    with ZipFile(BytesIO(raw)) as archive:
        original=archive.read(CLASS_PATH)
    if digest(original)!=CLASS:
        raise ValueError('unexpected canonical class pack')
    with ZipFile(BytesIO(original)) as pack:
        source=pack.read('data/origins_canonical_class/function/adopt/1.mcfunction').decode().splitlines()
    # Mirror canonical fresh profile checks and exactly the normal starter initialization.
    # Only the request issuer, selected role ID and status text differ.
    rewrites={
      'execute unless score @s owpa_request matches 1 run return 0':
          'execute unless score @s owgs_select matches 6 run return 0',
      'scoreboard players set @s owpa_request 0':'scoreboard players set @s owgs_select 0',
      'scoreboard players set @s owzp_class 1':'scoreboard players set @s owzp_class 6',
      next(v for v in source if v.startswith('tellraw @s {"text":"Class chosen: Warrior.')):
          'tellraw @s {"text":"Private Legacy Guardian trial accepted. Level 1; no earned XP or talent granted.","color":"green"}',
    }
    if not all(source.count(old)==1 for old in rewrites):
        raise ValueError('review exact canonical class transaction')
    files={}
    def fn(name,*commands):
        files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(commands)+'\n'
    def js(name,value):
        files[name]=json.dumps(value,sort_keys=True)+'\n'
    def call(name): return f'function {NS}:{name}'
    def need(condition): return 'execute unless '+condition+' run return 0'

    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Exact private six-class Stillwing trial (OFF)'}})
    js('origins-private-guardian-scope.json',{'exact_base_sha256':BASE,'exact_class_zip_sha256':CLASS,
        'canonical_choices_unchanged':5,'optional_total_choices':6,'extra_choice':'Legacy Guardian',
        'default_off':True,'production_allowed':False,'legacy_only_realm':1,
        'ordinary_level':1,'new_xp':0,'new_points':0,'native_played':False})
    for hook in ('load','tick'):
        js(f'data/minecraft/tags/function/{hook}.json',{'replace':False,'values':[NS+':'+hook]})
    blank=('scoreboard players set #scope owgs_gate 0','scoreboard players set #armed owgs_gate 0',
           'scoreboard players reset * owgs_select')
    fn('load','scoreboard objectives add owgs_gate dummy','scoreboard objectives add owgs_select trigger',*blank)
    fn('operator/arm',need(LEASE),*(need(c) for c in BASE_SCOPE),
       'scoreboard players reset * owgs_select','scoreboard players set #armed owgs_gate 1','return 1')
    fn('operator/disarm',*blank,'return 1')
    fn('fresh',*(f'execute if score @s {field} matches ..-1 run return 0' for field in PROFILE),
       *(f'execute if score @s {field} matches 1.. run return 0' for field in PROFILE),'return 1')
    fn('scope',need(LEASE),need(ARMED),*(need(c) for c in BASE_SCOPE),need(call('fresh')),'return 1')
    fn('tick',need(ARMED),
       *(f'execute unless {c} run return run '+call('operator/disarm') for c in (LEASE,*BASE_SCOPE[:2])),
       f'execute as @a at @s unless {call("scope")} run scoreboard players reset @s owgs_select',
       f'execute as @a at @s if {call("scope")} run {call("player")}')
    fn('player',need(call('scope')),
       f'execute if score @s owgs_select matches 6 run {call("adopt")}',
       'scoreboard players reset @s owgs_select',
       f'execute if {call("scope")} run scoreboard players enable @s owgs_select')
    fn('adopt',need(call('scope')),*(rewrites.get(line,line) for line in source))
    return files

def pack_bytes(raw):
    out=BytesIO()
    with ZipFile(out,'w') as archive:
        for name,content in sorted(build(raw).items()):
            archive.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

def stage(source,out,server_jar,link=None):
    if not out.name.startswith('origins-guardian-six-private-') or out.exists():
        raise ValueError('fresh named private scope required')
    raw=pinned(source,BASE)
    candidate=pack_bytes(raw)
    link_data=pinned(link,GUARD_LINK) if link else None
    prep=Path(__file__).resolve().parents[1]/'qa/gameplay/prepare.py'
    subprocess.run([sys.executable,prep,source,out,'--server-jar',server_jar],check=True)
    try:
        packdir=out/DIR
        with ZipFile(BytesIO(raw)) as archive:
            expected={Path(n).name for n in archive.namelist() if n.startswith(DIR+'/') and n.endswith('.zip')}
        expected.remove("ORIGINS-Field-Signs-OFF.zip")  # standard Vanilla-only dry preparation
        if ((out/"source.sha256").read_text().strip()!=BASE or
            {p.name for p in packdir.iterdir()}!=expected or
            digest((out/CLASS_PATH).read_bytes())!=CLASS):
            raise ValueError('unexpected staged optional pack or changed baseline class')
        outputs=[(OUT,candidate)]+([(LINK,link_data)] if link_data else [])
        for name,data in outputs:
            with (packdir/name).open('xb') as stream: stream.write(data)
        (out/'Private-Legacy-Guardian-Dry.json').write_text(json.dumps({
            'exact_base_sha256':BASE,'base_class_sha256':CLASS,'selection_sha256':digest(candidate),
            'guard_link_sha256':GUARD_LINK if link_data else None,'pack_count':len(expected)+(2 if link_data else 1),
            'game_started':False,'eula_written':False,'load_default_off':True,
        },indent=2,sort_keys=True)+'\n')
    except BaseException:
        shutil.rmtree(out)
        raise

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('fixture',type=Path)
    target=cli.add_mutually_exclusive_group(required=True)
    target.add_argument('--out',type=Path)
    target.add_argument('--dry-stage',type=Path)
    cli.add_argument('--server-jar',type=Path)
    cli.add_argument('--guard-link',type=Path)
    a=cli.parse_args()
    if a.out:
        if a.server_jar or a.guard_link: cli.error('only dry stage may attach scope inputs')
        payload=pack_bytes(pinned(a.fixture,BASE))
        with a.out.open('xb') as out: out.write(payload)
    else:
        if not a.server_jar: cli.error('dry stage requires pinned official server JAR')
        stage(a.fixture,a.dry_stage,a.server_jar,a.guard_link)
