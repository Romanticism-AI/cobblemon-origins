"""Compile Blackglass Hoist's optional, per-seat counterweight puzzle."""
from argparse import ArgumentParser
from hashlib import sha256
import json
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


def pack(job,proof):
    evidence=verify(job,proof)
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
        fn('use/'+key,*guard,*body,'return 1')
    fn('basket/clear','scoreboard players set @s obhb_pieces 0','scoreboard players set @s obhb_mass 0','return 1')
    fn('imbalanced',call('basket/clear'),tell('The basket was not balanced and is empty again. Return to Counterweight and try a new pair.','yellow'),'return 0')
    fn('request','execute if score @s obhb_input matches 9 run return run '+call('basket/clear'),*interaction,'return 0')
    fn('player',need('function '+NS+':scope'),'scoreboard players add @s obhb_left 0',
       'execute unless score @s obhb_nonce = @s ocs_nonce run '+call('initialize'),
       'execute unless score @s obhb_seen = @s obhb_left run '+call('initialize'),
       *hints,'execute if score @s obhb_input matches 1..9 run '+call('request'),
       'scoreboard players set @s obhb_input 0','scoreboard players enable @s obhb_input')
    return files


def write(job,proof,out):
    entries=pack(job,proof)
    with ZipFile(out,'x') as z:
        for key,body in sorted(entries.items()):
            z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),body,ZIP_DEFLATED,compresslevel=9)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for arg in ('job','proof','out'):p.add_argument(arg,type=Path)
    a=p.parse_args()
    write(a.job,a.proof,a.out)
