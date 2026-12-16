"""Grade the actual corridor graph, preserving site floors and shared junctions."""
import numpy as np

def grade(height,walk,fixed):
    rows,cols=np.nonzero(walk)
    n=len(rows)
    idx=np.full(walk.shape,-1,dtype='int32')
    idx[rows,cols]=np.arange(n,dtype='int32')
    near=[]
    for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)):
        rr=np.clip(rows+dr,0,walk.shape[0]-1)
        cc=np.clip(cols+dc,0,walk.shape[1]-1)
        nbr=idx[rr,cc]
        near.append(np.where(nbr<0,np.arange(n,dtype='int32'),nbr))
    orig=np.rint(height[rows,cols]).astype('int16')
    anchor=fixed[rows,cols]
    low=orig.copy()
    high=np.where(anchor,orig,int(orig.min())-1).astype('int16')
    limit=int(orig.max())-int(orig.min())+3
    for _ in range(limit):
        a=low.copy();b=high.copy()
        for j in near:
            a=np.minimum(a,low[j]+1)
            b=np.maximum(b,high[j]-1)
        if np.array_equal(a,low) and np.array_equal(b,high):break
        low,high=a,b
    out=np.maximum(low,high)
    changed=int(np.count_nonzero(out!=orig))
    conflicts=anchor&(out!=orig)
    if np.any(conflicts):
        bad=np.flatnonzero(conflicts)[:20]
        raise ValueError(('incompatible floor anchors',list(zip(cols[bad],rows[bad],orig[bad],out[bad]))))
    for j in near:assert np.max(np.abs(out-out[j]))<=1
    result=np.rint(height).astype('int16')
    result[rows,cols]=out
    print('Graded',n,'walkway columns;',changed,'adjusted',flush=True)
    return result
