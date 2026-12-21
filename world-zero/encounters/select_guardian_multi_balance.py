"""Transparent diagnostic ranking, not approval; no native writes."""
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path

def penalty(row,n):
    p=F(row['humanPair'],n);median=row['medianTurns'];censored=F(row.get('censored',0),n)
    # Winning sample center 72%; large penalties for access floor and
    # unresolved battles; smaller penalty for excessive win ceiling.
    return (4*max(F(0),F(1,4)-p)+2*max(F(0),p-F(19,20))
            +abs(p-F(18,25))+F(1,4)*max(0,3-median)
            +F(3,20)*max(0,median-10)+2*censored)

def require(ok,msg):
    if not ok:raise ValueError(msg)

def select(report):
    require(report['candidateOnly'] is True and report['authorization'] is False,'review-only report required')
    n=report['seedsPerPair'];require(isinstance(n,int) and n>=32,'sample too small')
    groups=defaultdict(list)
    for row in report['sites']:
        choices=row['choices'];require(len(choices)==4,'require four same-realm choices')
        require(all(sum(choice[k] for k in ('humanPair','wildPair','tie','censored'))==n for choice in choices),'mismatched outcome counts')
        score=sum((penalty(c,n) for c in choices),F())/len(choices)
        require(not any(v==row['variant'] for _,v in groups[row['site']]),'duplicate variant')
        groups[row['site']].append((score,row['variant']))
    selected={};scores={}
    for site,rows in groups.items():
        # If exactly tied, preserve the unchanged canonical proposal.
        selected[site]=min(rows,key=lambda t:(t[0],t[1]!='canonical-proposal',t[1]))[1]
        scores[site]={v:float(s) for s,v in sorted(rows)}
    return selected,scores

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--study',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();selected,scores=select(json.loads(a.study.read_bytes()))
    with a.out.open('x') as f:json.dump(selected,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(scores,indent=2,sort_keys=True))
