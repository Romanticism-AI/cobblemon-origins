"""Reject overlap and preserve newly authored packets in real exact native rooms."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from compose_dungeon_identity_review import *
def main(a):
    verify(a.original,ANCESTOR);verify(a.base,BASE)
    paths={k:getattr(a,k) for k in ROOMS}
    preserved=0;replaced=0
    with ZipFile(a.original) as o,ZipFile(a.base) as b:
        for key,(pin,n) in ROOMS.items():
            verify(paths[key],pin)
            with ZipFile(paths[key]) as z:variant=z.read(n)
            orig,base=o.read(n),b.read(n)
            out,report=merge(n,orig,base,variant,DELTA[key])
            p,c,r=map(records,(orig,base,variant));merged=records(out)
            edits={i for i in r if p[i]!=r[i]}
            assert all(merged[i]==c[i] for i in c if i not in edits)
            preserved+=report['preservedBasePackets'];replaced+=report['changedPackets']
            # Simulate a separate edit of the same native packet before the merge.
            i=next(iter(edits));bad=dict(c);bad[i]=r[i]
            try:merge(n,orig,rebuild_region(base,bad),variant,DELTA[key])
            except ValueError as e:assert 'conflict' in str(e)
            else:raise AssertionError('Accepted overlapping packet edit: '+key)
            try:merge(n,orig,base,variant,(DELTA[key][0]+1,DELTA[key][1]))
            except ValueError as e:assert 'delta' in str(e)
            else:raise AssertionError('Accepted wrong exact delta: '+key)
    print(f'All {len(ROOMS)} real room packet merges, {preserved} unaffected packets, {replaced} reviewed packets, 18 negative controls PASS')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','base',*ROOMS):p.add_argument(k,type=Path)
    main(p.parse_args())
