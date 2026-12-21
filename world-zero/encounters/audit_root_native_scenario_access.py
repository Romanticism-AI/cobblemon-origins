"""All 90 exact linked roots, natural moves and stock bundled engine metadata."""
from argparse import ArgumentParser
from collections import Counter
from io import BytesIO
import json,re,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from simulate_guardian_multi import CATALOG,JAR,SHOWDOWN,sha,need,norm
from rooted_guardians import native_index
LEVELS=tuple(range(1,11))
def audit(catalog,jar,node):
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact root/native sources')
    roots=json.loads(catalog.read_bytes())['registry'];need(len(roots)==90,'require all 90 exact roots')
    idx=native_index(jar); rows=[];allmoves=set()
    with ZipFile(jar) as z:
        nested=z.read('data/cobblemon/showdown.zip');need(sha(nested)==SHOWDOWN,'wrong exact bundled engine')
        for r in roots:
            d=json.loads(z.read(idx[norm(r['species'])]))
            learnt=[]
            for entry in d['moves']:
                a,sep,b=entry.partition(':')
                if sep and a.isdigit() and 1<=int(a)<=10:
                    need(re.fullmatch('[a-z0-9]+',b) is not None,'unexpected natural move ID')
                    learnt.append(dict(level=int(a),move=b));allmoves.add(b)
            rows.append(dict(root=r['id'],species=r['species'],role=r['class'],types=r['types'],realms=r['realms'],
                             nativeNaturalAtMost10=sorted(learnt,key=lambda x:(x['level'],x['move']))))
    with TemporaryDirectory() as tmp:
        p=Path(tmp)
        with ZipFile(BytesIO(nested)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine archive')
            z.extractall(p)
        inp=p/'moves.json';inp.write_text(json.dumps(dict(uniqueMoves=sorted(allmoves))))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_suffix('.cjs')),str(p),str(inp)],text=True,timeout=100))
    meta=result['moves']
    def categories(moves):
        ordinary=[];past=[];conditional=[];status=[];unknown=[]
        for name in moves:
            m=meta[name]
            if not m['exists']:unknown.append(name);continue
            if m['category']=='Status':status.append(name);continue
            # An immediately selectable conventional damage move is not
            # necessarily effective against a given target. Dynamic, fixed,
            # self-destructive and OHKO moves are separate conservative bins.
            if m['basePower']>0 and not any((m['dynamic'],m['damage'],m['damageCallback'],m['selfdestruct'],m['ohko'])):
                (ordinary if m['isNonstandard'] is None else past).append(name)
            else:conditional.append(name)
        return dict(ordinaryDirect=ordinary,nonstandardDirect=past,conditionalDamage=conditional,status=status,unavailableInEngine=unknown)
    for r in rows:
        by={}
        for level in LEVELS:
            moves=sorted({x['move'] for x in r['nativeNaturalAtMost10'] if x['level']<=level})
            by[str(level)]=categories(moves)
        r['levels']=by
    summary={}
    for level in LEVELS:
        no_direct=[r['root']+':'+r['species'] for r in rows if not r['levels'][str(level)]['ordinaryDirect']]
        no_any=[r['root']+':'+r['species'] for r in rows if not any(r['levels'][str(level)][k] for k in ('ordinaryDirect','nonstandardDirect','conditionalDamage'))]
        no_ordinary_by_role=Counter(r['role'] for r in rows if not r['levels'][str(level)]['ordinaryDirect'])
        summary[str(level)]=dict(noOrdinaryDirectRoots=no_direct,noEngineDamageMovesRoots=no_any,noOrdinaryByRole=dict(no_ordinary_by_role))
    return dict(schema='origins/all90-native-root-scenario-access-audit/1',catalogSha256=CATALOG,cobblemonSha256=JAR,
                showdownSha256=SHOWDOWN,nodeVersion=result['nodeVersion'],rootCount=90,levels=LEVELS,
                moveMetadata=meta,summary=summary,rows=rows,actualNativeGame=False,approval=False)
def semantic_digest(a):
    stable={k:a[k] for k in ('schema','catalogSha256','cobblemonSha256','showdownSha256','rootCount','levels','moveMetadata','summary','rows')}
    return sha(json.dumps(stable,sort_keys=True,separators=(',',':')).encode()+b'\n')

def compact(a,raw):
    out=dict(schema='origins/native-root-scenario-allowlist-audit/1',fullAuditSha256=sha(raw),
             auditSemanticSha256=semantic_digest(a),catalogSha256=a['catalogSha256'],cobblemonSha256=a['cobblemonSha256'],
             showdownSha256=a['showdownSha256'],rootCount=90,
             rows=[dict(root=r['root'],species=r['species'],role=r['role'],
                        naturalNoDamageThrough10=not any(r['levels']['10'][k] for k in ('ordinaryDirect','nonstandardDirect','conditionalDamage')),
                        noOrdinaryDirectAt=sorted(int(l) for l,v in r['levels'].items() if not v['ordinaryDirect']),
                        naturalMoves=r['nativeNaturalAtMost10']) for r in a['rows']],
             proposals=[dict(root='F003',species='Magikarp',role='Warrior',naturalStatus='splash',temporaryStockMove='tackle',currentPp=5),
                        dict(root='F007',species='Abra',role='Mage',naturalStatus='teleport',temporaryStockMove='confusion',currentPp=2)],
             actualApproval=False,actualNativeRuntime=False)
    return json.dumps(out,sort_keys=True,separators=(',',':')).encode()+b'\n'

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--summary-out',type=Path);a=p.parse_args()
    result=audit(a.catalog,a.jar,a.node)
    with a.out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    if a.summary_out:
        with a.summary_out.open('xb') as f:f.write(compact(result,a.out.read_bytes()))
    for l,s in result['summary'].items():print(l,len(s['noOrdinaryDirectRoots']),s['noEngineDamageMovesRoots'])
