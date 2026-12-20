"""Enumerate the native grid cells crossed by a bounded standing-eye segment."""
from math import floor,inf

def grid_trace(start,end):
    q=list(map(floor,start));v=[end[i]-start[i] for i in range(3)]
    sign=[1 if d>0 else -1 for d in v]
    inv=[abs(1/d) if d else inf for d in v]
    e=[(q[i]+(v[i]>0)-start[i])/v[i] if v[i] else inf for i in range(3)]
    while True:
        yield tuple(q)
        i=min(range(3),key=e.__getitem__)
        if e[i]>1:return
        q[i]+=sign[i];e[i]+=inv[i]
