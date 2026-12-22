"""Hand-guided geological ecotones on exact rooted macro terrain, no elevation changes."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
import numpy as np,json,sys
from scipy.ndimage import gaussian_filter
W=Path(__file__).resolve().parents[1];sys.path.insert(0,str(W/'continental'))
from macro_native_relief_plan import NAMES,C,PALETTE,LAND,line_distance,h,need
# Individual valley systems and rock fields based on the actual macro geography.
SYSTEMS={
'articuno':{'tributaries':(((-2290,-1300),(-2080,-1450),(-1920,-1570),(-1530,-1630)),((-1960,-2370),(-1780,-2190),(-1500,-1900)),((-1080,-2260),(-1270,-2020),(-1490,-1850))),
 'shelves':((-2100,-1560,160,230),(-1650,-2280,220,115),(-1040,-1870,200,260),(-1320,-810,200,180))},
'zapdos':{'tributaries':(((820,350),(1040,290),(1290,100),(1430,10)),((1100,-910),(1400,-660),(1450,-350)),((2150,20),(1900,140),(1640,300))),
 'shelves':((1000,510,200,200),(1480,-230,230,300),(2070,-380,225,250),(2270,200,180,140))},
'moltres':{'tributaries':(((-1770,790),(-1500,1000),(-1350,1400)),((-2050,1650),(-1840,1550),(-1550,1420)),((-850,2100),(-650,2040),(-360,2200))),
 'shelves':((-1910,1260,250,210),(-1390,1700,200,220),(-830,2140,260,160),(-1210,960,180,200))}
}
def fields(r,d):
    T=d['height'];foot=d['foot'];x0,z0=d['offset'];Z,X=np.ogrid[z0:z0+T.shape[0],x0:x0+T.shape[1]];X=X.astype(np.float32);Z=Z.astype(np.float32)
    # Sinusoidal distortion is coherent at multiple scales, not voxel speckle.
    XX=X+16*np.sin(Z/37)+8*np.sin(Z/13+X/54);ZZ=Z+14*np.sin(X/43)+6*np.cos(X/16-Z/50)
    dist=line_distance(XX,ZZ,LAND[r]['valley'][0])
    for p in SYSTEMS[r]['tributaries']:np.minimum(dist,line_distance(XX,ZZ,p),out=dist)
    broad=np.zeros_like(T,dtype=np.float32)
    for x,z,wx,wz in SYSTEMS[r]['shelves']:np.maximum(broad,np.exp(-((XX-x)/wx)**2-((ZZ-z)/wz)**2),out=broad)
    detail=np.sin(XX/24+ZZ/37)+.44*np.sin(XX/9-ZZ/14)+.3*np.cos(XX/51-ZZ/17)
    # Geological bands follow elevation, exposed slope and valley meanders.
    slopes=np.maximum.reduce([abs(T.astype(np.int32)-np.roll(T,i,axis=j)) for i,j in ((1,0),(-1,0),(1,1),(-1,1))]);band=np.sin(T.astype(np.float32)/3.6+detail*.6)
    cap=d['cap'].copy();sub=d['sub'].copy()
    interior=foot&(d['seed']==0)
    if r=='articuno':
        snowline=111+13*np.sin(XX/155)+8*np.cos(ZZ/183)
        cap[interior&(T>snowline)&(detail>-.65)]=C['snow_block']
        cap[interior&(T<snowline+4)&(broad>.35)&(detail>.05)&(slopes<3)]=C['moss_block']
        cap[interior&(dist<12+3*detail)&(slopes<4)]=C['packed_ice']
        cap[interior&(dist<3+detail)&(slopes<3)&(detail>.0)]=C['blue_ice']
        cap[interior&(slopes>=2)&(slopes<40)&(band>.42)&(detail>-.2)]=C['calcite']
        cap[interior&(dist>=12)&(detail<-.8)&(T<snowline+10)]=C['andesite']
    elif r=='zapdos':
        cap[interior&(dist<24+7*detail)&(slopes<3)]=C['clay']
        cap[interior&(dist>=24)&(dist<60+12*detail)&(slopes<3)]=C['moss_block']
        cap[interior&(broad>.35)&(detail>-.3)&(slopes<3)]=C['moss_block']
        cap[interior&(detail<-.55)&(dist>45)&(slopes<3)]=C['tuff']
        cap[interior&(slopes>=2)&(slopes<40)&(band>.25)]=C['andesite']
        cap[interior&(slopes>=3)&(slopes<40)&(band<-.72)]=C['stone']
    else:
        cap[interior&(dist<17+4*detail)&(slopes<3)]=C['smooth_basalt']
        cap[interior&(dist>=17)&(dist<39+9*detail)&(slopes<3)]=C['tuff']
        cap[interior&(broad>.34)&(detail>-.1)&(slopes<3)]=C['terracotta']
        cap[interior&(broad>.45)&(detail<-.35)&(slopes<3)]=C['basalt']
        cap[interior&(slopes>=2)&(slopes<40)&(band>.35)]=C['blackstone']
        cap[interior&(slopes>=2)&(slopes<40)&(band<-.52)]=C['basalt']
    # A narrow material discontinuity at a real old gate is disallowed.
    # All changes preserve full block collision and exact elevations.
    return cap
