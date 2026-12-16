"""Deterministic coast and landforms, independent of the enclosing Anvil region grid."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt,gaussian_filter
from lands import SIZE,HALF
# Headlands and drowned valleys clockwise from the glacial cape.
SHORE=[
 (-310,-1890),(-130,-1740),(-52,-1920),(127,-1770),(287,-1820),(350,-1500),
 (478,-1678),(635,-1540),(792,-1755),(946,-1420),(1113,-1550),(1140,-1350),
 (1335,-1450),(1450,-1270),(1300,-1050),(1635,-1190),(1585,-910),(1755,-810),
 (1510,-585),(1720,-367),(1560,-225),(1825,-53),(1710,180),(1930,312),
 (1700,465),(1505,400),(1640,643),(1915,810),(1620,890),(1690,1130),
 (1480,1275),(1445,1520),(1180,1503),(1020,1745),(938,1580),(865,1895),(655,1715),
 (695,1510),(512,1455),(336,1740),(105,1565),(184,1395),(-63,1322),
 (-205,1520),(-201,1700),(-535,1570),(-646,1850),(-837,1505),(-944,1678),
 (-1060,1565),(-1250,1760),(-1310,1517),(-1575,1348),(-1487,1110),(-1800,1255),
 (-1615,882),(-1835,756),(-1587,494),(-1910,336),(-1745,115),(-1530,187),
 (-1565,-10),(-1790,-202),(-1555,-406),(-1645,-578),(-1790,-722),(-1580,-972),
 (-1730,-1240),(-1500,-1167),(-1410,-1430),(-1172,-1550),(-998,-1430),(-826,-1730),
 (-655,-1540),(-526,-1805),(-417,-1510)]
def shore(wobble,strata,fine):
    # Signed distance at quarter-scale. Warped at three independent wavelengths.
    m=Image.new('1',(SIZE//4,)*2)
    ImageDraw.Draw(m).polygon([((a+HALF)//4,(b+HALF)//4) for a,b in SHORE],fill=1)
    inside=np.asarray(m)
    s=gaussian_filter(distance_transform_edt(inside)-distance_transform_edt(~inside),5)
    result=np.asarray(Image.fromarray(s.astype('f')).resize((SIZE,SIZE),Image.Resampling.BILINEAR))*4
    return result+34*wobble+13*strata+4*fine
def equalize(score,protected,zone,wet,heart):
    # Land quota counts horizontal columns. All dry corridor pads are mandatory.
    # Blend into the headlands over 92 blocks so they don't carve straight causeways.
    k=SIZE//8
    pads=protected.reshape(k,8,k,8).any((1,3))
    d=distance_transform_edt(~pads).astype('f')*8
    apron=np.asarray(Image.fromarray(d).resize((SIZE,SIZE),Image.Resampling.BILINEAR))
    shore=np.maximum(score,154-apron*1.15)
    np.maximum(shore,148,out=shore,where=protected)
    land=heart.copy()
    counts=[]
    for r in range(3):
        valid=(zone==r)&~wet&~heart
        raw=shore[valid]
        quota=3_000_000
        threshold=np.partition(raw,raw.size-quota)[raw.size-quota]
        chosen=valid&(shore>threshold)
        extra=quota-int(chosen.sum())
        if extra:chosen.flat[np.flatnonzero(valid&(shore==threshold))[:extra]]=True
        shore[zone==r]-=threshold
        counts.append(int(chosen.sum()))
        print('Coast',r,round(float(threshold),2),counts[-1],flush=True)
        land|=chosen
    assert len(set(counts))==1 and not np.any(protected&~wet&~land)
    assert not (land[:24].any() or land[-24:].any() or land[:,:24].any() or land[:,-24:].any())
    return land,shore
# Center, local identity, surface, secondary cover, bedrock, biome and relief family.
PATCHES=[
 [(-1180,-1250,'Circos de pizarra','snow_block','andesite','deepslate','jagged_peaks','ridge'),
 (-1040,-670,'Abetal de la umbría','podzol','snow_block','stone','snowy_taiga','pines'),
 (-350,-1320,'Lenguas glaciares','packed_ice','blue_ice','calcite','frozen_peaks','ice'),
 (-300,-540,'Tundra de turba','grass_block','moss_block','andesite','grove','heath'),
 (355,-900,'Valles de alerces','grass_block','snow_block','stone','snowy_taiga','larch'),
 (920,-1380,'Karst blanco','calcite','snow_block','diorite','snowy_slopes','karst'),
 (1220,-790,'Fiordos de cobalto','stone','packed_ice','deepslate','stony_peaks','fjord')],
 [(-1300,-60,'Cornisas de hierro','andesite','tuff','stone','windswept_hills','karst'),
 (-740,136,'Sotobosque de ámbar','podzol','moss_block','rooted_dirt','old_growth_pine_taiga','amber'),
 (-266,336,'Dehesa de las abejas','grass_block','moss_block','stone','meadow','heath'),
 (-1360,650,'Bosque de gigantes','moss_block','podzol','mud','dark_forest','giants'),
 (-650,715,'Marisma del loto','mud','grass_block','clay','mangrove_swamp','delta'),
 (-1160,1350,'Cuchillas de basalto','stone','moss_block','tuff','windswept_forest','ridge'),
 (-400,1350,'Bosques de lluvia','grass_block','rooted_dirt','mud','jungle','rain')],
 [(1290,-220,'Campos de escoria','blackstone','basalt','deepslate','stony_peaks','lava'),
 (660,-60,'Jaral de las brasas','coarse_dirt','red_sandstone','granite','savanna_plateau','chaparral'),
 (320,425,'Dunas del mediodía','sandstone','smooth_sandstone','terracotta','desert','dune'),
 (1020,466,'Barrancas bandeadas','orange_terracotta','red_sandstone','terracotta','eroded_badlands','mesa'),
 (1440,961,'Caldera de obsidiana','basalt','blackstone','tuff','badlands','caldera'),
 (475,1150,'Oasis de frutales','grass_block','coarse_dirt','granite','savanna','orchard'),
 (1085,1460,'Salinas de nácar','white_terracotta','calcite','diorite','desert','salt')]]
def habitats(x,z,zone,wobble,canopy):
    out=np.zeros_like(zone)
    best=np.full_like(wobble,1e9)
    u=x+24*gaussian_filter(wobble,18)
    v=z+32*gaussian_filter(canopy,18)
    for r,batch in enumerate(PATCHES):
        for j,(a,b,*_) in enumerate(batch):
            # Broad valley axes rather than noisy circular cells.
            axis=(.78,1.18,1.05)[r]
            d=(u-a)**2*axis+(v-b)**2/axis
            selected=(zone==r)&(d<best)
            best[selected]=d[selected]
            out[selected]=r*7+j
    return out
PROFILES=sum(PATCHES,[])
def reliefs(hab,x,z,warp,w,fine):
    # Relief at two scales. Erosion follows concavities of the warped ridges.
    Y=np.empty_like(warp)
    for i,p in enumerate(PROFILES):
        use=hab==i
        a,b=p[:2]
        u,v=x[use]-a,z[use]-b
        t,m,n=warp[use],w[use],fine[use]
        # Long ridgelines run through the province rather than following the noise grid.
        spine=u*.64+v*.36-58*np.sin(v/235)-28*t
        ridge=np.exp(-(spine/122)**2)
        shoulder=np.exp(-((spine-195-18*m)/86)**2)
        phi=np.sin(u*.016+v*.008+.30*m+.30*t)
        f=p[-1]
        if f=='ridge':y=71+31*ridge+16*shoulder+3*m+.8*n
        elif f=='ice':y=79+ridge*11+6*m-13*np.maximum(0,phi)**12
        elif f=='fjord':y=69+np.clip((t+.33*m)*31,0,31)+n
        elif f=='karst':y=72+np.clip((m+.25*t-.4)*34,0,29)+3*t+2*n
        elif f=='heath':y=72+4*t+1.7*m+.55*n
        elif f=='pines' or f=='larch':y=76+8*t+3*m+1.5*n
        elif f=='giants' or f=='rain':y=74+5*t+4*phi+1.3*n
        elif f=='delta':y=65+np.maximum(0,m+t*.5)*4+n*.5
        elif f=='dune':y=70+8*(.5+.5*phi)**1.8+4*t+.35*n
        elif f=='mesa':y=68+np.floor(np.clip((np.abs(spine)/210+.45*t),0,3))*9+1.5*m+.6*n
        elif f=='caldera':y=73+27*np.exp(-((np.hypot(u,v)+m*24-237)/56)**2)+3*t+2*n
        elif f=='salt':y=65+np.floor(np.clip(t+.5*m+.3,0,4))*2+.4*n
        elif f=='lava':y=73+21*ridge**3+4*m+1.8*n
        else:y=73+t*5+m*2+n*.85
        Y[use]=y
    composite=gaussian_filter(Y,5)
    return np.clip(.52*Y+.48*composite,64,106)

def watersheds(height,x,z,wobble,strata,fine):
    """Continuous terrain around the two sides of the northern divide and southern river.

    The administrative cuts are chunk based. Never turn them into block edges.
    """
    crest=-22-.43*np.abs(x)+31*np.sin(x/141)+15*np.sin(x/48)
    across=z-crest-9*strata-4*fine
    # Windward cirques, a broken ridge to leeward, and low saddles for the passes.
    flank=np.exp(-(across/(46+9*np.tanh(wobble)))**2)
    rise=np.clip((np.abs(x)-85)/220,0,1)
    saddles=.5+.5*np.sin(x*.012+strata*.35)
    ridge=flank*rise
    height+=ridge*(13+16*saddles+4*wobble)
    channel=x-42*np.sin(z/133)-17*np.sin(z/59)-7*strata-2*fine
    flood=np.clip((z-95)/165,0,1)
    bank=np.clip(1-np.abs(channel)/85,0,1)*flood
    height+=(65+np.abs(strata)*1.3-height)*np.sqrt(bank)
    # Wet rainforest side, dry alluvial fans on the east bank.
    stream=(np.abs(channel)<(8+3*np.sin(z/73)+2*strata+fine)*flood)&(z>145)
    braid=(np.abs(channel+18+5*wobble)<4+fine)&(z>330)&(strata<.5)
    return ridge.astype('f'),bank.astype('f'),stream|braid

def soften_contacts(height,hab,wobble):
    # Blend the cliff at every profile change without erasing the mesa steps inside.
    from scipy.ndimage import maximum_filter,minimum_filter
    edge=maximum_filter(hab,5)!=minimum_filter(hab,5)
    spread=gaussian_filter(edge.astype('f'),18)
    weight=np.clip(spread*9,0,1)
    height+=weight*(gaussian_filter(height,15)-height)
