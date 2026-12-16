"""Review actual block geometry. No concept art, no simulated client screenshots."""
import csv, math, base64, io
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from lands import here, REALMS, LANDMARKS, HALF, BOSSES
from continent import PROFILES

def tint(color,f):return tuple(max(0,min(255,int(x*f))) for x in color)
def draw_site(blocks,ids,x,z,radius=36,cut=None):
    """Axonometric drawing of visible top/east/south block faces of a saved volume."""
    a,b=x+HALF-radius,z+HALF-radius
    sub=blocks[:,b:b+2*radius+1,a:a+2*radius+1]
    if cut is not None:sub=sub[:cut-47]
    # Sample at actual full block resolution; each face is an exact voxel.
    names=list(ids)
    pal={
      'air':'000000','grass_block':'759a50','moss_block':'607c42','podzol':'795c3c','dirt':'806047',
      'snow_block':'f2f4ee','packed_ice':'96c5d8','blue_ice':'619cc4','water':'397aab',
      'andesite':'858985','stone':'92918b','deepslate':'555861','calcite':'d8d7cd','tuff':'777b6d',
      'gravel':'a5a399','sandstone':'d4b981','red_sandstone':'bb7149','terracotta':'b48369',
      'basalt':'666467','blackstone':'45434b','stone_bricks':'9a9a8d','mossy_stone_bricks':'818f6d',
      'polished_blackstone_bricks':'514f59','oxidized_cut_copper':'548a7d','tuff_bricks':'777b6d',
      'cut_red_sandstone':'cf8759','spruce_planks':'997a50','dark_oak_planks':'6a4d36','acacia_planks':'b57952',
      'lantern':'eab66a','sea_lantern':'b6ece4','shroomlight':'e9a955'}
    def color(k):
        if k in pal:return tuple(bytes.fromhex(pal[k]))
        if '_leaves' in k:return (47,82,55) if 'spruce' in k else (72,111,57)
        if '_log' in k or 'wood' in k:return (102,78,53)
        if 'ice' in k:return (130,178,205)
        if 'copper' in k:return (95,144,125)
        if 'sandstone' in k:return (189,120,80)
        if 'stone' in k or 'brick' in k:return (126,125,120)
        if 'light' in k:return (222,195,105)
        return (130,116,93)
    palette=[color(k) for k in names]
    s=4; vz=4; dim=2*radius+1
    # Suppress buried blocks; exterior surface or opening from side is visible.
    # Drawing back-to-front by u+v and y ensures stable face occlusion.
    im=Image.new('RGB',(dim*2*s+24,dim*s+len(sub)*vz+36),(229,233,230))
    dr=ImageDraw.Draw(im)
    x0=dim*s+12;y0=len(sub)*vz+12
    for d in range(2*dim-1):
        for u in range(max(0,d-dim+1),min(dim-1,d)+1):
            v=d-u
            col=sub[:,v,u]
            for h in np.flatnonzero(col):
                k=int(col[h]); c=palette[k]
                t=(h+1==len(col) or col[h+1]==0)
                e=(u+1==dim or sub[h,v,u+1]==0)
                f=(v+1==dim or sub[h,v+1,u]==0)
                if not (t or e or f):continue
                X=x0+(u-v)*s;Y=y0+(u+v)*s//2-h*vz
                if e:dr.polygon([(X+s,Y+s//2),(X,Y+s),(X,Y+s+vz),(X+s,Y+s//2+vz)],fill=tint(c,.73))
                if f:dr.polygon([(X-s,Y+s//2),(X,Y+s),(X,Y+s+vz),(X-s,Y+s//2+vz)],fill=tint(c,.57))
                if t:dr.polygon([(X,Y),(X+s,Y+s//2),(X,Y+s),(X-s,Y+s//2)],fill=c)
    return im

def export_review(build,blocks,ids,hab,height,land):
    with (build/'review-sites.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('realm','site','x','y','z','surface','biome','land'))
        for d in LANDMARKS:
            a,h,b=d['pos']
            w.writerow((d['r'],d['site'],a,h,b,int(height[b+HALF,a+HALF]),PROFILES[hab[b+HALF,a+HALF]][2],int(land[b+HALF,a+HALF])))
    # Three altars and the three high sanctuaries use the actual saved block palette.
    # These are inspection plates, not client screenshots.
    frames=[]
    for key in ('altar','peak'):
        for r in range(3):
            a,h,b=here(r,key)
            image=draw_site(blocks,ids,a,b,35)
            image.thumbnail((470,470),Image.Resampling.LANCZOS)
            frames.append((REALMS[r]+' / '+key,image))
    sheet=Image.new('RGB',(1410,1010),(238,241,238))
    d=ImageDraw.Draw(sheet)
    try:font=ImageFont.truetype('DejaVuSans.ttf',20)
    except OSError:font=ImageFont.load_default()
    for i,(label,image) in enumerate(frames):
        x=i%3*470;y=i//3*505
        d.text((x+12,y+8),label,font=font,fill=(37,47,43))
        sheet.paste(image,(x+(470-image.width)//2,y+35))
    sheet.save(build/'review-structures.jpg',quality=90)
    # Review water/shore design as actual block geometry, not a map icon.
    sheet=Image.new('RGB',(1410,1515),(238,241,238))
    d=ImageDraw.Draw(sheet)
    for i,(r,key) in enumerate((r,key) for key in ('brook','pond','marsh') for r in range(3)):
        a,h,b=here(r,key)
        im=draw_site(blocks,ids,a,b,46)
        im.thumbnail((470,470),Image.Resampling.LANCZOS)
        x=i%3*470;y=i//3*505
        d.text((x+12,y+8),REALMS[r]+' / '+key,font=font,fill=(37,47,43))
        sheet.paste(im,(x+(470-im.width)//2,y+35))
    sheet.save(build/'review-waterfronts.jpg',quality=90)
    print('Review plates and ecology table written',flush=True)

def emit(build):
    for filename in ('relief.png','review-structures.jpg','review-waterfronts.jpg'):
        path=build/filename
        if not path.exists():continue
        im=Image.open(path).convert('RGB')
        im.thumbnail((820,820),Image.Resampling.LANCZOS)
        buf=io.BytesIO();im.save(buf,format='JPEG',quality=78)
        print('ORIGINS_REVIEW_'+filename+':'+base64.b64encode(buf.getvalue()).decode(),flush=True)

if __name__=='__main__':
    emit(Path(__file__).resolve().parents[1]/'build')
