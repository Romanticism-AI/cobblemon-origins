"""Private exact Cistern Outwash revision: two graded shoulders and Split Weir cut."""
import argparse
from collections import Counter
from gzip import decompress
import json
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import zlib
from emberwell_overflow import (REGION, REGION_SOURCE, WORLD, HOME, EAST, WEST, A, B,
    HOST, MASK, digest, req, pinned, zip_item, read, walk, SECTOR, records, payload,
    parse_masks, parse_chunk)
from offline_anvil import chunk_nbt
from frostpine_deadice_fan import chunk_key

ORIGINAL='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
NATIVE='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'

# Elliptic erosion toes along each shore, with independent axes and an open
# ravine between them. Each lobe's major axis broadens into existing rock.
EAST_TOES=((-874,675,7,4),(-867,677,10,5),(-861,682,8,10),
           (-855,690,11,9),(-848,696,13,7))
WEST_TOES=((-904,688,5,7),(-903,694,8,8),(-905,700,11,7),
           (-910,706,10,7),(-913,711,9,6))
# Oblique central throat: z, left x, right x, dry floor. Width varies and
# opens into the sloping clay fan; no water or fake interaction is added.
CHANNEL=((758,-864,-862,86),(759,-865,-861,85),(760,-864,-860,84),
         (761,-863,-858,84),(762,-863,-857,83),(763,-862,-856,83),
         (764,-861,-855,82),(765,-861,-853,81),(766,-860,-853,80))
UPSTREAM=((753,-860,-856),(754,-860,-855),(755,-861,-855),(756,-862,-856))


def columns(vox):
    tops={}
    for (x,y,z),m in vox.items():
        if y>tops.get((x,z),(-200,''))[0]:
            tops[x,z]=y,m
    return tops


def wet_form(before,trial,route,old):
    cap=columns(before)
    for z,a,c in UPSTREAM:
        for x in range(a,c+1):
            y,m=cap[x,z]
            p=(x,y,z)
            if (x,z) not in route and p not in old:
                trial[p]='clay'
    for z,a,c,y in CHANNEL:
        for x in range(a,c+1):
            req((x,z) not in route,'drawdown reaches signed low path')
            top=cap[x,z][0]
            for h in range(y+1,top+1):
                trial.pop((x,h,z),None)
            for h in range(min(y,top+1),y+1):
                trial[x,h,z]='clay' if h==y else 'tuff'
        # Armoured bevel only on eroding edges where stone belongs at a seam.
        for x in (a-1,c+1):
            h=cap[x,z][0]
            if z in (759,760,761):
                p=x,y+1,z
                req((x,z) not in route and p not in old and (x,y,z) in trial,'bevel not founded')
                trial[p]='polished_andesite'
    # Keep the tall copper-indexed west pier, but cut an offset toe below
    # each shoulder, leaving the two hydraulic wings legible in position.
    # Low stepped apron below the south throat continues the clay fall.
    for x,z,h in ((-865,762,84),(-864,763,83),(-863,764,82),(-862,765,81),
                  (-855,761,84),(-854,762,83),(-853,763,82),(-852,764,81)):
        req((x,z) not in route,'apron near signed trail')
        p=(x,h,z)
        if p not in trial:
            for y in range(cap[x,z][0]+1,h+1):trial[x,y,z]='tuff'
        trial[p]='andesite'


def shoulders(before, trial, toes, path, mask):
    tops=columns(before)
    candidates={}
    for x,z,wx,wz in toes:
        for i in range(-wx,wx+1):
            for k in range(-wz,wz+1):
                q=x+i,z+k
                if q in tops:continue
                p,qz=q
                # Eroded trim: a diagonal nib and more cut along outer toe;
                # this is continuous analytic taper, not randomly discarded cells.
                u=i/wx;v=k/wz
                cost=u*u+v*v+.16*u*v+.16*abs(u)*v
                if cost<=1 and mask.get((p//16,qz//16),(0,)*16)[qz%16]&(1<<(p%16)):
                    candidates[q]=min(cost,candidates.get(q,2))
    for (x,z),edge in sorted(candidates.items()):
        d,px,py,pz=min((hypot(x-a,z-c),a,y,c) for a,y,c in path)
        nearby=sorted((hypot(x-a,z-c),y) for a in range(x-4,x+5) for c in range(z-4,z+5)
                      if (a,c) in tops for y in [tops[a,c][0]])
        if nearby and nearby[0][0]<=2:
            found=nearby[:4];level=sum(y/(r+.5) for r,y in found)/sum(1/(r+.5) for r,y in found)
        else:
            level=py-1-min(4.5,(d-1)*.28)
        top=round(level-.9*max(0,edge-.30))
        for y in range(top-5,top):
            trial[x,y,z]='basalt' if y<top-2 else 'tuff'
        trial[x,top,z]='terracotta' if d>6 and top<100 else 'tuff'
    return candidates.keys()


def encode(raw,original,before,after,changed):
    packets=dict(original)
    for cx,cz in sorted({(x//16,z//16) for x,_,z in changed}):
        i=chunk_key(cx,cz)
        if i in original:
            oldraw=payload(original[i])
            req(chunk_nbt(cx,cz,parse_chunk(oldraw,cx,cz))==oldraw,'unpreserved native metadata')
        cells={(x%16,y,z%16):'minecraft:'+m for (x,y,z),m in after.items() if (x//16,z//16)==(cx,cz)}
        enc=zlib.compress(chunk_nbt(cx,cz,cells),9)
        packet=(len(enc)+1).to_bytes(4,'big')+b'\x02'+enc
        packets[i]=packet+bytes((-len(packet))%SECTOR)
    header=bytearray(SECTOR);sector=2;body=[]
    for i,data in sorted(packets.items()):
        n=len(data)//SECTOR
        req(n<256,'oversize')
        header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n])
        sector+=n;body.append(data)
    return bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(body)


def main(host,mask,original,out):
    pinned(host.read_bytes(),HOST)
    owner=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    with ZipFile(host) as z: old=read(pinned(z.read(WORLD+'/'+REGION),REGION_SOURCE))[1]
    pinned(original.read_bytes(),ORIGINAL)
    with ZipFile(original) as z:
        raw=pinned(z.read(REGION),NATIVE)
        proof=json.loads(z.read('Cistern-Outwash-Proof.json'))
    packets,before=read(raw);after=dict(before)
    req(all(before.get(k)==v for k,v in old.items()),'original is not exact additive underlay')
    oldcols=set(columns(old));basecols=set(columns(before))
    paths=[[tuple(p) for p in route] for route in proof['trails']]
    route={p[::2] for a in paths for p in a}
    east=set(shoulders(before,after,EAST_TOES,paths[0],owner))
    west=set(shoulders(before,after,WEST_TOES,paths[1],owner))
    req(not east&west and 250<len(east)<800 and 200<len(west)<800,'unbounded or merged shoulders')
    wet_form(before,after,route,old)
    added=after.keys()-before.keys();removed=before.keys()-after.keys()
    replaced={p for p in before.keys()&after.keys() if before[p]!=after[p]}
    changes=added|removed|replaced
    req(not ({p[::2] for p in changes}&oldcols),'change touches an old column')
    req(not ({p[::2] for p in changes}&route),'change touches a signed route column')
    req(({p[::2] for p in added}-basecols)==east|west,'unexpected new terrain')
    for p in paths:
        for seq in (p,p[::-1]):
            for x,y,z in seq:
                req((x,y-1,z) in after and all((x,y+i,z) not in after for i in range(3)),'signed floor or three air')
            for (x,y,z),(a,b,c) in zip(seq,seq[1:]):
                req(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                    (x,min(y,b)+2,z) not in after and (a,min(y,b)+2,c) not in after,'signed traversal')
    req(all(len(walk(before,HOME,end))==len(walk(after,HOME,end)) for end in (EAST,WEST)),
        'old sanctuary approach changed length')
    # Starting photographs used these actual signed route stances.
    feet=[(-855,87,757),(-875,88,756)]
    req(all(p in paths[2] for p in feet),'review stances changed')
    rebuilt=encode(raw,packets,before,after,changes);native,decoded=read(rebuilt)
    req(decoded==after,'exact Anvil voxel diff mismatch')
    shared=set(packets)&set(native)
    changed={k for k in shared if packets[k]!=native[k]}|set(native).difference(packets)
    req(len(changed)==len({(x//16,z//16) for x,_,z in changes}), 'unexpected native packet edits')
    proof.update({'schema':'origins/private-cistern-split-spillway/1',
        'variantOf':ORIGINAL,'variantOfRegion':NATIVE,'candidateRegion':digest(rebuilt),
        'oldOrSignedColumnsChanged':0,'nativePacketsUnchanged':len(native)-len(changed),
        'shoulderColumns':{'east':len(east),'west':len(west)},'voxelsAdded':len(added),
        'newShoulderContactsWithOldColumns':sum(any((x+a,z+c) in oldcols for a,c in ((1,0),(-1,0),(0,1),(0,-1))) for x,z in east|west),
        'voxelsRemoved':len(removed),'voxelsReplaced':len(replaced),
        'waterOrRuntimeChanged':False})
    proof.pop('trailLengths',None);proof['signedReciprocalEdges']=[len(p)-1 for p in paths]
    for k in ('columnsAdded','reachableFloorColumns','weirMasonry','oldPacketsUnchanged','addedChunks','newBlocks','materials','existingColumnsChanged','contactColumns'):
        proof.pop(k,None)
    out.mkdir()
    with ZipFile(out/'Cistern-Split-Spillway-Private.zip','x') as z:
        zip_item(z,REGION,rebuilt)
        zip_item(z,'Cistern-Split-Spillway-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(out/'Cistern-Split-Spillway-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,rebuilt)
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(native),
                 'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(native),'dry_blocks':len(decoded),'sha256':digest(rebuilt)}}}
        zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Private dry Moltres alternate. No installer, server, or runtime.')
    print(json.dumps({k:v for k,v in proof.items() if k!='trails'},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ('host','mask','original','out'): parser.add_argument(n,type=Path)
    args=parser.parse_args();main(args.host,args.mask,args.original,args.out)
