"""Ashen Crown Pledges, a separate OFF physical survey and mnemonic logic trial."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo

NS='origins_ashen_vows'
PADS={
 'register':((132,162,2128),'polished_andesite','Crown Survey · first inscription'),
 'vault':((160,164,2143),'tuff_bricks','Feather Vault · second inscription'),
 'stone':((192,161,2140),'smooth_basalt','Stone Standard'),
 'feather':((192,161,2144),'smooth_basalt','Feather Standard'),
 'ember':((194,161,2143),'smooth_basalt','Ember Standard'),
}
PLAZA=(195,161,2141)
RETURN=(105,165,2160)
DAIS=(204,162,2147)
CHAMPION=(198,161,2140)
HOST=('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
      '8ff2b133cddda3ec0241ea38c271b75afc7320c0c41ea5baa17d98dddf851126')
APSE=('eb7c7ef9946f74050d54ecdc0c4c91843fda706a595daa71dddf0ed29c9e52c9',
      '8d50f9f36d6c3b4c395242a2378efc89658ef416e02fa77914949cc2fbe81812')
PROOF='14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca'
ACT={'register':((1,'Read Shelter Fragment'),(2,'Read Homeward Fragment')),
     'vault':((3,'Read the Feather Vault Inscription'),),
     'stone':((4,'Invoke Stone'),),'feather':((5,'Invoke Feather'),),'ember':((6,'Invoke Ember'),)}
CLUES={
  1:('Shelter Fragment: Stone goes first. The Feather Vault tells which vow follows.',
     'Shelter inscription: Feather precedes Ember.'),
  2:('Homeward Fragment: Ember goes first. The Feather Vault tells which vow follows.',
     'Homeward inscription: Stone precedes Feather.'),
}
SYMBOLS=('stone','feather','ember')
FOOT='gamemode=adventure,nbt={OnGround:1b,DeathTime:0s}'
S='ocs_site=9,ocs_stage=1..3,ocs_level=10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..6,owzp_lv=10,owz_entry_safe=0,owca_death=0'
PAIR=(('ocs_nonce','ocs_seen'),('ocs_group','ocs_bg'),('ocs_size','ocs_bz'),('ocs_role','ocs_br'),
      ('ocs_site','ocs_bs'),('owz_realm','ocs_bw'),('ocs_deaths','ocs_dm'))


def correct(route):
    first,before,after={1:('stone','feather','ember'),2:('ember','stone','feather')}[route]
    (solution,)=tuple(seq for seq in permutations(SYMBOLS) if seq[0]==first and seq.index(before)<seq.index(after))
    return solution


def require(ok,msg):
    if not ok:raise ValueError(msg)


def geometry(b):
    for (x,y,z),mat,_ in PADS.values():
        require(b.get((x,y-1,z))==mat and all((x,y+i,z) not in b for i in range(3)),'Pledge dry floor changed')
    require(b.get(DAIS)=='calcite','Original empty calcite marker changed')


def audit(host,apse,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,distances
    raw=proof.read_bytes();require(sha256(raw).hexdigest()==PROOF,'Exact Ashen Crown proof required')
    p=json.loads(raw)
    require(tuple(p['anchors']['prepare'])==PADS['register'][0] and tuple(p['anchors']['test'])==PADS['vault'][0]
        and tuple(p['anchors']['combine'])==PLAZA and tuple(p['anchors']['guardian'])==CHAMPION
        and tuple(p['anchors']['return'])==RETURN and tuple(p['empty_dais']['base_at'])==(204,161,2147),
        'Prior room or dais proof changed')
    paths=[]
    for path,(pin,reg) in ((host,HOST),(apse,APSE)):
        require(sha256(path.read_bytes()).hexdigest()==pin,'Exact Ashen Crown archive required')
        with ZipFile(path) as z:r=z.read('region/r.0.4.mca')
        require(sha256(r).hexdigest()==reg,'Exact native Ashen region changed')
        b=read(r,(0,4))[1];geometry(b);f=floors(b)
        d={k:distances(b,f,v[0]) for k,v in PADS.items()}
        t=tuple(tuple(d[k][v[0]] for v in PADS.values())+(d[k][PLAZA],d[k][RETURN]) for k in PADS)
        require(t==((0,43,74,76,77,76,59),(43,0,35,37,38,37,90),(74,35,0,4,5,4,121),
                    (76,37,4,0,3,6,123),(77,38,5,3,0,3,124)),'Signed passage or independent return changed')
        solutions={surface for surface in PADS if PADS[surface][0] in (CHAMPION,DAIS,RETURN)}
        require(not solutions,'A pledge occupies a guardian, egg or return marker')
        try:geometry(b|{PADS['ember'][0]:'stone'})
        except ValueError:pass
        else:raise AssertionError('Blocked press did not fail')
        paths.append(t)
    return {'paths':paths,'daisWrites':False,'guardian':False,'egg':False,'reward':False,'live':False}


def build():
    out={}
    def fn(k,*vals):out[f'data/{NS}/function/{k}.mcfunction']='\n'.join(vals)+'\n'
    def js(k,v):out[k]=json.dumps(v,separators=(',',':'))+'\n'
    def c(k):return f'function {NS}:{k}'
    def gate(q):return f'execute unless {q} run return 0'
    def say(s,color='aqua'):return 'tellraw @s '+json.dumps({'text':s,'color':color})
    def xyz(loc):return ' '.join(map(str,loc))
    def center(p,dy=0):return xyz((p[0]+.5,p[1]+dy,p[2]+.5))
    def at(k):return f'positioned {center(PADS[k][0])} if entity @s[distance=..0.84] if {c("geometry/"+k)}'
    def cue(k):
        v=[{'text':'Ashen Crown · ','color':'gray'}]
        for n,label in ACT[k]:
            v.append({'text':f'[{label}] ','color':'gold','underlined':True,
                      'clickEvent':{'action':'run_command','value':f'/trigger oav_input set {n}'}})
        return 'tellraw @s '+json.dumps(v)
    def role(n):
        return f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {n} run return run '+say(
            f'Role {n} handles this part of the survey.','yellow')
    fields='nonce stamp route vault peer step done hint here input'.split()
    g=['score #armed '+k+' matches 1' for k in ('owca_gate','owpa_gate','oav_ctl')]+[
      'score #'+k+' ocs_ctl matches 1' for k in ('armed','geometry','room_ashencrown')]
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Ashen Crown: The Three Pledges (OFF)'}})
    for k in ('load','tick'):js(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    fn('load','scoreboard objectives add oav_ctl dummy','scoreboard objectives add oav_input trigger',
       'scoreboard objectives add oav_leave minecraft.custom:minecraft.leave_game',
       *(f'scoreboard objectives add oav_{k} dummy' for k in fields if k!='input'),c('operator/disarm'))
    fn('clean','execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=oav.review]')
    fn('operator/disarm','scoreboard players set #armed oav_ctl 0',*(f'scoreboard players reset * oav_{k}' for k in fields),c('clean'))
    fn('operator/arm',*(gate(t) for t in g if 'oav_ctl' not in t),'scoreboard players set #armed oav_ctl 1','return 1')
    fn('tick','execute unless '+g[2]+' run return run '+c('clean'),
       *(f'execute unless {t} run return run '+c('operator/disarm') for t in g if t!=g[2]),
       'execute as @a[scores={oav_input=1..}] at @s run '+c('request'),'scoreboard players reset @a oav_input',
       'execute as @a[scores={oav_hint=1..}] run scoreboard players set @s oav_here 0',
       f'execute as @a[{FOOT},scores={{{S}}}] at @s run '+c('offer'),
       'execute as @a[scores={oav_hint=1..,oav_here=0}] run scoreboard players reset @s oav_hint',
       *(f'execute in minecraft:overworld run {c("display/"+k)}' for k in PADS))
    fn('seat',*(gate(t) for t in g),gate('dimension minecraft:overworld'),gate(f'entity @s[{FOOT},scores={{{S}}}]'),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',
       *(gate(f'score @s {a} = @s {b}') for a,b in PAIR),gate('score #now ocs_clock matches 0..'),
       gate('score @s ocs_exp > #now ocs_clock'),gate('score @s ocs_role <= @s ocs_size'),
       'function origins_starter:authority/read',gate('score #alive ocs_ctl matches 1'),'return 1')
    fn('sync','scoreboard players add @s oav_leave 0',
       'execute unless score @s oav_stamp = @s oav_leave run return run '+c('fresh'),
       'execute unless score @s oav_nonce = @s ocs_nonce run return run '+c('fresh'))
    fn('fresh','scoreboard players operation @s oav_stamp = @s oav_leave',
       'scoreboard players operation @s oav_nonce = @s ocs_nonce',
       *(f'scoreboard players reset @s oav_{k}' for k in ('route','vault','peer','step','done','hint')),'return 1')
    fn('offer',gate(c('seat')),c('sync'),'execute if score @s oav_done = @s ocs_nonce run return 0',
       *(f'execute {at(k)} run return run '+c('offer/'+k) for k in PADS))
    fn('request',gate(c('seat')),c('sync'),'execute if score @s oav_done = @s ocs_nonce run return 0',
       *(f'execute if score @s oav_input matches {n} {at(k)} run return run '+c('press/'+str(n))
         for k,entries in ACT.items() for n,_ in entries))
    for n,(k,(p,mat,label)) in enumerate(PADS.items(),1):
        x,y,z=p
        fn('geometry/'+k,gate(f'loaded {xyz(p)}'),gate(f'block {x} {y-1} {z} minecraft:{mat}'),
           *(gate(f'block {x} {y+h} {z} minecraft:air') for h in range(3)),'return 1')
        fn('offer/'+k,f'scoreboard players set @s oav_here {n}',
           f'execute unless score @s oav_hint matches {n} run '+cue(k),
           f'scoreboard players set @s oav_hint {n}','scoreboard players enable @s oav_input')
        display=f'@e[type=minecraft:text_display,tag=oav.review,tag=oav.{k}]'
        text=json.dumps({'text':label,'color':'gold'},ensure_ascii=False,separators=(',',':'))
        fn('display/'+k,gate(f'loaded {xyz(p)}'),f'execute unless {c("geometry/"+k)} run return run kill {display}',
           f'execute positioned {center(p)} unless entity @a[distance=..18] run return run kill {display}',
           f"""execute positioned {center(p,2.4)} unless entity {display[:-1]},distance=..0.08] run summon minecraft:text_display ~ ~ ~ {{Tags:["oav.review","oav.{k}"],billboard:"center",text:'{text}'}}""")
    for n in CLUES:
        fn('press/'+str(n),role(1),f'scoreboard players set @s oav_route {n}',
           'scoreboard players set @s oav_step 0','scoreboard players reset @s oav_peer',say(CLUES[n][0]))
    fn('press/3',role(2),'scoreboard players operation @s oav_vault = @s ocs_nonce',
       *(say(CLUES[n][1]) for n in CLUES))
    for key in SYMBOLS:
        (action,_),=ACT[key]
        fn('press/'+str(action),role(1),gate('score @s ocs_stage matches 3'),
           'execute unless score @s oav_route matches 1..2 run return run '+say('Read one Crown Survey fragment first.','yellow'),
           'tag @a[tag=oav_actor] remove oav_actor','tag @a[tag=oav_reader] remove oav_reader',
           'tag @s add oav_actor','scoreboard players set #count oav_ctl 0',
           'execute if score @s ocs_size matches 2 run '+c('paired/'+key),
           f'execute if score @s ocs_size matches 1 if score @s oav_vault = @s ocs_nonce run {c("try/"+key)}',
           'execute if score @s ocs_size matches 1 unless score @s oav_vault = @s ocs_nonce run '+
           say('Read the Feather Vault fragment before invoking the standards.','yellow'),
           'tag @a[tag=oav_actor] remove oav_actor','tag @a[tag=oav_reader] remove oav_reader')
        fn('paired/'+key,f'execute positioned {center(PLAZA)} as @a[distance=..6.5,{FOOT},scores={{ocs_size=2,ocs_role=2,ocs_stage=3}}] at @s '
           f'if function {NS}:seat if score @s oav_stamp = @s oav_leave if score @s oav_vault = @s ocs_nonce '
           f'if score @s oav_nonce = @s ocs_nonce if score @s ocs_nonce = @a[tag=oav_actor,limit=1] ocs_nonce '
           f'if score @s ocs_group = @a[tag=oav_actor,limit=1] ocs_group run {c("mark")}',
           'execute unless score #count oav_ctl matches 1 run return run '+
           say('Your original Feather Vault reader must stand with you inside the Observatory.','yellow'),
           'execute unless score @s oav_peer = @a[tag=oav_reader,limit=1] oav_leave run scoreboard players set @s oav_step 0',
           'scoreboard players operation @s oav_peer = @a[tag=oav_reader,limit=1] oav_leave',
           c('try/'+key))
        fn('try/'+key,*(f'execute if score @s oav_route matches {n} if score @s oav_step matches {correct(n).index(key)} run return run '+
                         c('success/'+str(correct(n).index(key))) for n in CLUES),c('reset'))
    fn('mark','tag @s add oav_reader','scoreboard players add #count oav_ctl 1')
    fn('reset','scoreboard players set @s oav_step 0',
       say('That vow breaks the sequence. Only the sequence reset. Your two inscriptions remain valid.','yellow'))
    for i in range(2):
        fn('success/'+str(i),f'scoreboard players set @s oav_step {i+1}',
           say(f'Pledge {i+1} of 3 recorded.'))
    fn('success/2','scoreboard players set @s oav_step 3','scoreboard players operation @s oav_done = @s ocs_nonce',
       'execute as @a[tag=oav_reader,limit=1] run scoreboard players operation @s oav_done = @s ocs_nonce',
       say('Three pledges recorded. Confirm the normal Observatory survey. No ritual, egg, or dungeon clear.'))
    return out


def export(path):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for n,v in sorted(build().items()):
            i=ZipInfo(n,date_time=(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,v)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','apse','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.host,a.apse,a.proof),indent=2));export(a.output)
