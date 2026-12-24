"""Exact native combined descendant footprint/realm parity and enclosed holes."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
import numpy as np
from scipy.ndimage import label,binary_fill_holes
from derive_native_realm_biome_quart_plan import (h,need,records,payload,NBT,unpack,palette_values,SURFACE,X0,Z0,SIZE)
from verify_kilnfall_native_boundary import V4,V7
KETTLE_V5="883395167d3746e479e57cdcf62d7f0c9b5aba1f83b7987591615e3e6f19b3b3"
def audit(archive,surface):
    scope=h(archive.read_bytes());need(scope in(V4,V7,KETTLE_V5)and h(surface.read_bytes())==SURFACE,'wrong exact current world or signed realm owner')
    own=np.load(surface)['owner'];need(own.shape==(SIZE,SIZE),'signed owner raster differs')
    occ=np.zeros((SIZE,SIZE),bool);nc=ns=cols=0
    with ZipFile(archive)as a:
        m=json.loads(a.read('geometry-receipt.json'))
        for n,rd in sorted(m['regions'].items()):
            raw=a.read(n);need(h(raw)==rd['sha256'],'actual native region differs');rx,rz=map(int,n[9:-4].split('.'))
            for idx,packet in records(raw).items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;q=NBT(payload(packet)).root();need((q['xPos'],q['zPos'],q['DataVersion'])==(cx,cz,3955),'actual native chunk identity differs')
                height=unpack(q['Heightmaps']['WORLD_SURFACE'],256,9).reshape(16,16);valid=height>0;Y=height-65;seen=np.zeros((16,16),bool)
                for sec in q['sections']:
                    mask=valid&(Y//16==sec['Y'])
                    if np.any(mask):
                        z,x=np.nonzero(mask);pal,v=palette_values(sec,x+z*16+(Y[mask]%16)*256);need(all(pal[int(k)]!='minecraft:air'for k in v),'actual occupied height is air');seen|=mask
                    ns+=1
                need(np.array_equal(seen,valid),'not every native occupied column resolved')
                X,Z=cx*16-X0,cz*16-Z0;need(0<=X<=SIZE-16 and 0<=Z<=SIZE-16,'native chunk outside signed owner grid')
                occ[Z:Z+16,X:X+16]|=valid;nc+=1;cols+=int(valid.sum())
    expected_chunks,expected_cols,expected_articuno=(53687,13422734,4189215)if scope==KETTLE_V5 else(53658,13411021,4177502)
    need(nc==expected_chunks and cols==int(occ.sum())==expected_cols,'native total occupied column census differs')
    counts={name:int((occ&(own==k)).sum())for k,name in [(0,'Neutral'),(1,'Articuno'),(2,'Zapdos'),(3,'Moltres')]}
    need(counts=={'Neutral':452678,'Articuno':expected_articuno,'Zapdos':4547987,'Moltres':4232854},'actual signed realm owner count differs')
    holes=binary_fill_holes(occ)&~occ;L,_=label(holes);c=np.bincount(L.ravel());c[0]=0;sizes=sorted((int(v)for v in c if v),reverse=True)
    hole_details=[]
    for k in np.argsort(c)[-8:][::-1]:
        if not c[k]:continue
        zz,xx=np.nonzero(L==k)
        ownc={name:int((own[zz,xx]==v).sum())for v,name in[(0,'Neutral'),(1,'Articuno'),(2,'Zapdos'),(3,'Moltres')]}
        hole_details.append({'unmaterializedColumns':int(c[k]),'boundsXZ':[int(xx.min()+X0),int(zz.min()+Z0),int(xx.max()+X0),int(zz.max()+Z0)],'signedRealmOwnerCounts':ownc})
    z,x=np.nonzero(occ);bounds=[int(x.min()+X0),int(z.min()+Z0),int(x.max()+X0),int(z.max()+Z0)];area=(bounds[2]-bounds[0]+1)*(bounds[3]-bounds[1]+1)
    return {'schema':'origins/native-combined-basin-realm-footprint/1','archive':scope,'actualNativeChunks':nc,'actualNativeSections':ns,'actualOccupiedNativeColumns':cols,'actualRealmOccupiedColumns':counts,'actualMainRealmLargestToSmallest':counts['Zapdos']/counts['Articuno'],'actualNativeOccupiedBoundingRectangle':bounds,'actualBoundingRectangleArea':area,'actualOccupiedFractionOfBoundingRectangle':cols/area,'actualEnclosedVoidCountsLargestFirst':sizes[:20],'actualAllEnclosedVoidCount':len(sizes),'actualLargestEnclosedVoidLocations':hole_details,'nativeActivation':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('surface',type=Path);print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
