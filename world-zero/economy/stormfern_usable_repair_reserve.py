"""Preserve an actually reachable Stormkeeper repair after a paid Poultice order (OFF)."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from canonical_stormfern import NS as FERN, TOOL, wrap

WORKSHOP='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
STORMFERN='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
SHORE='4e0df693d65a17de2623333fb9c9745a0c73162e140597c4620f55b58931abae'
P='data/origins_professions/function/'
NS='origins_professions'
RESERVE='safety/usable_stormfern_reserve'
WR='owur_w'; FB='owur_f'
WEAR='owrh_uses2'; USED='owur_used'; LEFT='owur_left'; CUTS='owur_cuts'; SUM='owur_fiber'; TOOLCOUNT='owur_tool'
FIBER={q:f'minecraft:string[custom_data~{{origins_realm_harvest:{{realm:2,gather:1b,quality:{q}}}}},custom_model_data=423231]'
       for q in range(1,4)}
WRAP={q:f'minecraft:paper[custom_data~{{origins_craft:{{key:"stormfern_wrap",quality:{q}}}}},custom_model_data=423241]'
      for q in range(1,4)}
DOSE=(8,10,12)


def need(ok,why):
    if not ok:raise ValueError(why)


def sha(raw):return sha256(raw).hexdigest()


def read(raw,expected):
    need(sha(raw)==expected,'exact scoped Workshop, Stormfern and Shore archives required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate source member')
        return {key:z.read(key) for key in z.namelist()}


def bundle(files):
    raw=BytesIO()
    with ZipFile(raw,'w') as z:
        for key,v in sorted(files.items()):
            z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return raw.getvalue()


def obj(x,n):return f'scoreboard players set @s {x} {n}'
def guard(x):return f'execute unless {x} run return 0'
def score(x,n):return f'score @s {x} matches {n}'
def call(k):return f'function {NS}:{RESERVE}/{k}'
def op(a,b):return f'scoreboard players operation @s {a} {b}'
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()+b'\n'


def projected(wear,wraps,fibers,q,ordinary_tool):
    """Pure witness for scoreboard math and grade-specific least-stock debit."""
    if (type(wear) is not int or not 0<=wear<=12 or type(q) is not int or not 1<=q<=3
            or type(ordinary_tool) is not bool or any(type(v) is not tuple or len(v)!=3 or
            any(type(x) is not int or not 0<=x<=2304 for x in v) for v in (wraps,fibers))):
        return False
    def debit(stock):
        result=list(stock)
        for k in range(q-1,3):
            if result[k]:
                result[k]-=1
                return result
        return None
    old,dry=debit(wraps),debit(fibers)
    if old is None or dry is None:return False
    cuts=wear//3 if ordinary_tool else 0
    residue=wear-3*cuts
    return any(n and residue+dose<=12 for n,dose in zip(old,DOSE,strict=True)) or sum(dry)+cuts>=2


def build(workshop,stormfern,shore):
    files=read(workshop,WORKSHOP);fern=read(stormfern,STORMFERN);partner=read(shore,SHORE)
    for q,cost in enumerate(DOSE,1):
        service=fern[f'data/{FERN}/function/service/grade/{q}.mcfunction']
        need(f'owrh_uses2 matches 0..{12-cost}'.encode() in service
             and f'scoreboard players add @s owrh_uses2 {cost}'.encode() in service and wrap(q).encode() in service,
             'canonical usable repair grades changed')
    need(all(f'scoreboard players remove @s {WEAR} 3'.encode() in
             fern[f'data/{FERN}/function/finish/{k}.mcfunction'] for k in ('shelf','clay','bank')),
         'three-use complete extraction changed')
    def put(k,rows):
        path=P+k+'.mcfunction'
        need(path not in files,'repair scope collision')
        files[path]=('\n'.join(rows)+'\n').encode()
    objectives=(*(f'{stem}{q}' for stem in (WR,FB) for q in (1,2,3)),USED,LEFT,CUTS,SUM,TOOLCOUNT)
    need(len(set(objectives))==len(objectives) and all(o.encode() not in files[P+'load.mcfunction'] for o in objectives),
         'repair observation objective already present')
    files[P+'load.mcfunction']+=(''.join(f'scoreboard objectives add {o} dummy\n' for o in objectives)).encode()

    # Always count every repair grade, even if this particular craft cannot spend it.
    put(RESERVE+'/read',[
        *(f'execute store result score @s {stem}{q} run clear @s {items[q]} 0'
          for stem,items in ((WR,WRAP),(FB,FIBER)) for q in (1,2,3)),
        f'execute store result score @s {TOOLCOUNT} run clear @s {TOOL} 0','return 1'])
    for q in (1,2,3):
        for stem in (WR,FB):
            # The called consume function flips a per-kind sentinel, so exactly
            # one hypothetical debit applies even if every eligible grade exists.
            for k in range(q,4):
                key=RESERVE+f'/spend/{stem}{k}'
                if P+key+'.mcfunction' not in files:
                    put(key,[f'scoreboard players remove @s {stem}{k} 1',obj(USED,1),'return 1'])
            put(RESERVE+f'/choose/{stem}/{q}',[obj(USED,0),
                *(f'execute if score @s {USED} matches 0 if score @s {stem}{k} matches 1.. run '+call(f'spend/{stem}{k}')
                  for k in range(q,4)),guard(score(USED,1)),'return 1'])
        put(RESERVE+f'/grade/{q}',[
            'execute unless entity @s[tag=owrh.issued2] run return 1',guard(score(WEAR,'0..12')),
            call('read'),guard(call(f'choose/{WR}/{q}')),guard(call(f'choose/{FB}/{q}')),
            f'execute if score @s {TOOLCOUNT} matches 1.. run return run '+call('after_full_cuts'),
            op(LEFT,'= @s '+WEAR),obj(CUTS,0),f'return run {call("usable")}'])
        for branch in ('craft','craft/check'):
            path=P+f'{branch}/reedlock_poultice/{q}.mcfunction'
            lines=files[path].decode().splitlines()
            old=[x for x in lines if x.startswith('execute unless function origins_professions:safety/stormfern_reserve run ')]
            need(len(old)==1,'old reserve hook must be present once')
            counts=[re.search(r'clear @s (.+) 0$',ln)[1] for ln in lines if 'run clear @s ' in ln and ln.endswith(' 0')]
            exact_args=[*(WRAP[n] for n in range(q,4)),*(FIBER[n] for n in range(q,4))]
            need(counts==exact_args,'displayed stock and grade priority changed')
            if branch=='craft':
                charges=[re.search(r'clear @s (.+) 1$',ln)[1] for ln in lines if 'run clear @s ' in ln and ln.endswith(' 1')]
                need(charges==exact_args and lines.index(old[0])<next(i for i,x in enumerate(lines) if x.endswith(' 1') and 'run clear @s ' in x),
                     'paid debit order no longer matches reserve projection')
            i=lines.index(old[0])
            lines[i]=f'execute unless {call(f"grade/{q}")} run return run tellraw @s '+json.dumps({
                'text':'Keep a Wrap that fits your remaining wear, or enough Fiber for a Q1 Wrap after this craft. Nothing spent.'})
            files[path]=('\n'.join(lines)+'\n').encode()

    put(RESERVE+'/after_full_cuts',[
        op(LEFT,'= @s '+WEAR),op(CUTS,'= @s '+WEAR),
        op(LEFT,'%= #cut_uses owrp_reserve'),op(CUTS,'/= #cut_uses owrp_reserve'),
        f'return run {call("usable")}'])
    need(b'scoreboard players set #cut_uses owrp_reserve 3' in files[P+'load.mcfunction'],
         'division must use existing exact three-wear constant')
    put(RESERVE+'/usable',[
        *(f'execute if score @s {WR}{q} matches 1.. if score @s {LEFT} matches 0..{12-dose} run return 1'
          for q,dose in enumerate(DOSE,1)),op(SUM,'= @s '+CUTS),
        *(op(SUM,f'+= @s {FB}{q}') for q in (1,2,3)),
        'execute if score @s '+SUM+' matches 2.. run return 1','return 0'])
    files['origins-usable-stormfern-reserve.json']=js({'schema':'origins/usable-stormfern-reserve/1',
        'expectedWorkshopSha256':WORKSHOP,'stormfernSha256':STORMFERN,'quoteAndPaidGuard':True,
        'projectsLowestEligiblePayment':True,'speciesOrGradeChanged':False,'rankOrXpChanged':False,'active':False,
        'futureFiberRequiresOrdinaryIssuedTool':True,'canonicalWearPerHarvest':3,'noFreeRepair':True})
    candidate=bundle(files)

    # Exact pinned independent Cook keeps its commands/recursion/output, with
    # only its two verification references repointed to the inspected successor.
    for name,key in (('origins-shore-cook-paid-delivery.json','workshopPeer'),
                     ('origins-shore-cook-profession-xp.json','workshopCraftXpSha256')):
        info=json.loads(partner[name])
        need(info[key]==WORKSHOP,'unexpected Shore Workshop pin')
        info[key]=sha(candidate)
        partner[name]=js(info)
    return candidate,bundle(partner)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('workshop','stormfern','shore','out-workshop','out-shore'):a.add_argument('--'+k,type=Path,required=True)
    x=a.parse_args()
    for dest,raw in zip((x.out_workshop,x.out_shore),build(x.workshop.read_bytes(),x.stormfern.read_bytes(),x.shore.read_bytes())):
        with dest.open('xb') as f:f.write(raw)
        print(sha(raw),dest)


if __name__=='__main__':main()
