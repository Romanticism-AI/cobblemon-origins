"""Vectorized exact dry full-cube new-chunk NBT writer.
Reference-equivalent to offline_anvil.chunk_nbt for this narrow palette;
old/partial native packets always use the original reference writer.
"""
from pathlib import Path
import struct,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','platform','qa')]
from offline_anvil import VERSION,MIN_Y,HEIGHTS,field,compound,root,string,tag_list,i32,i64,chunk_nbt,parse_chunk
from macro_native_relief_plan import PALETTE
NAMES=tuple('minecraft:'+m for m in PALETTE);EMPTY=-999

def pack_array(values,bits):
    vals=np.ascontiguousarray(values,dtype=np.uint64).reshape(-1);per=64//bits;n=(len(vals)+per-1)//per
    if n*per!=len(vals):vals=np.pad(vals,(0,n*per-len(vals)))
    lanes=vals.reshape(n,per)<<np.arange(per,dtype=np.uint64)*np.uint64(bits)
    words=np.bitwise_or.reduce(lanes,axis=1)
    return i32(n)+words.astype('>u8').tobytes()
def empty_chunk_nbt(cx,cz,top,bottom,cap,sub,core):
    for a in (top,bottom,cap,sub,core):
        if a.shape!=(16,16):raise ValueError('native macro chunk arrays must be 16x16')
    present=top!=EMPTY
    if not np.any(present):raise ValueError('empty chunk must not be emitted')
    if np.min(bottom[present])<MIN_Y or np.max(top[present])>318 or np.any(bottom[present]>top[present]):raise ValueError('actual native macro chunk vertical bounds')
    if any(np.any((a[present]<=0)|(a[present]>=len(NAMES))) for a in (cap,sub,core)):raise ValueError('actual native full-cube palette bounds')
    sections=[]
    for sy in range(int(bottom[present].min())//16,int(top[present].max())//16+1):
        y=np.arange(sy*16,sy*16+16,dtype=np.int16)[:,None,None];depth=top-y;solid=present&(y>=bottom)&(y<=top)
        values=np.where(solid,np.where(depth==0,cap,np.where(depth<=3,sub,core)),0).astype(np.uint8).ravel()
        ids=np.unique(values)
        if len(ids)==1 and ids[0]==0:continue
        p=sorted(map(int,ids),key=lambda i:(i!=0,NAMES[i]));lookup=np.zeros(len(NAMES),np.uint8)
        for i,k in enumerate(p):lookup[k]=i
        entries=[compound([field(8,'Name',string(NAMES[k]))]) for k in p];data=[]
        if len(p)>1:data=[field(12,'data',pack_array(lookup[values],max(4,(len(p)-1).bit_length())))]
        states=compound([field(9,'palette',tag_list(10,entries)),*data]);biome=compound([field(9,'palette',tag_list(8,[string('minecraft:plains')]))]);sections.append(compound([field(1,'Y',struct.pack('>b',sy)),field(10,'block_states',states),field(10,'biomes',biome)]))
    hm=pack_array(np.where(present,top-MIN_Y+1,0).astype(np.uint16),9)
    return root([field(3,'DataVersion',i32(VERSION)),field(3,'xPos',i32(cx)),field(3,'zPos',i32(cz)),field(3,'yPos',i32(-4)),field(8,'Status',string('minecraft:full')),field(4,'LastUpdate',i64(0)),field(4,'InhabitedTime',i64(0)),field(1,'isLightOn',b'\0'),field(9,'sections',tag_list(10,sections)),field(9,'block_entities',tag_list(10,[])),field(9,'block_ticks',tag_list(10,[])),field(9,'fluid_ticks',tag_list(10,[])),field(9,'PostProcessing',tag_list(9,[tag_list(2,[]) for _ in range(24)])),field(10,'Heightmaps',compound([field(12,n,hm) for n in HEIGHTS])),field(10,'structures',compound([field(10,'starts',b'\0'),field(10,'References',b'\0')]))])
def scalar_cells(top,bottom,cap,sub,core):
    cells={}
    for z,x in np.argwhere(top!=EMPTY):
        y0,y1=int(bottom[z,x]),int(top[z,x]);p,q,r=(int(a[z,x]) for a in (cap,sub,core))
        for Y in range(y0,y1+1):cells[int(x),Y,int(z)]=NAMES[p if Y==y1 else q if Y>=y1-3 else r]
    return cells
