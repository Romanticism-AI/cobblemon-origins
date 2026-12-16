"""Authored shore profiles, not eighteen copies of a circular fishing pond."""
import numpy as np
from lands import HALF, WET_SHAPE, wet_here, wet_uv, shoreline, DATA
from scipy.ndimage import distance_transform_edt, gaussian_filter

def coords(r,key,xx,zz):
    a,_,b=wet_here(r,key,0,0)
    p,_,q=wet_here(r,key,1,0)
    P,_,Q=wet_here(r,key,0,1)
    return (xx-a)*(p-a)+(zz-b)*(q-b),(xx-a)*(P-a)+(zz-b)*(Q-b)

def shore_plan(r,key,xx,zz,noise):
    u,v=coords(r,key,xx,zz)
    width,length,bend=WET_SHAPE[key]
    # A shared curve ensures casts lie in water, but the opposite shore,
    # channel width and islands differ by ecological setting.
    bank=np.rint(bend*.18*np.sin(u/15+r*.65)+bend*.09*np.sin(u/7+len(key))-bend*.09*np.sin(len(key)))
    across=v-bank
    broad=np.clip(1-(u/width)**2,0,1)
    if key=='brook':
        # A continuous sinuous reach, tapering at its ends.
        far=9+7*broad+4*np.sin(u/19+r)
    elif key=='marsh':
        # Flooded channels around dry reed islands, with a continuous casting edge.
        far=9+length*broad*(.7+.25*np.cos(u/12+r))
    elif key=='estuary':
        far=10+length*broad*(.75+.24*np.sin(u/24+r))
    elif key=='spring':
        far=8+length*broad**.85
    elif key=='grove':
        far=10+length*broad*(.84+.15*np.cos(u/13+r))
    else:
        far=10+length*broad*(.83+.15*np.sin(u/15+r))
    edge=width-abs(u)+1.7*noise
    wet=(across>=2)&(across<=far+noise)&(edge>0)
    if key=='marsh':
        for a,b,rx,rz in [(-29,20,9,5),(21,24,7,8)]:
            wet&=(((u-a)/rx)**2+((across-b)/rz)**2>1)
    if key=='estuary':
        wet&=(((u-27)/8)**2+((across-27)/17)**2>1)
    # Shoal depth follows actual distance to the shore, not a flat pool bottom.
    depth=np.minimum(8,1+distance_transform_edt(wet)*(.23 if key=='marsh' else .32))
    bed=np.where(wet,69-depth,70)
    walk=(abs(u)<=22)&(across>=-5)&(across<=1)
    return wet,bed,walk,across,u

def sculpt(r,key,xx,zz,noise,height,water,protected,fixed,bankwalk):
    wet,bed,walk,across,u=shore_plan(r,key,xx,zz,noise)
    # Extend landward grading well beyond the water's edge. At most a gentle
    # transition away from each fixed bank; no 37-block flat arena.
    dist=distance_transform_edt(~(wet|walk))
    w=np.clip(1-dist/100,0,1)**1.8
    target=np.minimum(height,70+dist*.19)
    active=~(water|fixed)
    height[active]=height[active]*(1-w[active])+target[active]*w[active]
    wet&=~fixed
    walk&=~water
    height[wet]=bed[wet]
    height[walk]=70
    water|=wet
    protected|=walk
    fixed|=walk
    bankwalk|=walk

def furnish(r,key,put,box,top):
    # Only short jetties on exposed shores. Marsh and brook have no bridge grid.
    # Dry bank remains continuous and casts can be made from land.
    if key not in ('estuary','grove','pond'):return
    wood=('spruce_planks','dark_oak_planks','acacia_planks')[r]
    post=('spruce_log','dark_oak_log','acacia_log')[r]
    u0={'estuary':-27,'grove':25,'pond':-25}[key]
    v0=shoreline(r,key,u0)
    length={'estuary':12,'grove':8,'pond':7}[key]
    for u in range(u0-1,u0+2):
        for v in range(v0-2,v0+length):
            a,_,b=wet_here(r,key,u,v)
            put(a,70,b,wood)
            for y in (71,72,73):put(a,y,b,'air')
            if u!=u0 and v%4==0:
                box(a,min(69,top(a,b)),b,a,69,b,post)
