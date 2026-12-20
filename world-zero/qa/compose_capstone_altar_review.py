"""Exact optional new ritual-contact proposals, never approved egg authority."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,merge,zip_item
BASE='14d84b99ecead92404c1292e614bf1c5a824da6d666ff849c783a5c315cce021'
SITES={
 'whiteout':('region/r.-2.-5.mca','b787ca91ab11a6fddb438ea71f7307d6879ca7fa832988df5cd0a0fdd6e1a6c0',
             '403f884d04f57f72059ce3c789b79e0ea56061857d794e78567a69951db35947',37),
 'thunderhead':('region/r.3.-2.mca','992b9dd4293240e02878f2da1148b1650fb3086d6eeab02832577ace41ad1002',
                'e8096677d259fa4ad00ec8251051e495268d264af2117fea1a49a83d8171d4e3',30)}
def compose(base,inputs,out):
    verify(base,BASE);need(set(inputs)==set(SITES),'wrong proposal set')
    with ZipFile(base) as b:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions'];replace={};report={}
        for key,(n,prior,pin,delta) in SITES.items():
            a,c=inputs[key];verify(a,prior);verify(c,pin)
            with ZipFile(a) as z,ZipFile(c) as q:
                blob,proof=merge(n,z.read(n),b.read(n),q.read(n),(delta,0))
            replace[n]=blob;rows[n]['sha256']=sha(blob);rows[n]['dry_blocks']+=delta
            report[key]={'proposal':pin,'priorChamberReview':prior,'region':n,**proof,'eggAuthorityApproved':False}
        m['dry_blocks']=sum(v['dry_blocks'] for v in rows.values())
        m['composition']={'parent':BASE,'capstoneAltarProposals':report,'visualApproval':False,'runtimeVerified':False,'actualEggPlaced':False}
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,replace[n] if n in replace else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Whiteout and Thunderhead inert, unapproved ritual-location proposals. No egg or play.\n')
    return {'archive':sha(out.read_bytes()),'regions':len(rows),'unchangedRegions':len(rows)-len(replace),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],'proposals':report,'runtimeVerified':False,'nativeClient':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','whiteout_prior','whiteout','thunderhead_prior','thunderhead','out'):p.add_argument(k,type=Path)
 a=p.parse_args();print(json.dumps(compose(a.base,{'whiteout':(a.whiteout_prior,a.whiteout),'thunderhead':(a.thunderhead_prior,a.thunderhead)},a.out),indent=2,sort_keys=True))
