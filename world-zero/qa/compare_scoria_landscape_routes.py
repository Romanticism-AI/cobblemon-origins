"""Recheck every signed broad-review waypoint after adding Scoria terrain."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from compare_landscape_routes import report_for,COMBINED

SCORIA_REVIEW='342eaaef6f64e57a631106181188be6488c4f977fd5d7af68c38504a7e48d861'
ROUTE='4288f7365d12d83980fb1be67eec7549a95bcefffb1e0d602085d66ed37d62b7'

def build(terrain,prior):
    raw=prior.read_bytes()
    if sha256(raw).hexdigest()!=ROUTE:raise ValueError('exact prior broad route comparison required')
    before=json.loads(raw);old=before['candidateWaypoints']
    rows,progression=report_for(terrain,SCORIA_REVIEW,{'waypoints':old})
    changes=[]
    for a,b in zip(old,rows,strict=True):
        if a['realm']!='moltres' and a!=b:raise ValueError('Scoria unexpectedly changes other realm waypoints')
        if a['steps_from_sanctuary']!=b['steps_from_sanctuary']:
            changes.append({'name':a['name'],'realm':a['realm'],'old':a['steps_from_sanctuary'],'new':b['steps_from_sanctuary']})
    return {'schema':'origins/scoria-landscape-route-review/1','baseline':COMBINED,'candidate':SCORIA_REVIEW,'waypointsCompared':len(rows),
            'oldProgression':before['candidateProgression'],'candidateProgression':progression,
            'differences':changes,'candidateWaypoints':rows,'allSignedWaypointsReachable':True,'runtimeVerified':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('terrain','prior','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    with a.output.open('x') as f:json.dump(build(a.terrain,a.prior),f,indent=2);f.write('\n')
