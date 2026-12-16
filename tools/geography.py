"""Authored macrogeography. Landforms precede ecology, paths and settlements."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from lands import SIZE, HALF
STEP=8
A=np.arange(-HALF,HALF,STEP,dtype='float32')+STEP/2
Z,X=np.meshgrid(A,A,indexing='ij')

RIDGES=(
    ([(-1510,-1370),(-1100,-1130),(-670,-1190),(-260,-1500),(80,-1610),(430,-1480),(790,-1260),(1200,-1280)],57,160),
    ([(-1430,-780),(-1140,-850),(-840,-970),(-600,-1050)],26,118),
    ([(-1710,180),(-1460,470),(-1500,790),(-1300,1110),(-1110,1500)],50,150),
    ([(-1090,930),(-870,1190),(-670,1530)],29,105),
    ([(690,-150),(1010,-100),(1320,190),(1580,570),(1560,870),(1390,1220),(1070,1510)],48,175),
    ([(740,570),(970,770),(1210,1060)],25,125),
)
VALLEYS=(
    ([(-1230,-1510),(-970,-1100),(-750,-710),(-560,-485),(-350,-335),(-210,-180),(-60,-155)],190,69),
    ([(410,-1500),(600,-1110),(580,-730),(870,-705),(1100,-810),(1510,-825),(1880,-640)],210,67),
    ([(-1540,750),(-1260,600),(-1010,470),(-620,630),(-270,920),(-330,1150),(-145,1590),(-30,1740)],210,65),
    ([(1520,920),(1200,700),(900,600),(560,810),(680,1010),(220,1030),(230,1590),(80,1820)],190,66),
    ([(0,140),(45,430),(-30,740),(30,1100),(-40,1550),(20,1950)],130,64),
    ([(1050,-1290),(1450,-1070),(1510,-825)],180,69),
    ([(-1100,1220),(-910,1510),(-145,1590)],170,68),
    ([(1320,1120),(1130,1490),(230,1590)],180,69),
)
RIVER_LINES=(
    [(620,-990),(790,-825),(1000,-620),(1340,-560),(1880,-640)],
    [(-1350,610),(-1050,440),(-740,515),(-410,725),(-170,1030),(-30,1740)],
    [(1160,730),(860,635),(640,750),(340,1010),(160,1440),(80,1820)],
    [(12,175),(45,430),(-30,740),(30,1100),(-40,1550),(20,1950)],
)
def distance(line):
    out=np.full(X.shape,np.inf,dtype='float32')
    for (a,b),(c,d) in zip(line,line[1:]):
        dx,dz=c-a,d-b
        t=np.clip(((X-a)*dx+(Z-b)*dz)/(dx*dx+dz*dz),0,1)
        out=np.minimum(out,np.hypot(X-a-dx*t,Z-b-dz*t))
    return out

def expand(a):
    return np.asarray(Image.fromarray(a.astype('float32')).resize((SIZE,SIZE),Image.Resampling.BILINEAR))

def masterplan(wobble,strata,fine):
    broad=np.zeros_like(X)+68
    uplift=np.zeros_like(X)
    for line,amp,width in RIDGES:
        d=distance(line)
        uplift=np.maximum(uplift,amp*np.exp(-(d/width)**2)+amp*.29*np.exp(-(d/(width*2.5))**2))
    broad+=uplift
    # Asymmetric caldera with an open southern breach.
    d=np.hypot((X-1480)*.95,(Z-865)*1.13)
    rim=32*np.exp(-((d-230)/82)**2)*np.clip((1040-Z)/210,0,1)
    broad=np.maximum(broad,77+rim+15*np.exp(-((d-420)/240)**2))
    wetness=np.zeros_like(X)
    for line,width,floor in VALLEYS:
        d=distance(line)
        influence=np.exp(-(d/width)**2)
        broad+=(np.minimum(broad,floor+5)-broad)*influence*.90
        wetness=np.maximum(wetness,np.exp(-(d/(width*1.6))**2))
    boundary=-22-.43*np.abs(X)+31*np.sin(X/141)+15*np.sin(X/48)
    crest=np.exp(-((Z-boundary)/75)**2)*np.clip((np.abs(X)-110)/240,0,1)
    broad+=crest*(23+10*np.cos(X/320)**2)
    divide=42*np.sin(Z/133)+17*np.sin(Z/59)
    flood=np.exp(-((X-divide)/96)**2)*np.clip((Z-85)/180,0,1)
    broad+=(64-broad)*flood*.87
    wetness=np.maximum(wetness,flood)
    broad=gaussian_filter(broad,2.8)
    temp=np.clip(.59+Z/5700+(X>0)*.14-(broad-70)/130,0,1)
    humid=np.clip(.52-X/4400+.32*wetness-.13*(broad-70)/75,0,1)
    elevation=expand(broad)+2.2*gaussian_filter(wobble,20)+.55*strata+.12*fine
    return np.clip(elevation,64,146),expand(temp),expand(humid),expand(crest),expand(flood)

def channel_points(line):
    for (a,b),(c,d) in zip(line,line[1:]):
        length=max(1,int(np.hypot(c-a,d-b)/2))
        for i in range(length):
            t=i/length
            m=16*np.sin(t*np.pi*2)*np.sin(t*np.pi)
            norm=max(1,np.hypot(c-a,d-b))
            yield round(a+(c-a)*t+(d-b)*m/norm),round(b+(d-b)*t-(c-a)*m/norm)
    yield tuple(line[-1])

PREF=(
 (.12,.35,118),(.28,.65,78),(.06,.35,128),(.33,.58,72),(.32,.55,82),(.14,.36,102),(.25,.62,72),
 (.48,.43,93),(.57,.65,75),(.57,.54,71),(.55,.82,79),(.65,.94,65),(.46,.53,109),(.66,.88,78),
 (.76,.22,102),(.82,.38,76),(.90,.17,73),(.80,.24,99),(.67,.19,115),(.79,.70,70),(.90,.27,66),
)
def ecology(profiles,x,z,zone,height,temp,humid):
    out=np.zeros_like(zone)
    best=np.full_like(height,1e9)
    for i,(a,b,*_) in enumerate(profiles):
        t,m,h=PREF[i]
        score=((x-a)/440)**2+((z-b)/480)**2
        score+=.65*((temp-t)/.28)**2+.70*((humid-m)/.33)**2+.45*((height-h)/37)**2
        use=(zone==i//7)&(score<best)
        best[use]=score[use]
        out[use]=i
    return out
