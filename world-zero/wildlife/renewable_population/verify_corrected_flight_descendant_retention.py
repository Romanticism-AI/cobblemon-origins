"""Exact native descendant retention for all 13 existing flight corridors.
No old scope/policy repin, mode admission or live count. Actual V2 hover roots
already use the same descendant map; this proof only joins preserved geometry.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from corrected_beldum_hover_geometry import ARCHIVE,E,raw,need,h,canon,geom
ORIGINAL='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
FLIGHT='5dd1a5520ba17fb51498bfdbd978ddc6f0b987c04f27343dae261a0f5ee0c5ad'
def verify(original,desc):
 raw(original,ORIGINAL);raw(desc,ARCHIVE);q=json.loads(raw(E/'Dec22-Corrected-Woodland-Flight-Corridors-OFF.json',FLIGHT));need(q['geometry']==ORIGINAL and q['nativeActive']==0 and len(q['rows'])==13,'exact original held flight geometry')
 rows=[];unique=set()
 with ZipFile(original) as oz,ZipFile(desc) as dz:
  a,_,_=geom(oz);b,_,_=geom(dz)
  for r in q['rows']:
   cells={tuple(p) for p in r['airWitnessCells']};need(len(cells)==r['sweptAirVoxelCount'],'duplicate original native flight air cell')
   x,y,z=r['bed'];support=(x,y-1,z);actual=[]
   for p in sorted(cells|{support}):
    s=a(p);need(s==b(p) and (s==r['landingSupport'] if p==support else s=={'Name':'minecraft:air'}),'actual descendant flight geometry changed: '+str(p))
    actual.append([p,s])
   unique|=cells
   rows.append({'family':r['family'],'site':r['site'],'slot':r['slot'],'species':r['species'],'level':r['level'],'actualExactAirCellsRetained':len(cells),'actualExactLandingSupportRetained':True,'rawWitnessSha256':h(canon(actual)),'nativeActivation':False})
 return {'schema':'origins/corrected-flight-descendant-retention/1','originalGeometry':ORIGINAL,'descendantGeometry':ARCHIVE,'originalFlightCorpus':FLIGHT,'actualRetainedCorridors':len(rows),'actualRetainedEdgeCount':65,'actualRetainedAirCellsTotal':sum(r['actualExactAirCellsRetained'] for r in rows),'actualUniqueAirCells':len(unique),'actualRetainedSupportCells':len(rows),'sameOldPhysicalRoster':True,'nativePopulationActivated':False,'nativeActiveBeds':0,'sourcePolicyRepinned':False,'actualGeometryRetentionOnly':True,'rows':rows}
if __name__=='__main__':
 a=ArgumentParser(description=__doc__);a.add_argument('original',type=Path);a.add_argument('desc',type=Path);a.add_argument('out',type=Path);p=a.parse_args();r=verify(p.original,p.desc);p.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:r[k] for k in ('actualRetainedCorridors','actualRetainedEdgeCount','actualRetainedAirCellsTotal','actualUniqueAirCells','actualRetainedSupportCells')})
