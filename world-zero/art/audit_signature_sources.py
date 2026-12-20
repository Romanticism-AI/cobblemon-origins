"""Exact catalog source candidates; neither art approval nor runtime coverage."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
from hashlib import sha256
import ast,json,re,subprocess

PIN='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
def slug(s):return re.sub('[^a-z0-9]+','_',s.casefold().replace("'","").replace('’','')).strip('_')
def walk(value):
    if isinstance(value,dict):
        yield value
        for child in value.values():yield from walk(child)
    elif isinstance(value,list):
        for child in value:yield from walk(child)
def inventory(repo,catalog):
    if sha256(catalog).hexdigest()!=PIN:raise ValueError('Wrong exact Stage II catalog')
    reg=repo/'world-zero/equipment/signature_equipment_registry.py'
    early=ast.literal_eval(next(n.value for n in ast.parse(reg.read_text()).body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='EARLY' for x in n.targets)))
    raw=json.loads(catalog);pieces={r['id']:[] for r in raw['registry']}
    for r in raw['batch']:
        pieces[r['id']].extend((x['item'],x['slot'],'stage_ii_v022_current_review_row') for x in r['equipment'])
    for f,label,slot,_,status,_,_ in early:pieces[f].append((label,slot,status))
    if len(pieces)!=90 or sum(map(len,pieces.values()))!=106:raise ValueError('Wrong exact named roster')
    def git(*args):return subprocess.check_output(('git','-C',str(repo),*args),text=True).splitlines()
    tracked=set(git('ls-files','--cached','world-zero/art','world-zero/regional'))
    paths=set(git('ls-files','--cached','--others','--exclude-standard','world-zero/art','world-zero/regional'))
    candidates=[]
    for n in sorted(paths):
        p=repo/n
        if p.suffix not in ('.py','.json','.png','.bbmodel') or p.name.startswith(('render_','test_','audit_','archived_')) or not p.exists():continue
        refs=set();blob=p.read_bytes()
        if p.suffix in ('.json','.bbmodel'):
            try:
                for v in walk(json.loads(blob)):
                    f=v.get('family',v.get('id'))
                    name=v.get('item',v.get('name',v.get('label')))
                    if isinstance(f,str) and isinstance(name,str) and re.fullmatch(r'F\d{3}',f):refs.add((f,slug(name)))
            except (ValueError,UnicodeError):pass
        weak=set()
        if p.name in ('pixel_studio_equipment.py','pixel_studio_hero_32.py','manual_pixels.json','manual_source.json','pixels.json'):
            weak=set(re.findall(r'[a-z0-9_]+',blob.decode('utf-8',errors='replace').lower()))
        candidates.append((n,slug(p.stem),slug(p.parent.name),refs,weak,sha256(blob).hexdigest()))
    fam=[]
    for row in raw['registry']:
        f=row['id'];out=[]
        for label,slot,authority in pieces[f]:
            key=slug(label);found=[]
            for n,stem,folder,refs,weak,digest in candidates:
                match=('exact_family_and_label' if (f,key) in refs else
                   'exact_named_path' if stem==key or stem.startswith(key+'_') or stem.startswith('build_'+key) or folder==key or folder.startswith(key+'_') else
                   'named_pixel_reference' if key in weak else None)
                if match:found.append({'path':n,'tracked':n in tracked,'evidence':match,'sourceSha256':digest})
            out.append({'label':label,'slot':slot,'sourceNameStatus':authority,'sourceCandidates':found,'nativeClientApproved':False,'runtimeBindingVerified':False})
        fam.append({'id':f,'species':row['species'],'role':row['class'],'pieces':out})
    rows=[x for f in fam for x in f['pieces']]
    n=sum(bool(x['sourceCandidates']) for x in rows);families=sum(any(x['sourceCandidates'] for x in f['pieces']) for f in fam)
    return {'schema':'origins/signature-art-source-audit/2','catalogSha256':PIN,'registrySha256':sha256(reg.read_bytes()).hexdigest(),
        'scannedHead':git('rev-parse','HEAD')[0],'familyCount':90,'namedPieces':len(rows),'piecesWithSourceCandidates':n,'familiesWithSourceCandidates':families,'unmatchedPieces':len(rows)-n,
        'candidateIsNotQualityApproval':True,'nativeClientApprovedCountClaimed':0,'runtimeBindingCountClaimed':0,'families':fam}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('repo',type=Path);p.add_argument('catalog',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    r=inventory(a.repo,a.catalog.read_bytes())
    with a.out.open('x') as f:json.dump(r,f,sort_keys=True,indent=2,ensure_ascii=False);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k!='families'},sort_keys=True))
