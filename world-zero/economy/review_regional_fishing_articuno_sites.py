"""Independent Articuno mid/end-game fishing physical proposals. Reuse the
same exact native raw water/bank review as the four regional siblings.
Historical four-site review and historical five-cell runtime remain unchanged.
No activation, automatic source repin or claim of native spawning."""
from review_regional_fishing_sites import (Path,ZipFile,F,h,need,eye,sourced,digest,ARCHIVE,CATALOG,COBBLEMON,WATER,AIR,local,solids,ray,native_dry_graph,distances,macro_pool_cells,macro_pool_columns,MACRO_HABITAT_POOLS,W)
from argparse import ArgumentParser
import json,math

def review(archive,catalog,cobblemon):
    need(digest(archive)==ARCHIVE and digest(catalog)==CATALOG and digest(cobblemon)==COBBLEMON,'exact reviewed terrain/catalog/released native inputs')
    prior=json.loads((W/'qa/evidence/Dec23-Regional-Fishing-Four-Sites-OFF.json').read_bytes())
    need(prior['archive']==ARCHIVE and prior['catalog']==CATALOG and prior['cobblemon']==COBBLEMON and len(prior['sites'])==4 and prior['runtimeActivated'] is False,'exact regional sibling evidence')
    registry={r['id']:r for r in json.loads(catalog.read_bytes())['registry']}
    macro=json.loads((W/'qa/evidence/Dec22-Macro-Five-Water-Species-Static-OFF.json').read_bytes())
    specs={p[0]:p for p in MACRO_HABITAT_POOLS}
    results=[]
    with ZipFile(archive) as arc,ZipFile(cobblemon) as mod:
        native_species={h(mod.read(p)):p for p in mod.namelist() if p.startswith('data/cobblemon/species/') and p.endswith('.json')}
        for name,family in (('Rimeglass Riffle','F009'),('Hollowice Tarn','F012')):
            source=next(r for r in macro['rows'] if (r['pool'],r['family'])==(name,family))
            canon=source['canonical'];body=source['bodyEnvelope'];r=registry[family];sha=source['nativeSpeciesSha256']
            need(r['approval']=='user_approved' and 'Water' in r['types'] and canon['realm']=='Articuno' and 'Articuno' in r['realms'] and sha in native_species,'approved exact root and released species')
            spec=specs[name];_,X,Y,Z,_=spec;raw=local(arc,X,Z);actual=lambda p:raw.get(tuple(p),AIR)
            pool=macro_pool_cells(spec);columns=macro_pool_columns(spec)
            need(all(actual(p)==WATER for p in pool),'complete native source pool no longer identical')
            for p,v in body['conservativeEnvelopeCells']:need(actual(p)==v,'historical static native body or wet envelope changed')
            bx,by,bz=map(lambda v:F(str(v)),body['feetCenter']);width=F(str(body['width']));height=F(str(body['height']))
            occupied={(x,y,z) for x in range(math.floor(bx-width/2),math.ceil(bx+width/2)) for y in range(math.floor(by),math.ceil(by+height)) for z in range(math.floor(bz-width/2),math.ceil(bz+width/2))}
            need(occupied and all(actual(p) in (WATER,AIR) for p in occupied) and any(actual(p)==WATER for p in occupied),'native specimen static wet body support')
            cx,cz=math.floor(bx),math.floor(bz);surface=(cx,Y,cz)
            safety={(cx+dx,y,cz+dz) for dx in (-1,0,1) for dz in (-1,0,1) for y in (Y-1,Y)}
            need(all(actual(p)==WATER for p in safety) and actual((cx,Y+1,cz))==AIR,'exact actual 3x3x2 source core and air')
            graph=native_dry_graph(solids(raw));observer=tuple(body['observerFeet']);need(observer in graph,'historical observer not dry')
            path=distances(graph,observer);physical={p:m for p,m in solids(raw).items() if m!='minecraft:water'}
            target=(F(2*cx+1,2),F(Y*100+95,100),F(2*cz+1,2));banks=[]
            for p,d in path.items():
                x,y,z=p
                if (x,z) in columns or not Y+1<=y<=Y+4 or not any((x+i,z+j) in columns for i,j in ((1,0),(-1,0),(0,1),(0,-1))):continue
                dist=math.dist(eye(p),target)
                if not 2.0<=dist<=8 or ray(physical,eye(p),target):continue
                if actual((x,y,z))!=AIR or actual((x,y+1,z))!=AIR or actual((x,y-1,z)) in (AIR,WATER):continue
                banks.append((d,round(dist,4),p))
            banks.sort();need(len(banks)>=2,'two dry reachable clear exact cast banks missing')
            first=banks[0];second=next((b for b in banks[1:] if math.dist(b[2],first[2])>=1),None);need(second is not None,'distinct actual cast banks')
            guards=safety|occupied|{surface,(cx,Y+1,cz)}
            for _,_,(x,y,z) in (first,second):guards|={(x,y-1,z),(x,y,z),(x,y+1,z)}
            results.append(dict(name=name,realm='Articuno',district=canon['district'],family=family,species=r['species'],level=int(canon['level']),canonicalRootApproval=r['approval'],canonicalTemperament=canon['temperament'],speciesNativePath=native_species[sha],speciesNativeSha=sha,actualWaterColumns=len(columns),actualWaterSourceCells=len(pool),actualObserver=observer,actualCastTarget=[cx+.5,Y+.95,cz+.5],staticBodyFeet=body['feetCenter'],selectedBanks=[dict(feet=b[2],observerDrySteps=b[0],clearEyeDistance=b[1],exactRationalOcclusion=False) for b in (first,second)],actualDryBankCandidates=len(banks),nativeGuardStates=[[p,actual(p)] for p in sorted(guards)],regionPackets=sourced(arc,raw,guards),proposedOnly=dict(sharedOneActiveSpecimen=True,terminalCooldownTicks=600,successfulNativeLandingXP=8,ordinaryFish=False),nativeFishingApproved=False,nativeSpawnApproved=False))
    sibling=h((W/'qa/evidence/Dec23-Regional-Fishing-Four-Sites-OFF.json').read_bytes())
    return dict(schema='origins/independent-regional-fishing-articuno-review/1',archive=ARCHIVE,catalog=CATALOG,cobblemon=COBBLEMON,priorRegionalFourSiteEvidenceSha256=sibling,realmParityOfSixMacroProposals={'Articuno':2,'Zapdos':2,'Moltres':2},historicalLowerMeltwaterDistinctAndNotRepinned=True,sites=results,castDistanceCap=8,stage33AuthorityRepinned=False,paidAuthority=False,runtimeActivated=False,visualApproval=False)

if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--cobblemon',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();v=review(a.archive,a.catalog,a.cobblemon);a.out.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n');print([(r['name'],r['species'],r['level'],r['actualDryBankCandidates'],r['selectedBanks']) for r in v['sites']])
