"""Exact central Archive approach redundancy, not a realm-authority rewrite."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from late_cold_shore_habitats import wide
from main_route_rock_relief import solids
from macro_native_landmass_build import h,need
from verify_macro_late_landmarks import native_dry_graph,distances
from verify_fulgar_turtwig_independent_bank import path

BASE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
SCULPTURE='3a70d19ea920d503ca381f6b2009ddf706b4f55ebe591d2f860068f421438c5b'
COURT=(42,81,17)
PINCHES=[(-106,72,-133),(-105,73,-132),(-103,72,-131),(-101,72,-129),(-99,72,-128),(-97,72,-127),(-95,73,-126),(-93,73,-125),(-92,73,-124),(-90,74,-123)]
def verify(candidate):
    scope=h(candidate.read_bytes());need(scope in (BASE,SCULPTURE),'wrong current exact OFF candidate')
    with ZipFile(candidate) as a:
        c=json.loads(a.read('geometry-receipt.json'))['composition'];m=c['neutralArchiveNativeLandmass'];court=c['neutralArchiveArchitectureV2'];raw=wide(a,-55,-80,175)
    need(court['name']=='Broken Index Court' and court['centerXZ']==[42,-5] and m['signedRealmOverlapColumns']==0 and len(m['gates'])==3,'wrong prior neutral scope')
    ng=native_dry_graph(solids(raw));d=distances(ng,COURT)
    need((len(raw),len(ng))==((1310299,124616) if scope==BASE else (1310342,124626)) and len(d)==121859,'actual current central raw or dry graph census differs')
    # The narrowest shortest-route column is NOT a choke point if a broad
    # adjacent alternate route can continue. Remove the whole ten-station
    # set and every graph stance in its closed Manhattan-radius-six band.
    need(all(len(ng.get(p,[]))==2 for p in PINCHES),'expected narrow route stations differ')
    blocked={p for p in ng if any(abs(p[0]-q[0])+abs(p[2]-q[2])<=6 for q in PINCHES)}
    need(len(blocked)==287 and COURT not in blocked,'actual closed-band removal scope differs')
    result=[]
    for i,g in enumerate(m['gates']):
        mark=tuple(g['newExplorationFeet']);old=[tuple(p) for p in g['oldVertices']];new=[(x,y+1,z) for x,z,y in g['newCells']]
        need(all(p in d for p in old+new) and len(new)==65 and len(old)==[64,65,65][i],'prior actual signed frontage lost')
        p=path(ng,mark,COURT,set());q=path(ng,mark,COURT,blocked);rev=path(ng,COURT,mark,blocked)
        need(len(p)-1==d[mark]==[375,377,187][i] and len(q)-1==len(rev)-1==[387,377,187][i] and not set(q)&blocked and not set(rev)&blocked,'actual independent dry route missing')
        result.append({'component':g['id'],'existingExplorationFeet':mark,'priorExactOldGateStancesReachCourt':len(old),'priorExactNewFrontageStancesReachCourt':len(new),'oldGateDistanceRangeToCourt':[min(d[p] for p in old),max(d[p] for p in old)],'actualOrdinaryRoute':p,'actualAvoidingFullBlockedBandRoute':q,'actualReciprocalAvoidingBandRoute':rev,'actualOrdinarySteps':len(p)-1,'actualAlternateSteps':len(q)-1})
    return {'schema':'origins/neutral-archive-parallel-approaches/1','archive':scope,'actualBrokenIndexCourtArrival':COURT,'actualRawCellsInspected':len(raw),'actualDryGraphStances':len(ng),'actualCourtConnectedStancesWithinWindow':len(d),'actualInspectedBoundsXz':[-230,-255,120,95],'actualNarrowStations':PINCHES,'actualBlockedClosedManhattanRadius':6,'actualBlockedStances':sorted(blocked),'actualAllThreeComponentFrontages':result,'newTerrainAdded':False,'signedRealmBoundaryAltered':False,'runtimeActivated':False,'nativeClientVerified':False,'visualApproval':False,'conclusion':'Shortest path degree-two sections are not an actual choke point. Two central component routes survive a full six-block adjacent exclusion band; no reason to remove protective boundary ridge.'}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('candidate',type=Path);print(json.dumps(verify(p.parse_args().candidate),sort_keys=True,indent=2))
