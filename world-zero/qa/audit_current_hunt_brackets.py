"""Measure current candidate hunt pacing against exact signed realm campaign milestones.

Home distances are projections, not a station-to-station route or live spawn/XP evidence.
Only physically measured known stands are counted, never inferred from species registry.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'atlas'),str(ROOT/'continental'),str(ROOT/'platform'),str(ROOT/'wildlife'),str(ROOT/'economy')]
from pooled_native_route_graph import PooledNativeRouteGraph
from three_realm_habitat_atlas import HABITATS
from broad_landforms_review_atlas import HUNTS
from realm_access_atlas import AUTHORED_ACCESS
from audit_expanded_runtime_block_contracts import CANDIDATES,need,COOK_REVISIONS
from frostpine_starter_habitats import SITES as FROST
from zapdos_field_ledger import LEDGER
from outwash_starter_habitats import SITES as OUTWASH
from kettlecut_private_habitats import SITES as KETTLE
from quarry_ashlee_habitat import STAND as ASHLEE
from ember_private_pilot import STAND as NUMEL
from canonical_hunt_pilot import STAND as SWINUB
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
LEVEL=re.compile(r'Lv(\d+)')
def markers(extended=False,revision=None):
    rows=[]
    for r in (*AUTHORED_ACCESS,*HUNTS,*HABITATS):
        if r.get('category')!='hunt_candidate':continue
        m=LEVEL.search(r['detail'])
        if m:rows.append((r['realm'],r['name'],tuple(r['feet']),int(m.group(1)),'candidate'))
    for realm,sites in (('articuno',FROST),('articuno',KETTLE),('moltres',OUTWASH)):
        for v in sites.values():
            rows.append((realm,v.get('site',v.get('label',v['species'])),tuple(v['stand']),v['level'],'previous_field_candidate'))
    rows.extend((('articuno','Frostpine Swinub',tuple(SWINUB),3,'signed_observation'),
                 ('moltres','Ember Scrape Numel',tuple(NUMEL),2,'signed_observation'),
                 ('moltres','Haul Basin Cyndaquil',tuple(ASHLEE),5,'previous_field_candidate')))
    for v in LEDGER[:2]:
        rows.append(('zapdos',v.get('name',v.get('site',v.get('label',v.get('species',v.get('root','Field site'))))),tuple(v['stand']),v['level'],'previous_field_candidate'))
    rows.extend((
        ('articuno','Hangingwater Hoothoot receiver',(-1669,100,-1624),4,'current_signed_candidate'),
        ('articuno','Split Icewash Bergmite observation',(-1864,116,-1828),6,'current_signed_candidate'),
        ('moltres','Slatejaw Gully',(-766,134,2292),8,'candidate')))
    if extended:
        source=ROOT/'qa/evidence/Twelve-Fields-Late-Hunt-Selectivity.json'
        need(sha256(source.read_bytes()).hexdigest()=='44f614e3644b32af880be86a4716f4c54e66d7517ac2ce87be0966896ad1bb38','historical site survey drift')
        d=json.loads(source.read_bytes())
        extra=[(v['realm'],v['site'],tuple(v['stance']),v['specimenLevel'],'earlier_survey_recheck') for v in d['surveyStances']]
        extra.extend(('zapdos',v['zone'],tuple(v['watch']),v['level'],'previous_no_player_site') for v in d['futureHostGroup']['specimens'])
        from slagveil_private_habitat import STAND as SLAG
        extra.append(('moltres','Slagveil Talus',tuple(SLAG),8,'previous_field_candidate'))
        seen={(r[0],r[2]) for r in rows}
        for row in extra:
            if (row[0],row[2]) not in seen:rows.append(row);seen.add((row[0],row[2]))
    if revision=='physical-starter-combined':
        rows.extend((('zapdos','Leegrass Moss Seam restored', (749,72,403),2,'current_authored_candidate'),
                     ('moltres','Split Weir Silt Verge restored',(-843,93,685),1,'current_authored_candidate')))
    return rows
def audit(world,signed,revision,extended=False):
    need(sha256(signed.read_bytes()).hexdigest()==SIGNED,'wrong signed milestones')
    waypoints=json.loads(signed.read_bytes())['candidateWaypoints']
    if revision in COOK_REVISIONS:
        from verify_regional_cook_footprint_routes import CookRouteGraph
        g=CookRouteGraph(world)
    else:g=PooledNativeRouteGraph(world,CANDIDATES[revision])
    result={}
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in waypoints if w['realm']==realm]
        home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary')
        milestones={w['level']:w for w in r if w['category']=='dungeon'}
        rows=[(n,p,l,s) for a,n,p,l,s in markers(extended,revision) if a==realm]
        targets={p for _,p,_,_ in rows}|{tuple(w['feet']) for w in milestones.values()}
        d=g.distances(home,targets,allow_missing=True)
        for level,w in milestones.items():need(d[tuple(w['feet'])]==w['steps_from_sanctuary'],'signed milestone distance changed')
        bounds=[0]+[d[tuple(milestones[l]['feet'])] for l in (3,6,10)]
        bands=[]
        for i,label in enumerate(('starter','middle','late')):
            low,high=bounds[i:i+2]; entries=sorted(({'name':n,'feet':p,'level':l,'status':s,'homeDryEdges':d[p]} for n,p,l,s in rows if p in d and low<d[p]<=high),key=lambda x:x['homeDryEdges'])
            points=[low,*sorted({e['homeDryEdges'] for e in entries}),high]
            gaps=[{'fromHomeDryEdges':a,'toHomeDryEdges':b,'projectedGap':b-a} for a,b in zip(points,points[1:])]
            bands.append({'band':label,'homeDistanceInterval':[low,high],'knownSites':entries,'largestProjectionGap':max(gaps,key=lambda x:x['projectedGap'])})
        result[realm]={'signedMilestones':bounds,'bands':bands,
            'unreachableOrSupersededCandidateStands':[{'name':n,'feet':p,'level':l,'status':s} for n,p,l,s in rows if p not in d],
            'candidateStandsBeyondLastMilestone':[{'name':n,'feet':p,'level':l,'homeDryEdges':d[p]} for n,p,l,s in rows if p in d and d[p]>bounds[-1]]}
    return {'schema':'origins/assembled-hunt-pacing-offline/1','geometry':CANDIDATES[revision],
        'actualWorldRouteMeasurement':True,'extendedHistoricalSurveyRechecked':extended,'projectionNotDirectRoute':True,'nativeSpawningVerified':False,
        'actualLevelingOrXPVerified':False,'realms':result}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','signed','out'):p.add_argument(n,type=Path)
    p.add_argument('--revision',choices=CANDIDATES,required=True);p.add_argument('--extended',action='store_true');a=p.parse_args()
    with a.out.open('x') as f:json.dump(audit(a.world,a.signed,a.revision,a.extended),f,indent=2);f.write('\n')
