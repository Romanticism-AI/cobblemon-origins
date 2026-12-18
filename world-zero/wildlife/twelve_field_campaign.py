"""Measure actual saved dry paths across the twelve-field campaign, not live progression."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile

from ten_field_coverage import (
  BASE_ATLAS,CAT,REALMS,SEALED,WORLD_EXTENT,distances,exact_graph,pin,supported,trail_summary,
)
from resource_layers import points,validate
from hunt_layers import TWELVE_TERRAIN

ATLAS_PIN='4d3343bb87f5a6e03cecd70bb87e5b8e2ad2435a3870636457cfba41e8ec4d25'


def archive_meta(atlas):
    with ZipFile(atlas) as z:
        names=sorted(z.namelist())
        if names not in (sorted(('index.html','world.js','terrain.png','probe.png')),
                         sorted(('index.html','world.js','terrain.png','probe.png','frostpine.png'))):
            raise ValueError('Foreign atlas member')
        data=z.read('world.js').decode().strip()
        if not data.startswith('window.ORIGINS=') or not data.endswith(';'):
            raise ValueError('Unexpected offline atlas wrapper')
        p=json.loads(data.removeprefix('window.ORIGINS=').removesuffix(';'))
    if p['rehearsal']!=SEALED or p['geometry']!=BASE_ATLAS or p['dataColumns']!=835406 or len(p['fields'])!=12:
        raise ValueError('Wrong exact 12-field atlas edition')
    if len(p['huntSurvey'])!=13 or any(not r['startsOff'] or r['battleTested'] or r['playerTested']
                                    for r in p['huntSurvey']):
        raise ValueError('Wrong survey-only habitat scope')
    return p


def audit(geometry,sealed,catalog,atlas):
    for path,value in ((geometry,TWELVE_TERRAIN),(sealed,SEALED),(catalog,CAT),(atlas,ATLAS_PIN)):
        pin(path,value)
    atlas_doc=archive_meta(atlas)
    registry={r['species']:r for r in json.loads(catalog.read_bytes())['registry']}
    with ZipFile(sealed) as orig:
        waypoints=json.loads(orig.read('Region-Preview-Verification.json'))['waypoints']
        mats=points(orig)
    report={}
    with ZipFile(geometry) as z:
        native=json.loads(z.read('geometry-receipt.json'))
        if (len(native['regions']),native['dry_columns'],native['terrain_chunks'])!=(42,835406,5109):
            raise ValueError('Wrong twelve-field exact Anvil inventory')
        graph,observed=exact_graph(z,native['regions'],WORLD_EXTENT,{p for n in mats for p in n['witness']})
        validate(mats,observed)
        trails=trail_summary(graph,atlas_doc['fields'])
        for realm,home in REALMS.items():
            wp=[v for v in waypoints if v['realm']==realm]
            start=tuple(next(v['feet'] for v in wp if v['name']==home))
            dungeons=sorted((i for i in wp if i['category']=='dungeon'),key=lambda w:w['level'])
            if [i['level'] for i in dungeons]!=[3,6,10]:
                raise ValueError('Need exact three canonical dungeon approaches per realm')
            hunts=[h for h in atlas_doc['huntSurvey'] if h['realm']==realm]
            nodes=[n for n in mats if n['realm']==realm]
            region_trails=[t for t in trails if t['realm']==realm]
            asks={tuple(d['feet']) for d in dungeons}|{tuple(h['feet']) for h in hunts}|{n['feet'] for n in nodes}
            asks.update(p for t in region_trails for p in t['contactFeet'])
            reach=distances(graph,start,asks)
            if asks-reach.keys():
                raise ValueError(f'Realm has unreachable signed positions: {realm} {sorted(asks-reach.keys())}')
            proof_hunts=[]
            for h in hunts:
                spec=registry[h['species']]
                if realm.title() not in spec['realms']:
                    raise ValueError(f'Survey species does not belong to Stage I realm: {h["name"]}')
                path=[tuple(v) for v in h['paths'][0]]
                if (path[0]!=tuple(h['feet']) or len(path)-1!=h['retreatDryEdges'] or
                    not all(supported(graph,v) for v in path) or
                    not all(abs(x-u)+abs(z0-v)==1 and abs(y-w)<=1 for (x,y,z0),(u,w,v) in zip(path,path[1:]))):
                    raise ValueError(f'Late or starter survey trail not structurally connected: {h["name"]}')
                cost=reach[tuple(h['feet'])]
                if cost!=h['approachDryEdges']:
                    raise ValueError(f'New variant changed a signed sanctuary approach distance: {h["name"]}')
                proof_hunts.append(dict(site=h['name'],species=h['species'],family=spec['id'],
                  specimenLevel=h['speciesLevel'],band=h.get('progressionBand','Starter'),nativeDryEdges=cost,
                  signedRetreatEdges=h['retreatDryEdges'],activation=False,liveBattleTested=False))
            ingresses=[]
            previous=start
            for d in dungeons:
                p=tuple(d['feet'])
                leg=distances(graph,previous,{p})
                if p not in leg:raise ValueError('Successive milestones are not physically connected')
                ingresses.append(dict(name=d['name'],requiredLevel=d['level'],homeDryEdges=reach[p],
                    previousMilestoneDryEdges=leg[p],doorSolvingTested=False,clearOrRewardTested=False))
                previous=p
            report[realm]=dict(sanctuary=home,knownHuntSurveys=proof_hunts,milestones=ingresses,
                resourceStances=[dict(material=n['name'],scope='exact source declaration only',dryEdges=reach[n['feet']])
                                 for n in nodes],
                alternateRoutes=[{**t,'homeContactDryEdges':[reach[p] for p in t['contactFeet']]} for t in region_trails])
    return dict(schema='origins/exact-twelve-field-campaign-geometry/1',
      geometry=TWELVE_TERRAIN,rehearsal=SEALED,catalog=CAT,atlas=ATLAS_PIN,realms=report,
      scope='shortest cardinal dry geometric edges on exact saved terrain; no terrain painting or game session',
      doesNotAttest=['Door access','Sanctuary selection','Native login','Battle','XP','Capture','Loot','Alpha readiness'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for flag in ('geometry','sealed','catalog','atlas'):p.add_argument('--'+flag,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.geometry,a.sealed,a.catalog,a.atlas),indent=2))
