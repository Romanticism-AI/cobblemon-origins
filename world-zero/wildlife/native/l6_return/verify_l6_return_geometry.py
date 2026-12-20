"""Confirm review-only L3/L6 return pads against exact original and optional Anvil sources."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'encounters'/'starter')]
from build_starter import load_manifest
from rimecross_valley import distances,floors,read

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
SET={
 'moraine':(('region/r.-4.-3.mca',(-4,-3),'beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d'),
      ('region/r.-4.-3.mca','c48dd19e5a3d596ce9b22bd80216deecc98ea71dbd06ac8e1eae10a3d3373e1c',
       'fd8e057b7fd263388bf6aaa2219399c16a00963518d0616178e14cd7e916e0e3'),
       (-1785,81,-1110),'andesite',(-1786,81,-1110),'tuff'),
 'cinderline':(('region/r.-4.2.mca',(-4,2),'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db'),
      ('region/r.-4.2.mca','1e235cd20df7becc0c610cc24b4904e449ce7e5f784317b37177b12efce440a6',
       '6046a0d849605e49bac89797b9c9ce9c2d447be618778b950e79041bdfb2e644'),
       (-1788,99,1269),'tuff',(-1789,99,1269),'basalt'),
 'iceglass':(('region/r.-3.-4.mca',(-3,-4),'8fc166eeae5a08a8ba49d54b3ac2c482f64e5df73c52d5334723d94fd25a0f5d'),
      ('region/r.-3.-4.mca','46d60a359c0840353d57c26e8b5d86042eb59ae247931b3a470a80351f3b8200',
       '53ea8c4937c30fd32aa0035e9c664e9bd81daa7679575d2000518a98227be37c'),
       (-1445,122,-1919),'cyan_terracotta',(-1446,122,-1919),'andesite'),
 'fulgar':(('region/r.4.0.mca',(4,0),'e39735a60bb6db12ddd070860fc2ac577d7408ec3594b60ce25f3166b14cc2e6'),
      ('region/r.4.0.mca','0ffc4c848e8e93cc5adfb6820b502192f356e8aa47c2462b4a6e775236024558',
       'f770800543b19641c8e2794917d7c65ee5b615d78e592daba32e65161a3d751c'),
       (2425,113,238),'tuff_bricks',(2426,113,227),'tuff_bricks'),
 'blackglass':(('region/r.-3.4.mca',(-3,4),'f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0'),
      ('region/r.-3.3.mca','99814268518e53f424ba5233036fdc0445c89c25c75d3f29d9df2ee3f1bbf54b',
       'ea20f44d011c42ce1d571f42afae002b6ca8268f955da8f4c3577c6720e71830'),
       (-1175,101,2071),'tuff',(-1175,101,2072),'blackstone'),
}


def need(ok,why):
    if not ok:raise ValueError(why)


def native(path,r,coords,want):
    with ZipFile(path) as z:raw=z.read(r)
    need(sha256(raw).hexdigest()==want,'Native archive region drift')
    return read(raw,coords)[1]


def inspect(b,k,m,w,n):
    for (x,y,z),floor in ((k,m),(w,n)):
        need(b.get((x,y-1,z))==floor and all((x,y+h,z) not in b for h in (0,1)),'Signed dry exit witness changed')
    moves=distances(b,floors(b),k)
    need(w in moves,'The exact geometry witness is not reachable after the native exit')
    return moves[w]


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('host',type=Path);p.add_argument('manifest',type=Path)
    for key in SET:p.add_argument('--'+key,type=Path)
    a=p.parse_args()
    need(sha256(a.host.read_bytes()).hexdigest()==HOST,'Exact original source geometry required')
    rooms=load_manifest(a.manifest)
    for key,(source,alternate,k,m,w,n) in SET.items():
        need(rooms[key]['anchors']['return']==k and rooms[key]['supports']['return']==m,'Controller return anchor differs')
        base=native(a.host,*source)
        proof=rooms[key]['proof']
        import json
        r=json.loads((a.manifest.parent/proof).read_text())
        witness=(r['old_return_contact'] if key=='iceglass' else
                 r['anchors']['guardian'] if key=='fulgar' else
                 r['return_contact'] if key=='moraine' else r['source_road_joins'][-1])
        need(list(w)==witness,'Unapproved independent local terrain witness')
        d=inspect(base,k,m,w,n)
        path=getattr(a,key)
        if path:
            region,sha,checksum=alternate
            need(sha256(path.read_bytes()).hexdigest()==sha,'Unreviewed art candidate')
            if region==source[0]:
                need(inspect(native(path,region,source[1],checksum),k,m,w,n)==d,'Optional art changed signed exit')
            else:
                # The Blackglass crane archive does not contain the
                # alternate region where the true outer exit sits.
                with ZipFile(path) as z:
                    need(source[0] not in z.namelist(),'Offline Blackglass art would replace the exit region')
                native(path,region,(-3,3),checksum)
        try:inspect(base|{k:'stone'},k,m,w,n)
        except ValueError as e:need('Signed dry exit witness changed' in str(e),'Unexpected obstruction failure')
        else:raise ValueError('Occupied exact pad did not fail')
        print(key,'exact grounded return',k,m,'paired local geometry witness',w,n,'dry edges',d)
