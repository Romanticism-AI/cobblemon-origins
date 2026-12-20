"""OFF physical dual-path conductor audit for the canonical Fulgar Runworks."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

NS='origins_fulgar_loop'
PROOF='4e993e54ff8fe0072200daec1a1d264b01e23a77c98128b9a87f5ea5ddc914e8'
HOST=('3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92',
      'e39735a60bb6db12ddd070860fc2ac577d7408ec3594b60ce25f3166b14cc2e6')
CANOPY=('0ffc4c848e8e93cc5adfb6820b502192f356e8aa47c2462b4a6e775236024558',
        'f770800543b19641c8e2794917d7c65ee5b615d78e592daba32e65161a3d751c')
BEGIN=(2384,113,227)
END=(2417,113,227)
EXIT=(2425,113,238)
GATE=(2418,113,227)
BR={'high':'high_ledge','low':'grounded'}
ST='ocs_site=5,ocs_stage=1..3,ocs_level=6..10,ocs_size=1..2,ocs_role=1..2,ocs_nonce=1..,ocs_group=1..,owz_realm=2,owpa_home=2,owpa_slot1=1,owzp_class=1..6,owzp_lv=6..10,owz_entry_safe=0,owca_death=0'
PAIR=(('ocs_nonce','ocs_seen'),('ocs_group','ocs_bg'),('ocs_size','ocs_bz'),('ocs_role','ocs_br'),
      ('ocs_site','ocs_bs'),('owz_realm','ocs_bw'),('ocs_deaths','ocs_dm'))


def need(ok,msg):
    if not ok:raise ValueError(msg)


def read_chain(host,canopy,proof):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
    from rimecross_valley import read,floors,neighbors,distances
    p=proof.read_bytes()
    need(sha256(p).hexdigest()==PROOF,'Exact Fulgar canonical proof required')
    j=json.loads(p)
    need(tuple(j['anchors']['combine'])==END and tuple(j['anchors']['return'])==EXIT
         and tuple(j['gate_planes']['encounter'])==GATE and j['both_alternatives_verified_with_closed_freight'],
         'Original control or freight-authority geometry changed')
    planned={k:tuple(map(tuple,j['catwalks'][v])) for k,v in BR.items()}
    for a in planned.values():
        need(a[0]==BEGIN and a[-1]==END,'Branches no longer share their physical endpoints')
    snapshots=[]
    def shortest(b,f,a,z,sign):
        q=deque([a]);used={a:None}
        while q:
            here=q.popleft()
            if here==z:
                path=[]
                while here is not None:path.append(here);here=used[here]
                return tuple(reversed(path))
            for pos in sorted(neighbors(b,f,here)):
                if pos in used:continue
                if sign*(pos[2]-227)<0 or not 2384<=pos[0]<=2417:continue
                if sign<0 and pos[1]<113 or sign>0 and pos[1]>115:continue
                used[pos]=here;q.append(pos)
        raise ValueError((a,z,sign,'Closed-freight dry branch no longer works'))
    for candidate,(want,region) in ((host,HOST),(canopy,CANOPY)):
        need(sha256(candidate.read_bytes()).hexdigest()==want,'Exact Fulgar archive required')
        with ZipFile(candidate) as z:r=z.read('region/r.4.0.mca')
        need(sha256(r).hexdigest()==region,'Exact native Fulgar region required')
        b=read(r,(4,0))[1]
        # Both tracing courses must survive the unmodified source locking
        # the ordinary center freight lane, and the encounter exit remains.
        closed=b|{(2396,y,z):'stone' for y in range(113,117) for z in range(226,229)}
        f=floors(closed)
        courses={}; supports={}
        for k,story in planned.items():
            sign=-1 if k=='high' else 1
            track=[]
            for a,z in zip(story,story[1:]):
                sec=shortest(closed,f,a,z,sign)
                need(shortest(closed,f,z,a,sign)[0]==z,'No reciprocal route')
                track.extend(sec if not track else sec[1:])
            for x,y,z in story:
                need((x,y,z) not in b and (x,y+1,z) not in b and (x,y-1,z) in b,'Physical sample stance changed')
                supports[(x,y,z)]=b[(x,y-1,z)]
            courses[k]=tuple(track)
        sealed=b|{(2418,y,z):'stone' for y in range(113,117) for z in range(224,231)}
        d=distances(sealed,floors(sealed),END)
        need(EXIT in d,'Independent dry exit no longer reachable with final gate sealed')
        snapshots.append((courses,supports,d[EXIT]))
    need(snapshots[0]==snapshots[1],'Provider art changes a traced floor or safe return')
    courses,supports,ret=snapshots[0]
    center_intersect=set(courses['high'])&set(courses['low'])
    need(len(center_intersect)<13,'Traces collapsed into one ordinary freight route')
    return planned,courses,supports,ret


def build(plan,tracks,support):
    files={}
    def fn(k,*v):files[f'data/{NS}/function/{k}.mcfunction']='\n'.join(v)+'\n'
    def js(k,v):files[k]=json.dumps(v,separators=(',',':'))+'\n'
    def c(k):return f'function {NS}:{k}'
    def guard(q):return f'execute unless {q} run return 0'
    def say(s,color='aqua'):return 'tellraw @s '+json.dumps({'text':s,'color':color})
    def xyz(p):return ' '.join(map(str,p))
    def center(p,dy=0):return xyz((p[0]+.5,p[1]+dy,p[2]+.5))
    def cue(label,num):return 'tellraw @s '+json.dumps([{'text':'Fulgar circuit · ','color':'aqua'},
        {'text':f'[{label}]','color':'gold','underlined':True,'clickEvent':{'action':'run_command','value':f'/trigger ofl_input set {num}'}}])
    def place(p,r):return f'positioned {center(p)} if entity @s[distance=..{r},nbt={{OnGround:1b}}]'
    gs=['score #armed '+k+' matches 1' for k in ('owca_gate','owpa_gate','ofl_ctl')]+[
      'score #'+k+' ocs_ctl matches 1' for k in ('armed','geometry','room_fulgar')]
    fs='here hint nonce stamp mode index high low done input'.split()
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'Fulgar Runworks: Dry Conductor Loop (OFF)'}})
    for k in ('load','tick'):js(f'data/minecraft/tags/function/{k}.json',{'values':[f'{NS}:{k}']})
    fn('load','scoreboard objectives add ofl_ctl dummy','scoreboard objectives add ofl_input trigger',
       'scoreboard objectives add ofl_leave minecraft.custom:minecraft.leave_game',
       *(f'scoreboard objectives add ofl_{k} dummy' for k in fs if k!='input'),c('operator/disarm'))
    fn('clean','execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=ofl.review]')
    fn('operator/disarm','scoreboard players set #armed ofl_ctl 0',*(f'scoreboard players reset * ofl_{k}' for k in fs),c('clean'))
    fn('operator/arm',*(guard(g) for g in gs if 'ofl_ctl' not in g),'scoreboard players set #armed ofl_ctl 1','return 1')
    signs=[('start',BEGIN,'Conductor Split / start','white','geometry/split'),
           ('splice',END,'Splice / solo return start','white','geometry/splice')]
    for mode,key,color in ((1,'high','gold'),(2,'low','aqua')):
        signs.extend((f'{key}{i}',p,f'{key.title()} walk · lead {i}/{len(plan[key])-2}',color,f'sample/{mode}/{i}')
                     for i,p in enumerate(plan[key][1:-1],1))
    fn('tick','execute unless '+gs[2]+' run return run '+c('clean'),
       *(f'execute unless {g} run return run '+c('operator/disarm') for g in gs if g!=gs[2]),
       'execute as @a[scores={ofl_input=1..}] at @s run '+c('request'),'scoreboard players reset @a ofl_input',
       'execute as @a[scores={ofl_mode=1..3}] at @s run '+c('active'),
       'execute as @a[scores={ofl_hint=1..}] run scoreboard players set @s ofl_here 0',
       f'execute as @a[gamemode=adventure,scores={{{ST}}}] at @s run '+c('offer'),
       'execute as @a[scores={ofl_hint=1..,ofl_here=0}] run scoreboard players reset @s ofl_hint',
       *(f'execute in minecraft:overworld run {c("display/"+key)}' for key,*_ in signs))
    fn('seat',*(guard(g) for g in gs),guard('dimension minecraft:overworld'),
       guard(f'entity @s[gamemode=adventure,nbt={{DeathTime:0s}},scores={{{ST}}}]'),
       'execute if entity @s[nbt={Health:0.0f}] run return 0',
       *(guard(f'score @s {a} = @s {v}') for a,v in PAIR),guard('score #now ocs_clock matches 0..'),
       guard('score @s ocs_exp > #now ocs_clock'),guard('score @s owzp_lv >= @s ocs_level'),
       guard('score @s ocs_role <= @s ocs_size'),'function origins_starter:authority/read',
       guard('score #alive ocs_ctl matches 1'),'return 1')
    fn('sync','scoreboard players add @s ofl_leave 0',
       'execute unless score @s ofl_stamp = @s ofl_leave run return run '+c('fresh'),
       'execute unless score @s ofl_nonce = @s ocs_nonce run return run '+c('fresh'))
    fn('fresh','scoreboard players operation @s ofl_stamp = @s ofl_leave',
       'scoreboard players operation @s ofl_nonce = @s ocs_nonce',
       *(f'scoreboard players reset @s ofl_{k}' for k in ('mode','index','high','low','done','hint')),'return 1')
    fn('lost','scoreboard players reset @s ofl_mode','scoreboard players reset @s ofl_index','scoreboard players reset @s ofl_hint',
       say('Trace broke away from its dry catwalk. Reenter at the trace endpoint; any completed circuit remains recorded.','yellow'))
    for key,p in [('split',BEGIN),('splice',END)]:
        x,y,z=p
        fn('geometry/'+key,guard(f'loaded {xyz(p)}'),guard(f'block {x} {y-1} {z} minecraft:{support[p]}'),
           *(guard(f'block {x} {y+j} {z} minecraft:air') for j in range(2)),'return 1')
    fn('offer',guard(c('seat')),c('sync'),'execute if score @s ofl_done = @s ocs_nonce run return 0',
       f'execute {place(BEGIN,0.93)} if {c("geometry/split")} run return run '+c('offer/split'),
       f'execute {place(END,0.93)} if {c("geometry/splice")} run return run '+c('offer/splice'))
    fn('offer/split','scoreboard players set @s ofl_here 1',
       'execute if score @s ocs_role matches 1 unless score @s ofl_high = @s ocs_nonce unless score @s ofl_hint matches 1 run '+
       cue('Trace upper copper walk outbound',1),
       'execute if score @s ocs_role matches 2 unless score @s ofl_low = @s ocs_nonce unless score @s ofl_hint matches 1 run '+
       cue('Trace grounded lower walk outbound',2),
       'scoreboard players set @s ofl_hint 1','scoreboard players enable @s ofl_input')
    fn('offer/splice','scoreboard players set @s ofl_here 2',
       'execute if score @s ocs_size matches 1 if score @s ofl_high = @s ocs_nonce unless score @s ofl_low = @s ocs_nonce '
       'unless score @s ofl_hint matches 2 run '+cue('Complete the solo loop: return by the low walk',3),
       'scoreboard players set @s ofl_hint 2','scoreboard players enable @s ofl_input')
    fn('request',guard(c('seat')),c('sync'),'execute if score @s ofl_done = @s ocs_nonce run return 0',
       'execute if score @s ofl_mode matches 1..3 run return run '+say('A trace is active. Follow its marked catwalk.','yellow'),
       f'execute if score @s ofl_input matches 1 if score @s ocs_role matches 1 unless score @s ofl_high = @s ocs_nonce {place(BEGIN,0.93)} if {c("geometry/split")} run return run '+c('begin/1'),
       f'execute if score @s ofl_input matches 2 if score @s ocs_size matches 2 if score @s ocs_role matches 2 unless score @s ofl_low = @s ocs_nonce {place(BEGIN,0.93)} if {c("geometry/split")} run return run '+c('begin/2'),
       f'execute if score @s ofl_input matches 3 if score @s ocs_size matches 1 if score @s ofl_high = @s ocs_nonce unless score @s ofl_low = @s ocs_nonce {place(END,0.93)} if {c("geometry/splice")} run return run '+c('begin/3'))
    fn('active',f'execute unless {c("seat")} run return run '+c('lost'),c('sync'),
       *(f'execute if score @s ofl_mode matches {i} run return run '+c(f'trace/{i}') for i in range(1,4)))
    for i,key,reverse in ((1,'high',False),(2,'low',False),(3,'low',True)):
        p=plan[key][::-1] if reverse else plan[key]
        # Every tick must remain in a generous corridor around exact
        # walkable authored route cells. Checking feet, not eyes, lets
        # legitimate step-ups work; only grounded anchors count.
        fn(f'envelope/{key}',*(f'execute positioned {center(loc)} if entity @s[distance=..1.7] run return 1'
                               for loc in sorted(set(tracks[key]))),'return 0')
        guide='UPPER copper walk' if key=='high' else 'LOWER grounding walk'
        fn(f'begin/{i}',f'scoreboard players set @s ofl_mode {i}','scoreboard players set @s ofl_index 1',
           say(f'Trace started. Follow the {guide} and the local centerline; the central freight passage does not count.'))
        fn(f'trace/{i}',f'execute unless {c("envelope/"+key)} run return run '+c('lost'),
           *(f'execute if score @s ofl_index matches {n} {place(loc,1.05)} if {c(f"sample/{i}/{n}")} run return run {c(f"accept/{i}/{n}")}'
             for n,loc in enumerate(p[1:],1)))
        for n,loc in enumerate(p[1:],1):
            x,y,z=loc
            fn(f'sample/{i}/{n}',guard(f'loaded {xyz(loc)}'),guard(f'block {x} {y-1} {z} minecraft:{support[loc]}'),
               *(guard(f'block {x} {y+j} {z} minecraft:air') for j in range(2)),'return 1')
            if n==len(p)-1:
                receipt=f'high' if i==1 else 'low'
                fn(f'accept/{i}/{n}',f'scoreboard players operation @s ofl_{receipt} = @s ocs_nonce',
                   'scoreboard players reset @s ofl_mode','scoreboard players reset @s ofl_index',
                   'execute if score @s ocs_size matches 2 run scoreboard players operation @s ofl_done = @s ocs_nonce',
                   'execute if score @s ofl_high = @s ocs_nonce if score @s ofl_low = @s ocs_nonce run scoreboard players operation @s ofl_done = @s ocs_nonce',
                   say('Branch trace recorded. A solo survey must close the loop; duos meet at the assembly control. No victory.'))
            else:
                fn(f'accept/{i}/{n}',f'scoreboard players set @s ofl_index {n+1}',say(f'{guide}: passed lead point {n} of {len(p)-2}.'))
    for key,p,label,color,verified_at in signs:
        tag=f'@e[type=minecraft:text_display,tag=ofl.review,tag=ofl.{key}]'
        content=json.dumps({'text':label,'color':color},ensure_ascii=False,separators=(',',':'))
        fn('display/'+key,guard(f'loaded {xyz(p)}'),
           f'execute unless {c(verified_at)} run return run kill {tag}',
           f'execute positioned {center(p)} unless entity @a[distance=..22] run return run kill {tag}',
           f"""execute positioned {center(p,2.3)} unless entity {tag[:-1]},distance=..0.1] run summon minecraft:text_display ~ ~ ~ {{Tags:["ofl.review","ofl.{key}"],billboard:"center",text:'{content}'}}""")
    return files


def export(output,files):
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            i=ZipInfo(k,date_time=(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,v)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('host','canopy','proof','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();plan,tracks,floor,ret=read_chain(a.host,a.canopy,a.proof)
    print(json.dumps({'dryBranchEdges':{k:len(v)-1 for k,v in tracks.items()},'sealedEncounterRetreat':ret,'active':False,'reward':False,'boss':False},indent=2))
    export(a.output,build(plan,tracks,floor))
