"""Annotate exact physical atlas with independently reviewed 72 Woodland placements.
Positions are preserved in later visual candidate; no spawn is asserted active."""
from pathlib import Path
from argparse import ArgumentParser
import json
from collections import Counter
import macro_landmass_atlas as m
BASE='fd1802ed272ee62612bb59ca4673a0039fc6afccdc2ba9b51621d710f209e699'
POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
STATIC='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE'
def build(base,policy,out):
    m.atlas.verify(base,BASE);m.atlas.verify(policy,POLICY)
    d=m.read_doc(base);r=json.loads(policy.read_bytes());rows={p['slot']:p for p in r['rows']}
    m.need(len(rows)==72 and r['staticGroundCandidates']==40 and r['heldBeds']==32 and r['nativeActivation'] is False,'exact physical review')
    actual={k:Counter() for k in ['Articuno','Zapdos','Moltres']};safe=Counter()
    for p in d['access']:
        if not p.get('slot'):continue
        q=rows.pop(p['slot']);m.need(p['bed']==q['bed'] and p['feet']==q['observer'] and p['realm']==q['realm'].lower() and q['nativeActivation'] is False,'candidate physical position mismatch')
        original=p['species'];new=q['species'].split(':')[1].replace('_',' ').title()
        if original!=new and p['name'].endswith(' '+original):p['name']=p['name'][:-(len(original)+1)]+' · '+new
        p['species']=new;p['level']=q['level'];p['milestone']=q['regionalMilestoneFloor'];p['candidateStatus']='static' if q['disposition']==STATIC else 'held'
        p['detail']=f"Lv {q['level']} · {q['canonicalPlacement']['temperament'].title()} · {q['canonicalPlacement']['niche']} · "+('Ground geometry validated; native enrollment candidate only.' if p['candidateStatus']=='static' else 'HELD: '+'; '.join(q['holds'])+'.')+' No active spawn.'
        actual[q['realm']][str(q['level'])]+=1
        if p['candidateStatus']=='static':safe[q['realm']]+=1
    m.need(not rows and {k:dict(v) for k,v in actual.items()}==r['levelDistribution'] and sum(safe.values())==40,'candidate review coverage')
    d['huntDistribution']={k:dict(v) for k,v in actual.items()};d['populationReview']={'sourceSha':POLICY,'sourceGeometry':r['geometry'],'positions':72,'staticCandidates':40,'held':32,'nativeActive':0,'staticByRealm':dict(safe)}
    raw=base.read_text();a='const DATA=';b=';\nconst Q=';prefix,tail=raw.split(a,1);_,suffix=tail.split(b,1)
    raw=prefix+a+json.dumps(d,separators=(',',':')).replace('</','<\\/')+b+suffix
    raw=raw.replace('<div class="bar" id="bands"></div>','<div class="bar" id="bands"></div><div class="bar" id="huntstatus" style="margin-top:6px"></div><p class="small">40 candidatos terrestres · 32 en revisión · 0 activos</p>')
    raw=raw.replace("band=null,query=''","band=null,huntStatus=null,query=''")
    raw=raw.replace("kinds.has(p.category)&&","kinds.has(p.category)&&(!huntStatus||(p.slot&&p.candidateStatus===huntStatus))&&")
    raw=raw.replace("p.category==='hunt_candidate'?'#e8c88c'","p.category==='hunt_candidate'?(p.candidateStatus==='held'?'#8996a2':'#e8c88c')")
    raw=raw.replace("pts.filter(p=>p.slot).length+' hunt beds'","pts.filter(p=>p.slot).length+' hunt beds · '+pts.filter(p=>p.candidateStatus==='static').length+' static / '+pts.filter(p=>p.candidateStatus==='held').length+' held'")
    raw=raw.replace("p.slot?(number(p.steps)+' dry steps · '","p.slot?(number(p.steps)+' dry steps · '+(p.candidateStatus==='held'?'HELD · ':'STATIC CANDIDATE · ')")
    raw=raw.replace("+lv>=a&&+lv<a+3","+lv>=a&&+lv<(a===7?11:a+3)").replace("(Lv 1–3 / 4–6 / 7–9)","(Lv 1–3 / 4–6 / 7–10)")
    raw=raw.replace("band=null;for(const b of Q('#bands')","band=null;huntStatus=null;for(const b of Q('#huntstatus').children)b.setAttribute('aria-pressed',b.dataset.status==='all');for(const b of Q('#bands')")
    insert="""for(const [key,value,label] of [['all',null,'All physical sites'],['static','static','Static candidates'],['held','held','Held sites']]){const b=button(label,()=>{huntStatus=value;for(const v of Q('#huntstatus').children)v.setAttribute('aria-pressed',v===b);update();});b.dataset.status=key;b.setAttribute('aria-pressed',value===null);Q('#huntstatus').append(b);}
"""
    pos=raw.index("for(const [key,value] of [['all',null],['1–3'")
    raw=raw[:pos]+insert+raw[pos:]
    out.write_text(raw)
    return d['populationReview']|{'newLevelDistribution':d['huntDistribution'],'visualApproval':False,'runtimeActivated':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','policy','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
