"""OFF nine-node class talent menu, explicit alternate stage33 request-only.
Only a future authenticated host can acknowledge a separate talent budget;
no canonical point/talent/XP/effect mutation is emitted by this pack."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
import json,subprocess,re
ROOT=Path(__file__).resolve().parent
GEO='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e';STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
NS='origins_stage33_talent_menu';ROLES={'Warrior':1,'Rogue':2,'Hunter':3,'Mage':4,'Priest':5};NODES=tuple(range(2,11));REQUIRES={3:2,5:4,6:5,8:7,9:8}
PINS={'private_base_talent_v2.mjs': 'bafe8b803e8d993bab257c240b1a627eb3275fc8079e3243a04c52844298c2ce', 'private_base_talent_proposals.mjs': 'da9a6a7900b3c5552b4d71e3512dd06fcf85d8b49f1a8d37d434ea260f0170ec', 'export_skill_tree_review.mjs': 'f99a50efa220e90a684ee7ae5f0ce9798d9f1cf4347a725d43d05561e263f184'}
def h(x):return sha256(x).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def js(v):return json.dumps(v,ensure_ascii=True,separators=(',',':'))
def build():
    need(all(h((ROOT/k).read_bytes())==v for k,v in PINS.items()) and len(PINS)==3,'exact independent talent source')
    source=subprocess.check_output(['node',str(ROOT/'export_stage33_talent_tree.mjs')],cwd=ROOT)
    tree=json.loads(source);need([(x['role'],len(x['nodes'])) for x in tree]==[(r,9) for r in ROLES],'exact five class nine node design')
    f={};orders={}
    def put(k,*lines):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(lines)+'\n'
    def guard(x):return 'execute unless '+x+' run return 0'
    def fn(x):return 'function '+NS+':'+x
    def tell(x):return 'tellraw @s '+js(x)
    gated=[guard('dimension minecraft:overworld'),guard('score #armed owca_gate matches 1'),guard('score #armed ot33_gate matches 1'),guard('score #native_host ot33_host matches 1')]
    living='entity @s[gamemode=adventure,nbt={DeathTime:0s},scores={owzp_lv=3..10,owz_entry_safe=..0}]'
    objectives=('gate','host','pending','revision','available','p_rev','p_class','p_lv','p_realm','p_leave')
    put('load',*(f'scoreboard objectives add ot33_{x} dummy' for x in objectives),'scoreboard objectives add ot33_leave minecraft.custom:minecraft.leave_game','scoreboard objectives add ot33_menu trigger','scoreboard objectives add ot33_input trigger','scoreboard players set #armed ot33_gate 0','scoreboard players set #native_host ot33_host 0','scoreboard players reset * ot33_menu','scoreboard players reset * ot33_input','return 1')
    put('operator/arm',*gated[:2],guard('score #native_host ot33_host matches 1'),'scoreboard players set #armed ot33_gate 1','return 1')
    put('operator/disarm','scoreboard players set #armed ot33_gate 0','scoreboard players reset * ot33_menu','scoreboard players reset * ot33_input','return 1')
    tick=[*gated]
    for entry in tree:
        role=entry['role'];rid=ROLES[role];selector=f'@a[gamemode=adventure,nbt={{DeathTime:0s}},scores={{owzp_class={rid},owzp_lv=3..10,owz_entry_safe=..0,ot33_revision=0..,ot33_available=0..9}}]'
        tick.append(f'execute as {selector} at @s unless entity @s[nbt={{Health:0.0f}}] run '+fn('player/'+role.lower()))
        local=[*gated,guard(living),guard(f'score @s owzp_class matches {rid}'),guard('score @s ot33_revision matches 0..'),guard('score @s ot33_available matches 0..9')]
        put('player/'+role.lower(),*local,'scoreboard players add @s ot33_leave 0','execute if score @s ot33_menu matches 1 run '+fn('menu/'+role.lower()),'scoreboard players reset @s ot33_menu','scoreboard players enable @s ot33_menu',f'execute if score @s ot33_input matches 1.. run {fn("request/"+role.lower())}','scoreboard players reset @s ot33_input','execute unless score @s ot33_pending matches 1.. if score @s ot33_available matches 1..9 run scoreboard players enable @s ot33_input','return 1')
        menu=[*local,tell({'text':f'{role} — Talent Tree','color':'gold','bold':True}),tell([{'text':'Available points (native alternate budget): ','color':'gray'},{'score':{'name':'@s','objective':'ot33_available'},'color':'green'}])];requests=[*local,guard('score @s ot33_available matches 1..9'),'execute if score @s ot33_pending matches 1.. run return 0']
        need(tuple(n['level'] for n in entry['nodes'])==NODES,'wrong node order')
        for n in entry['nodes']:
            lv=n['level'];need(n['requires']==REQUIRES.get(lv) and len(n['options'])==2,'wrong prerequisite')
            menu.append(tell({'text':f'Level {lv}'+(f' · requires level {n["requires"]} choice' if n['requires'] else ''),'color':'gray'}))
            for branch,opt in enumerate(n['options'],1):
                code=rid*100+lv*2+branch-1;need(code not in orders,'duplicate exact choice code');orders[code]={'class':role,'classId':rid,'node':lv,'branch':branch,'requires':n['requires'],'name':opt['name'],'kind':n['kind'],'effect':opt['effect'],'conditions':opt['conditions']}
                item={'text':f'[{opt["name"]}]','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger ot33_input set {code}'},'hoverEvent':{'action':'show_text','contents':{'text':opt['effect']+'\n'+', '.join(opt['conditions'])+'\nReview only until authenticated host confirms.'}}}
                menu.append(f'execute if score @s owzp_lv matches {lv}.. run '+tell(item))
                requests.append(f'execute if score @s owzp_lv matches {lv}.. if score @s ot33_input matches {code} run return run '+fn('stamp/'+str(code)))
                put('stamp/'+str(code),*local,guard(f'score @s owzp_lv matches {lv}..'),guard('score @s ot33_available matches 1..9'),'execute if score @s ot33_pending matches 1.. run return 0','scoreboard players operation @s ot33_p_rev = @s ot33_revision','scoreboard players operation @s ot33_p_class = @s owzp_class','scoreboard players operation @s ot33_p_lv = @s owzp_lv','scoreboard players operation @s ot33_p_realm = @s owz_realm','scoreboard players operation @s ot33_p_leave = @s ot33_leave',f'scoreboard players set @s ot33_pending {code}',tell({'text':'Talent choice requested; no points or effects changed until native acknowledgement.','color':'yellow'}),'return 1')
        put('menu/'+role.lower(),*menu,'return 1');put('request/'+role.lower(),*requests,'return 0')
    put('tick',*tick,'scoreboard players reset @a[scores={ot33_input=1..}] ot33_input')
    for n in ('load','tick'):f[f'data/minecraft/tags/function/{n}.json']=js({'values':[NS+':'+n]})
    f['pack.mcmeta']=js({'pack':{'pack_format':48,'description':'OFF stage33 alternate 9-point talent request menu; no mutations'}})
    f['origins-stage33-talent-menu.json']=js({'schema':'origins/stage33-nine-point-menu/1','previousStage':STAGE,'geometry':GEO,'treeSource':h(source),'choices':orders,'nativeHostMounted':False,'mutationAuthority':False,'requiresIndependentChoiceAck':True,'legacyWriterMustBeDisabled':True,'guardianReserved':True})
    need(len(orders)==90,'exact 90 choice roster')
    allcmd='\n'.join(v for k,v in f.items() if k.endswith('.mcfunction'))
    need(not re.search(r'scoreboard players (?:set|add|remove|reset|operation) @s owzp_(?:pt|xp|lv|t\d+)',allcmd) and 'scoreboard players set #native_host ot33_host 1' not in allcmd and 'effect give' not in allcmd,'unauthorized gameplay mutation')
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();v=build();a.out.open('xb').write(v);print(h(v))
