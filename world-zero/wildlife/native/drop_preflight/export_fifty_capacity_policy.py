"""Exact 153 candidate descriptors, 90 family rows and 50 scoped slots.
No catalog or runtime approval is inferred by exporting native stack shapes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
WORLD=Path(__file__).resolve().parents[3];sys.path[:0]=[str(WORLD/'wildlife'/'renewable_population'),str(WORLD/'wildlife')]
from reward_outbox import source_book,encoded
from fifty_scope import ARCHIVE,STAGE,PACKSET,POLICY,read_policy
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
def export(catalog,path):
    if sha256(catalog).hexdigest()!=CATALOG:raise ValueError('wrong exact StageII')
    policy,_,rows=source_book(catalog);slots,_=read_policy(path);items={};families={}
    for row in rows:
        ids=[]
        for d in row['drops']:
            item=d['itemIdentity'];v=d['nativeStack']
            if item in items and items[item]!=v:raise ValueError('native descriptor alias')
            items[item]=v;ids.append(item)
        families[row['family']]={'species':row['species'],'identities':sorted(ids)}
    if len(items)!=153 or len(families)!=90 or len(slots)!=50:raise ValueError('incorrect exact stage33 proposal roster')
    return (encoded({'schema':'origins/fifty-drop-capacity-off/1','geometry':ARCHIVE,'stage':STAGE,'packset':PACKSET,'slotPolicy':POLICY,'lootPolicy':policy,'catalog':CATALOG,'families':families,'items':items,'slots':{k:{'family':s.family,'realm':s.realm,'species':s.species} for k,s in slots.items()},'nativeApproval':False})+'\n').encode('ascii')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('slots',type=Path);p.add_argument('out',type=Path);a=p.parse_args();v=export(a.catalog.read_bytes(),a.slots);a.out.open('xb').write(v);print(sha256(v).hexdigest())
