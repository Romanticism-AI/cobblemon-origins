"""Read a stopped Vanilla survey fixture's persisted scoreboard, never boot it."""
from hashlib import sha256
from gzip import decompress
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'platform'))
from save_evidence import NBT

def audit(save,receipt):
    report=json.loads(receipt.read_text())
    check=report['checks']['outwashMaintenance']
    if not report['passes'] or not check['persistentFiledAfterReconnect']:
        raise ValueError('native result did not complete')
    raw=save.read_bytes()
    board=NBT(decompress(raw)).root()
    scores={(r['Name'],r['Objective']):r['Score'] for r in board['data']['PlayerScores']}
    if scores.get(('QAMoltres','oows_done'))!=1 or scores.get(('#armed','oows_ctl'))!=0:
        raise ValueError('completion not persisted or private gate left armed')
    if any(('QAMoltres',o) in scores for o in ('oows_age','oows_low','oows_high','oows_lstamp','oows_dstamp')):
        raise ValueError('transient draft leaked into stopped save')
    wanted={'owz_realm':3,'owpa_home':3,'owzp_class':4,'owzp_lv':1,'owzp_xp':0,'owpa_slot1':1}
    if any(scores.get(('QAMoltres',o))!=v for o,v in wanted.items()):
        raise ValueError('persistent canonical profile differs')
    return {'saveSha256':sha256(raw).hexdigest(),'nativeReceiptSha256':sha256(receipt.read_bytes()).hexdigest(),
            'filed':1,'privateGateDisarmed':True,'noTransientDraft':True,'profile':wanted,
            'readMethod':'local offline gzip NBT from stopped fixture; no second boot'}

if __name__=='__main__':print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=2))
