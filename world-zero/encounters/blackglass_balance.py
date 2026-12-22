"""Compile Blackglass Hoist's optional, per-seat counterweight puzzle."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import zlib
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

STARTER=Path(__file__).resolve().with_name('starter')
sys.path.insert(0,str(STARTER))
from build_starter import dry_positions

NS='origins_blackglass_balance'
JOB='f4d457d061970182bdc846b06f7aeb2e22eb7c6814b00c01e4e24ab7b4c2b620'
PROOF='7b070bfac69f031ba27451c3e00e6a31722465d952e7607261e43c4e3b866319'
STANDS={
    'inspect':((-1208,101,2053),'andesite',1,'Inspect the empty basket'),
    'glass':((-1228,96,2022),'polished_tuff',2,'Add a Glass Sliver · 1'),
    'tuff':((-1224,96,2024),'blackstone',3,'Add a Tuff Blank · 2'),
    'clinker':((-1219,96,2026),'polished_tuff',4,'Add a Clinker Sample · 3'),
    'weigh':((-1198,92,1991),'blackstone',5,'Test the counterweight'),
}
MASS={'glass':1,'tuff':2,'clinker':3}
# The shared variant re-uses the existing engineering prop but does
# not replace the historical personal-basket candidate.
BASKET=(-1199,92,1991)
BRAKES={1:((-1197,92,1991),'East brake · basket arm ×2'),
        2:((-1198,92,1992),'South brake · your arm ×2')}
REVIEW_PINS=('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
             '99814268518e53f424ba5233036fdc0445c89c25c75d3f29d9df2ee3f1bbf54b')
NATIVE_PINS=('5cd33d9ba7a44102b01713813029fc20145f9af78ac19ddb11b59c0e5ea184ca',
             'ea20f44d011c42ce1d571f42afae002b6ca8268f955da8f4c3577c6720e71830',
             'f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0')

ROOM=('if score #armed owca_gate matches 1','if score #armed owpa_gate matches 1',
      'if score #armed ocs_ctl matches 1','if score #geometry ocs_ctl matches 1',
      'if score #room_blackglass ocs_ctl matches 1')
SCOPE='@s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s},scores={owz_realm=3,owpa_home=3,owzp_class=1..6,owzp_lv=6..10,owz_entry_safe=..0,ocs_site=6,ocs_stage=1..3,ocs_nonce=1..}]'
FIELDS=('gate','input','nonce','pieces','mass','inspect','hint','done','left','seen')


def outcome(pieces,mass):
    if pieces!=2:return 'incomplete'
    return 'balanced' if mass==4 else 'emptied'


def verify(job,proof):
    raw_j,raw_p=job.read_bytes(),proof.read_bytes()
    if (sha256(raw_j).hexdigest(),sha256(raw_p).hexdigest())!=(JOB,PROOF):
        raise ValueError('Expected exact Blackglass Hoist sparse job and proof')
    j,p=json.loads(raw_j),json.loads(raw_p)
    if (j['job_id']!='blackglass_l6' or j['mask_sha256']!=p['mask_sha256']
            or p['realm']!='moltres' or p['level_candidate']!=6):
        raise ValueError('Blackglass scope changed')
    where={k:row[0] for k,row in STANDS.items()}
    if where['inspect']!=tuple(p['anchors']['prepare']) or where['weigh']!=tuple(p['anchors']['combine']):
        raise ValueError('Puzzle must bind to Anchor Gallery and Hoist Cradle')
    anchors={**where,'entry':tuple(p['anchors']['entry']),'return':tuple(p['anchors']['return'])}
    support=dry_positions(j,anchors)
    if (len(set(anchors.values()))!=len(anchors) or tuple(p['anchors']['guardian']) in anchors.values()
            or any(support[k]!=row[1] for k,row in STANDS.items())):
        raise ValueError('Distinct Blackglass footing or support changed')
    return dict(schema='origins/private-blackglass-balance/1',jobSha256=JOB,proofSha256=PROOF,
                stands=STANDS,entry=anchors['entry'],returnMouth=anchors['return'],
                solutions=[['glass','clinker'],['tuff','tuff']],grounded=True,perSeat=True,
                defaultArmed=False,materialDebits=False,terrainEdits=False,nativeBattle=False,
                nativeClientVerified=False,safeRetreatAlwaysOpen=True)


def verify_shared_native(host,crane):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import floors,distances
    from offline_anvil import parse_chunk
    def local(raw,rx,rz):
        cells={}
        # Load just the documented chamber/samples/return corridor and
        # some surrounding margin, not either whole continental region.
        for cx in range(-79,-70):
            for cz in range(122,132):
                if (cx//32,cz//32)!=(rx,rz):continue
                i=(cx%32+(cz%32)*32)*4
                offset=int.from_bytes(raw[i:i+3],'big')*4096
                if offset==0:continue
                sectors=raw[i+3]
                n=int.from_bytes(raw[offset:offset+4],'big')
                if offset<8192 or offset+sectors*4096>len(raw) or not 2<=n<=sectors*4096-4 or raw[offset+4]!=2:
                    raise ValueError('Invalid exact Anvil room packet')
                z=zlib.decompressobj()
                payload=z.decompress(raw[offset+5:offset+4+n],512000)
                if not z.eof or z.unused_data or z.unconsumed_tail:
                    raise ValueError('Unreviewed local Anvil payload')
                for (x,y,w),material in parse_chunk(payload,cx,cz,persistent_spruce=True).items():
                    if 75<=y<=118:cells[(cx*16+x,y,cz*16+w)]=material.removeprefix('minecraft:')
        return cells
    region='region/r.-3.3.mca';approach='region/r.-3.4.mca'
    native=[]
    for i,archive in enumerate((host,crane)):
        if sha256(archive.read_bytes()).hexdigest()!=REVIEW_PINS[i]:
            raise ValueError('Exact original and Blackglass Crane review required')
        with ZipFile(archive) as z:
            raw=z.read(region)
            if i==0:old=z.read(approach)
            elif approach in z.namelist():raise ValueError('Crane archive extends into the old return')
        if (sha256(raw).hexdigest(),sha256(old).hexdigest())!=(NATIVE_PINS[i],NATIVE_PINS[2]):
            raise ValueError('Unreviewed original/Crane or Blackglass return region')
        native.append(local(raw,-3,3)|local(old,-3,4))
    basis={k:stand for k,(stand,_,_,_) in STANDS.items()}
    target=(-1175,101,2071)
    expected={p:m for p,m,_,_ in STANDS.values()}|{BASKET:'obsidian',**{p:'blackstone' for p,_ in BRAKES.values()}}
    results=[]
    for b in native:
        for (x,y,z),m in expected.items():
            if b.get((x,y-1,z))!=m or any((x,y+h,z) in b for h in range(3)):
                raise ValueError('Original sample, grounded lever or brake clearance changed')
        f=floors(b)
        chain=[basis['inspect'],basis['glass'],basis['tuff'],basis['clinker'],BASKET,
               *(p for p,_ in BRAKES.values()),basis['weigh'],target]
        results.append([[walk[z] for z in chain] for walk in (distances(b,f,a) for a in chain)])
    if results[0]!=results[1]:raise ValueError('Active Crane revision changes an authored trial route')
    return {'poses':{**basis,'basket':BASKET,'eastBrake':BRAKES[1][0],'southBrake':BRAKES[2][0],'return':target},
            'dryReciprocalEdges':results[0],'worldWrites':False,'reward':False,'active':False}


def pack(job,proof,*,shared_native=None):
    evidence=verify(job,proof)
    shared=shared_native is not None
    if shared:evidence['sharedCounterweight']=verify_shared_native(*shared_native)
    return _pack_verified(evidence,shared)

def _pack_verified(evidence,shared):
    # Pure command compilation after an independently verified geometry review.
    files={}
    def js(key,obj):files[key]=json.dumps(obj,separators=(',',':'),ensure_ascii=False)+'\n'
    def fn(name,*lines):files[f'data/{NS}/function/{name}.mcfunction']='\n'.join(lines)+'\n'
    def call(name):return 'function '+NS+':'+name
    def need(pred):return 'execute unless '+pred+' run return 0'
    def tell(msg,color='gold'):
        return 'tellraw @s '+json.dumps({'text':msg,'color':color},ensure_ascii=False,separators=(',',':'))
    def prompt(label,n):
        return 'tellraw @s '+json.dumps([{'text':'Blackglass Hoist · ','color':'gray'},
            {'text':'['+label+']','color':'gold','clickEvent':{'action':'run_command','value':f'/trigger obhb_input set {n}'}},
            {'text':'  [Clear basket]','color':'gray','clickEvent':{'action':'run_command','value':'/trigger obhb_input set 9'}}],
            ensure_ascii=False,separators=(',',':'))

    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Blackglass Hoist counterweight (private OFF)'}})
    js('origins-blackglass-balance.json',evidence)
    for tag in ('load','tick'):
        js(f'data/minecraft/tags/function/{tag}.json',{'values':[NS+':'+tag]})
    fn('load',*(f'scoreboard objectives add obhb_{k} '+('trigger' if k=='input' else
        'minecraft.custom:minecraft.leave_game' if k=='left' else 'dummy') for k in FIELDS),call('operator/disarm'))
    fn('operator/arm',*(need(x[3:]) for x in ROOM),'scoreboard players set #armed obhb_gate 1','return 1')
    fn('operator/disarm','scoreboard players set #armed obhb_gate 0',
       *(f'scoreboard players reset * obhb_{k}' for k in FIELDS if k not in ('gate','left')),'return 1')
    fn('scope',need('score #armed obhb_gate matches 1'),*(need(a[3:]) for a in ROOM),
       need('dimension minecraft:overworld'),need('entity '+SCOPE),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',
       *(need(f'score @s ocs_{a} = @s ocs_{b}') for a,b in
         (('nonce','seen'),('size','bz'),('role','br'),('site','bs'),('group','bg'),('deaths','dm'))),
       need('score @s ocs_exp > #now ocs_clock'),
       call('authority/check'),'return run scoreboard players get #alive ocs_ctl')
    fn('authority/check','function origins_starter:authority/read')
    fn('tick',need('score #armed obhb_gate matches 1'),
       *(f'execute unless {gate[3:]} run return run '+call('operator/disarm') for gate in ROOM),
       'execute as @a[scores={ocs_site=6,ocs_stage=1..3,ocs_nonce=1..}] at @s run '+call('player'),
       'scoreboard players reset @a[scores={obhb_input=..-1}] obhb_input',
       'scoreboard players reset @a[scores={obhb_input=1..}] obhb_input')
    fn('initialize',*(f'scoreboard players set @s obhb_{k} 0' for k in
        ('input','pieces','mass','inspect','hint','done')),
       'scoreboard players operation @s obhb_nonce = @s ocs_nonce',
       'scoreboard players operation @s obhb_seen = @s obhb_left')
    interaction=[];hints=[]
    for key,((x,y,z),floor,number,label) in STANDS.items():
        point=f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.85,nbt={{OnGround:1b}}]'
        footing=(need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} minecraft:{floor}'),
                 *(need(f'block {x} {y+i} {z} minecraft:air') for i in range(2)))
        fn('stance/'+key,need(point),*footing,'return 1')
        hints.append(f'execute if function {NS}:stance/{key} unless score @s obhb_hint matches {number} run '+call('hint/'+key))
        fn('hint/'+key,f'scoreboard players set @s obhb_hint {number}',prompt(label,number))
        interaction.append(f'execute if score @s obhb_input matches {number} run return run '+call('use/'+key))
        guard=[need(f'function {NS}:stance/{key}')]
        if key=='inspect':
            body=['scoreboard players set @s obhb_inspect 1',
                  tell('The hoist needs two samples totaling 4. In Counterweight: Glass west (-1228,96,2022); Tuff at the dark center (-1224,96,2024); Clinker east (-1219,96,2026). Then return to the Hoist Cradle (-1198,92,1991).')]
        else:
            guard.append('execute unless score @s obhb_inspect matches 1 run return run '+tell('Inspect the basket at Anchor Gallery first.'))
            guard.append('execute if score @s obhb_done = @s ocs_nonce run return run '+tell('This seat has already calibrated the hoist.'))
            if key in MASS:
                body=['execute if score @s obhb_pieces matches 2.. run return run '+tell('Basket full: test it at Hoist Cradle or clear it.'),
                      'scoreboard players add @s obhb_pieces 1',f'scoreboard players add @s obhb_mass {MASS[key]}',
                      'tellraw @s '+json.dumps([{'text':'Basket: '},{'score':{'name':'@s','objective':'obhb_pieces'}},
                         {'text':'/2 pieces · mass '},{'score':{'name':'@s','objective':'obhb_mass'}},
                         {'text':'/4. Continue to Hoist Cradle to test it once full.'}],separators=(',',':'))]
            else:
                body=['execute unless score @s obhb_pieces matches 2 run return run '+tell('The cradle needs exactly two samples.'),
                      'execute unless score @s obhb_mass matches 4 run return run '+call('imbalanced'),
                      'scoreboard players operation @s obhb_done = @s ocs_nonce',call('basket/clear'),
                      tell('Hoist calibrated for this seat. Confirm the room control here. The guardian has not been defeated.','green')]
        if shared:
            if key=='weigh':
                guard=['execute if score @s ocs_size matches 2 run return run '+call('shared/weigh'),*guard]
            if key=='inspect':
                body.append('execute if score @s ocs_size matches 2 run '+tell(
                    'Paired lever: carry one sample each. Role 1 holds the obsidian basket; role 2 tests at the East or South blackstone brake. East doubles the basket arm; South doubles the brake arm.'))
            if key in MASS:
                body=['execute if score @s ocs_size matches 2 if score @s obhb_pieces matches 1.. run return run '+
                      tell('Shared lever: one sample per person. Your partner must carry the other sample.'),*body]
        fn('use/'+key,*guard,*body,'return 1')
    if shared:
        def foot(p,m):
            x,y,z=p
            return (need(f'entity @s[x={x+.5},y={y},z={z+.5},distance=..0.49,nbt={{OnGround:1b}}]'),
                    need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} minecraft:{m}'),
                    *(need(f'block {x} {y+i} {z} minecraft:air') for i in range(3)))
        fn('shared/basket',*foot(BASKET,'obsidian'),'return 1')
        for n,(p,label) in BRAKES.items():
            fn(f'shared/stance/{n}',*foot(p,'blackstone'),'return 1')
            hints.append(f'execute if score @s ocs_size matches 2 if score @s ocs_role matches 2 '
                         f'if function {NS}:shared/stance/{n} unless score @s obhb_hint matches {8+n} run '+call(f'shared/hint/{n}'))
            fn(f'shared/hint/{n}',f'scoreboard players set @s obhb_hint {8+n}',prompt(label,5))
        fn('shared/weigh',need('score @s ocs_role matches 2'),need('score @s ocs_stage matches 3'),
           need('score @s obhb_seen = @s obhb_left'),need('score @s obhb_nonce = @s ocs_nonce'),
           'execute if score @s obhb_done = @s ocs_nonce run return 0',
           'execute unless score @s obhb_pieces matches 1 run return run '+tell('Bring your one sample to the blackstone brake.'),
           need('score @s obhb_mass matches 1..3'),
           *(f'execute if function {NS}:shared/stance/{n} run return run '+call(f'shared/test/{n}') for n in BRAKES),
           tell('Use the east or south blackstone brake, not the middle solo cradle.','yellow'))
        for n in BRAKES:
            fn(f'shared/test/{n}',
               'tag @a[tag=obhb_brake] remove obhb_brake','tag @a[tag=obhb_basket] remove obhb_basket',
               'tag @s add obhb_brake','scoreboard players set #count obhb_gate 0',
               f'execute positioned {BASKET[0]+.5} {BASKET[1]} {BASKET[2]+.5} as @a[distance=..0.49,scores={{ocs_size=2,ocs_role=1,ocs_stage=3}}] '
               f'at @s if function {NS}:scope if function {NS}:shared/basket if score @s obhb_nonce = @s ocs_nonce '
               'if score @s obhb_seen = @s obhb_left if score @s obhb_pieces matches 1 if score @s obhb_mass matches 1..3 '
               'unless score @s obhb_done = @s ocs_nonce if score @s ocs_nonce = @a[tag=obhb_brake,limit=1] ocs_nonce '
               f'if score @s ocs_group = @a[tag=obhb_brake,limit=1] ocs_group run {call("shared/mark")}',
               'execute if score #count obhb_gate matches 1 run '+call(f'shared/compare/{n}'),
               'execute unless score #count obhb_gate matches 1 run '+
               tell('The original basket operator must bring one sample and stand on the obsidian pad.','yellow'),
               'tag @a[tag=obhb_brake] remove obhb_brake','tag @a[tag=obhb_basket] remove obhb_basket')
            # Duplicate lever-arm torque using integer addition, without
            # expanding the player's mass or inventory representation.
            fn(f'shared/compare/{n}',
               'scoreboard players operation #left obhb_gate = @a[tag=obhb_basket,limit=1] obhb_mass',
               'scoreboard players operation #right obhb_gate = @s obhb_mass',
               ('scoreboard players operation #left obhb_gate += @a[tag=obhb_basket,limit=1] obhb_mass' if n==1 else
                'scoreboard players operation #right obhb_gate += @s obhb_mass'),
               'execute if score #left obhb_gate = #right obhb_gate run return run '+call('shared/accept'),
               call('shared/reset'))
        fn('shared/mark','tag @s add obhb_basket','scoreboard players add #count obhb_gate 1')
        fn('shared/reset','execute as @a[tag=obhb_basket,limit=1] run '+call('basket/clear'),call('basket/clear'),
           tell('Unequal lever moments. Both sample baskets were cleared; choose new samples. The brake and paths stay safe.','yellow'))
        fn('shared/accept','execute as @a[tag=obhb_basket,limit=1] run '+call('shared/credit'),call('shared/credit'))
        fn('shared/credit','scoreboard players operation @s obhb_done = @s ocs_nonce',call('basket/clear'),
           tell('Both brake arms balanced. Return to the normal Hoist Cradle survey prompt. No guardian clear.','green'))
    fn('basket/clear','scoreboard players set @s obhb_pieces 0','scoreboard players set @s obhb_mass 0','return 1')
    fn('imbalanced',call('basket/clear'),tell('The basket was not balanced and is empty again. Return to Counterweight and try a new pair.','yellow'),'return 0')
    fn('request','execute if score @s obhb_input matches 9 run return run '+call('basket/clear'),*interaction,'return 0')
    fn('player',need('function '+NS+':scope'),'scoreboard players add @s obhb_left 0',
       'execute unless score @s obhb_nonce = @s ocs_nonce run '+call('initialize'),
       'execute unless score @s obhb_seen = @s obhb_left run '+call('initialize'),
       *hints,'execute if score @s obhb_input matches 1..9 run '+call('request'),
       'scoreboard players set @s obhb_input 0','scoreboard players enable @s obhb_input')
    return files


def write(job,proof,out,*,shared_native=None):
    entries=pack(job,proof,shared_native=shared_native)
    with ZipFile(out,'x') as z:
        for key,body in sorted(entries.items()):
            z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),body,ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for arg in ('job','proof','out'):p.add_argument(arg,type=Path)
    p.add_argument('--shared-host',type=Path);p.add_argument('--shared-crane',type=Path)
    a=p.parse_args()
    if bool(a.shared_host)!=bool(a.shared_crane):p.error('both exact native sources required for shared lever')
    write(a.job,a.proof,a.out,shared_native=(a.shared_host,a.shared_crane) if a.shared_host else None)
