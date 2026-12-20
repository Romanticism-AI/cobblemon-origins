"""Read-only named talent inspection in the exact current OFF talent member."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
PIN='5628e6cc1bfcb7762f89e199a3c47067d1c02b8fef25da9750c1f1a59ba18859'
MENU='data/origins_canonical_talents/function/menu.mcfunction'
# The exact branch letters and descriptions come from their respective
# private optional trial documents, not an inferred production mapping.
TRIALS={
 1:{2:('Braced Guard','Resistance I 60t / 180t recovery','Ready Guard','Resistance I 40t / 160t recovery')},
 2:{4:('Shortstep','0.625-block clear sidestep / 55t recovery','Longstep','1-block clear sidestep / 90t recovery')},
 3:{2:('Piercing Aim','5 nominal practice damage / 180t recovery','Measured Recovery','4 nominal; 150t recovery on impact, 180t on miss')},
 4:{2:('Long Focus','22 half-block ray samples; nominal 2','Condensed Pulse','13 samples; nominal 5')},
 5:{4:('Shelter Aftercare','consenting wounded ally; Resistance I 40t, 200t recovery','Steady Hands','same successful aid, 150t recovery')},
 6:{2:('Anchored Heel','Brace +8t','Outrider Call','Shield Challenge +1 block'),
    4:('Watchful Link','Guard Link +1 block','Shelter Keeper','Shelter Pulse +8t'),
    7:('Front Rampart','Hold the Line 30% frontal only','Crossguard','Guard Link cooldown -40t'),
    10:('Keepsake Shield','Shelter Pulse cooldown -60t','Measured Challenge','Shield Challenge +8t')},
}
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def say(parts):return 'tellraw @s '+json.dumps(parts,separators=(',',':'),ensure_ascii=False)
def inspection():
    out=[say({'text':'Private talent designs below are previews only. No effect is enabled by this menu.', 'color':'yellow'})]
    for role,choices in sorted(TRIALS.items()):
        for level,(a,ad,b,bd) in sorted(choices.items()):
            parts=[{'text':f'Lv{level} preview: ','color':'gray'},
                {'text':f'A · {a}','color':'gold'},{'text':' — '+ad+'; ','color':'white'},
                {'text':f'B · {b}','color':'gold'},{'text':' — '+bd,'color':'white'}]
            out.append(f'execute if score @s owzp_class matches {role} run '+say(parts))
        reserved=[level for level in (2,4,7,10) if level not in choices]
        if reserved:
            levels=', '.join(str(v) for v in reserved)
            out.append(f'execute if score @s owzp_class matches {role} run '+say({'text':f'Lv {levels}: names and effects remain unresolved; existing A/B storage only.','color':'gray'}))
    return out
def build(raw):
    need(sha(raw)==PIN,'Exact previously integrated Talents required')
    with ZipFile(BytesIO(raw)) as z:files={k:z.read(k) for k in z.namelist()}
    prior=dict(files);lines=files[MENU].decode().splitlines()
    need(lines[0].startswith('tellraw @s ') and 'no combat effects' in lines[0] and lines[-1]=='return 1','Unexpected exact menu')
    # Insert information only, then keep every original button, point,
    # level, request, saved choice and eligibility command byte-exact.
    files[MENU]=('\n'.join(lines[:2]+inspection()+lines[2:])+'\n').encode()
    need(set(prior)==set(files) and [k for k in prior if prior[k]!=files[k]]==[MENU],'Non-menu change')
    meta={'schema':'origins/named-optional-talent-inspection/1','base':PIN,'onlyChangedFunction':MENU,
          'mappedRoleLevelPairs':sum(len(v) for v in TRIALS.values()),'newEffects':False,'newChoices':False,'defaultOff':True}
    files['origins-named-talent-inspection.json']=(json.dumps(meta,indent=2,sort_keys=True)+'\n').encode()
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();raw=build(a.base.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
