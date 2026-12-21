"""Exact realm/family source and stage33 physical roster concordance."""
from pathlib import Path
from hashlib import sha256
import csv,json,re,sys,collections
PIN='0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1'
POLICY='1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296'
def verify(tsv,policy,java):
    assert sha256(tsv.read_bytes()).hexdigest()==PIN and sha256(policy.read_bytes()).hexdigest()==POLICY
    m={(r['realm'],r['family']):r for r in csv.DictReader(tsv.open(),delimiter='\t')}
    p=json.loads(policy.read_bytes());expected={r['slot']:m[r['realm'],r['family']]['temperament'].upper() for r in p['slots']}
    actual=dict(re.findall(r'Map\.entry\("([^"]+)",Kind\.([A-Z]+)\)',java.read_text()))
    assert actual==expected and len(actual)==50
    return dict(source=PIN,policy=POLICY,counts=dict(collections.Counter(expected.values())),slots=expected,
       actualBehavior={'PASSIVE':'private ambient cry only','SKITTISH':'one exact dry in-bed cardinal step when physically possible, otherwise warning only','DEFENSIVE':'two genuine same-actor nonlethal direct hits, self Resistance I 40t','AGGRESSIVE':'20 contiguous warned close contact ticks, one native mob attack max 1 raw HP, cooldown120t and player minimum 8HP'},
       stockPathingOrNaturalBehaviorProvenInClient=False,noCapture=True,runtimeApproved=False,registered=False)
if __name__=='__main__':print(json.dumps(verify(*map(Path,sys.argv[1:])),indent=2))
