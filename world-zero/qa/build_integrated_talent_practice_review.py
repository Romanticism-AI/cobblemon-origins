"""Exact V6 successor: named talent menu and five role-specific private practices."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'combat')]
from named_talent_review import build as names
from check_pack_set import inspect
BASE='5a992e0ca9cbf805c797601e5daf38027e6bb15888d369a7368d1f30bde58163'
CORE='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
TALENT='ORIGINS-Canonical-Talents-OFF.zip'
DRILLS='ORIGINS-Canonical-Drills-OFF.zip'
DRILL_PIN='4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291'
TRIAD='4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d'
PRIEST='1cff9d9429a4c2bdc22cbc14c0d329ade17676d88410a5cff2f0138b05df08a8'
ROGUE='a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a'
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def integrate(base,triad,priest,rogue,core,out):
    need((sha(base),sha(triad),sha(priest),sha(rogue),sha(core.read_bytes()))==(BASE,TRIAD,PRIEST,ROGUE,CORE),'unreviewed exact talent inputs')
    with ZipFile(BytesIO(base)) as z:
        previous=json.loads(z.read('Compatibility-Proof.json'))
        packs={Path(n).name:z.read(n) for n in z.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
    need(len(packs)==20 and sha(packs[DRILLS])==DRILL_PIN,'wrong V6 practice peer')
    prior={k:sha(v) for k,v in packs.items()}
    # The historical practice merge replaces only six reviewed original
    # shared/role files and previously-added private commands. Do not widen
    # the real training arena, authority or ordinary combat behavior.
    with ZipFile(BytesIO(packs[DRILLS])) as a,ZipFile(BytesIO(triad)) as b:
        need(set(a.namelist())<=set(b.namelist()),'old practice file disappeared')
        changed={Path(n).name for n in a.namelist() if a.read(n)!=b.read(n)}
        need(changed=={'impact.mcfunction','load.mcfunction','disarm.mcfunction','1.mcfunction','3.mcfunction','4.mcfunction','status.mcfunction'},'unexpected practice source delta')
    packs[TALENT]=names(packs[TALENT]);packs[DRILLS]=triad
    packs['ORIGINS-Private-Priest-Aid-Talent-OFF.zip']=priest
    packs['ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip']=rogue
    after={k:sha(v) for k,v in sorted(packs.items())}
    need(len(packs)==22 and {k for k in prior if after[k]!=prior[k]}=={TALENT,DRILLS},'unexpected replacement')
    with TemporaryDirectory() as d:
        paths=[]
        for k,v in sorted(packs.items()):
            p=Path(d)/k;p.write_bytes(v);paths.append(p)
        f,t,r=inspect([core,*paths])
    report={'schema':'origins/integrated-talent-practice-review/1','predecessor':BASE,'geometry':previous['geometry'],
       'members':after,'packCount':22,'unchangedMembers':18,'namedRoleLevelPairs':9,
       'privatePracticeRoles':['Warrior','Rogue','Hunter','Mage','Priest'],'nativeGuardianStillClosed':True,
       'staticCommands':{'functions':f,'functionTags':t,'references':r},
       'newEffectsInActualCombat':False,'privatePracticeInitiallyOff':True,'nativeGameplayVerifiedForThisIntegration':False}
    with ZipFile(out,'x') as z:
        def write(n,v):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for n,v in sorted(packs.items()):write('REVIEW_ONLY/'+n,v)
        write('Compatibility-Proof.json',json.dumps(report,sort_keys=True,indent=2).encode()+b'\n')
        write('README.txt',b'OFF named talent and practice-only compatibility review. No install or native player.\n')
    return {'archive':sha(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','triad','priest','rogue','core','out'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(integrate(a.base.read_bytes(),a.triad.read_bytes(),a.priest.read_bytes(),a.rogue.read_bytes(),a.core,a.out),indent=2,sort_keys=True))
