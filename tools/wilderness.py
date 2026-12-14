"""Microrelief and object layers. Nothing is placed on harvest pads, bridges or paths."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from continent import PROFILES
from lands import HALF,SIZE

def seed(rng,zone,hab,canopy,wobble,fine,protected,water,height,put,box,blocks,block):
    discs={r:[(i,j) for i in range(-r,r+1) for j in range(-r,r+1) if i*i+j*j<=r*r+r*.45] for r in range(8)}
    def crown(a,y,b,r,mat):
        for i,j in discs[r]:
            if i*i+j*j>=r*r-1 and rng.random()<.2:continue
            if not blocks[y-48,b+HALF+j,a+HALF+i]:put(a+i,y,b+j,mat)
    # Forest understory, ruins of fire, limestone chimney caps, emergent old-growth.
    for _ in range(132000):
        x,z=rng.randrange(16,SIZE-16),rng.randrange(16,SIZE-16)
        a=x-HALF;b=z-HALF;y=int(height[z,x])
        if y>103 or protected[z,x] or water[z,x] or blocks[y-47,z,x]:continue
        p=PROFILES[hab[z,x]][-1]
        f=canopy[z,x]*.45+wobble[z,x]*.55+fine[z,x]*.35
        chance=rng.random()
        if p in ('pines','larch','amber','rain','giants','orchard','delta','chaparral'):
            if f<-.55 or chance<(.77 if p=='chaparral' else .43 if p in ('delta','orchard') else .13):continue
            wood,leaf={'pines':('spruce','spruce'),'larch':('spruce','birch'),'amber':('oak','azalea'),
                'rain':('jungle','jungle'),'giants':('dark_oak','dark_oak'),'orchard':('oak','flowering_azalea'),
                'delta':('mangrove','mangrove'),'chaparral':('acacia','acacia')}[p]
            trunk=wood+'_log';leaves=leaf+'_leaves'
            h=rng.randrange(5,10)
            if p in ('giants','rain'):h+=rng.randrange(4,11)
            if p in ('orchard','chaparral'):h-=1
            box(a,y,b,a,y+h,b,trunk)
            if p in ('pines','larch'):
                for k in range(h//2+1):
                    radius=1+(k//2 if p=='pines' else k%3)
                    crown(a,y+h-k,b,radius,leaves)
                    if p=='pines' and k%2==0:crown(a,y+h-k+1,b,radius-1,'snow_block')
            elif p in ('giants','rain','delta'):
                for dx,dz in ((1,0),(-1,0),(0,-1),(0,1)):
                    ext=rng.randrange(2,5)
                    for r in range(1,ext+1):
                        X,Z=a+r*dx,b+r*dz
                        box(X,y-2,Z,X,y+ext+1-r,Z,'mangrove_roots' if p=='delta' else trunk)
                        put(X,y+h-ext+r-1,Z,trunk)
                        put(X,y+h-ext+r,Z,trunk)
                    crown(X,y+h,Z,3,leaves)
                    if p=='rain':box(X,y+h-5,Z+1,X,y+h,Z+1,'mangrove_roots')
                for k,r in enumerate((5,4,2)):crown(a,y+h+k,b,r,leaves)
            else:
                for k,r in enumerate((2,3,3,2) if p!='chaparral' else (4,3)):crown(a,y+h-2+k,b,r,leaves)
        elif p in ('ice','ridge','karst','fjord','caldera','mesa','lava','salt'):
            if f<.42 or chance<.65:continue
            rock=PROFILES[hab[z,x]][5]
            if p=='salt':rock='calcite'
            if p in ('ice','fjord'):rock='packed_ice'
            h=rng.randrange(2,9) if p not in ('salt','mesa') else rng.randrange(1,5)
            for j in range(h):
                radius=max(0,2-(j*3//h))
                if p=='mesa' and j==h-1:radius=2
                material=rock
                if p=='lava' and j%4==2:material='magma_block'
                if p=='ice' and j==0:material='blue_ice'
                for u,v in discs[radius]:
                    X,Z=a+u+(j//4 if p=='ice' else 0),b+v
                    box(X,y-2 if not j else y+j,Z,X,y+1+j,Z,material)
        elif p=='heath' and f>.25:
            if chance<.07:
                box(a,y,b,a,y+4,b,'birch_log')
                for j in range(3):crown(a,y+4+j,b,3-j,'birch_leaves')
            elif chance<.42:crown(a,y+1,b,1,'azalea_leaves')
        elif p=='dune' and chance<.054:
            for j in range(3):crown(a,y+1+j,b,1 if j==0 else 0,'acacia_leaves')
    # Granite tors, striated sandstone tables and snow stacks with asymmetric skirts.
    for _ in range(4800):
        x,z=rng.randrange(20,SIZE-20),rng.randrange(20,SIZE-20)
        a=x-HALF;b=z-HALF;y=int(height[z,x])
        if protected[z-12:z+13,x-12:x+13].any() or water[z,x] or y>97:continue
        kind=PROFILES[hab[z,x]][-1]
        if kind not in ('ice','caldera','karst','ridge','mesa','dune','heath','lava','fjord'):continue
        cold=hab[z,x]<7
        material='packed_ice' if kind=='ice' else 'red_sandstone' if kind in ('mesa','dune') else PROFILES[hab[z,x]][5]
        count=rng.randrange(2,6)
        for j in range(count):
            X,Z=a+rng.randrange(-5,6),b+rng.randrange(-5,6)
            h=int(height[Z+HALF,X+HALF])
            if h>98 or h<64:continue
            peak=(rng.randrange(6,18) if kind in ('karst','mesa','ridge','caldera') else rng.randrange(3,8))
            r=rng.randrange(2,5)
            for t in range(peak):
                width=max(1,r-(t*3//peak)) if kind!='mesa' else r-int(peak*.24<t<peak*.82)
                mat=material
                if kind=='mesa' and (t+h)%7==2:mat='yellow_terracotta'
                if cold and t==peak-1:mat='snow_block'
                for u,v in discs[width]:
                    xx=X+u+t//6
                    box(xx,h+t if t else h-6,Z+v,xx,h+t,Z+v,mat)
    # Small colonies grow on patches instead of equally spaced individual cells.
    for _ in range(33000):
        x,z=rng.randrange(8,SIZE-8),rng.randrange(8,SIZE-8)
        if water[z,x] or protected[z,x] or fine[z,x]<-.1:continue
        profile=PROFILES[hab[z,x]][-1]
        pool={'amber':['brown_mushroom','red_mushroom','fern'],'heath':['short_grass','cornflower','dandelion'],
          'rain':['fern','moss_carpet'],'delta':['fern','moss_carpet'],'orchard':['poppy','allium','short_grass'],
          'giants':['red_mushroom','moss_carpet'],'pines':['fern'],'larch':['lily_of_the_valley','fern'],
          'chaparral':['dead_bush'],'mesa':['dead_bush'],'dune':['dead_bush']}.get(profile)
        if not pool:continue
        m=rng.choice(pool)
        for j in range(rng.randrange(3,12)):
            u=x+rng.randrange(-5,6);v=z+rng.randrange(-5,6)
            y=int(height[v,u])
            if water[v,u] or protected[v,u] or blocks[y-47,v,u]:continue
            if m=='dead_bush':
                if blocks[y-48,v,u] not in [block('terracotta'),block('coarse_dirt')]:continue
            elif blocks[y-48,v,u] not in [block('grass_block'),block('podzol'),block('moss_block')]:continue
            put(u-HALF,y+1,v-HALF,m)
    print('Canopy and geology complete',flush=True)

def render(build,blocks,surface,height,ids,palette,sea,hab):
    # Orthographic cartography at one pixel per column. Relief uses two scales.
    palette.update(tuff='727061',mud='6c6350',sandstone='e1c38b',smooth_sandstone='f5daa1',
      podzol='886039',rooted_dirt='897449',diorite='c9c7b7',deepslate='525b6c',andesite='a3a29d',
      dark_oak_leaves='254831',jungle_leaves='246740',mangrove_leaves='4e803b',flowering_azalea_leaves='bf8685',
      obsidian='3b3046',magma_block='e57c26',smooth_red_sandstone='df9252',sand='f5d595',granite='ae7259',
      yellow_terracotta='df9e42',mangrove_roots='544b37',clay='a4b8b6',cherry_leaves='e2a9bd',moss_carpet='607a3c')
    colors=np.array([list(bytes.fromhex(palette.get(k,'786d69'))) for k in ids],dtype='uint8')
    out=np.empty((SIZE,SIZE,3),dtype='uint8')
    base=gaussian_filter(height.astype('f'),4)
    cur=surface.astype('f')
    sy,sx=np.gradient(cur)
    by,bx=np.gradient(base)
    light=np.clip((sy+sx)*.062,-.24,.27)+np.clip((by+bx)*.37,-.30,.32)
    del sy,sx,bx,by,cur
    for t in range(0,SIZE,128):
        s=np.s_[t:t+128,:]
        iy,ix=np.ogrid[t:t+128,0:SIZE]
        col=colors[blocks[surface[s],iy,ix]].astype('f')
        col*=1+light[s][:,:,None]
        below=np.clip((63-base[s])/12,0,1)[:,:,None]
        ocean=(1-below)*np.array([99,184,177])+below*np.array([22,67,87])
        out[s]=np.uint8(np.clip(np.where(sea[s][:,:,None],ocean,col),0,255))
    image=Image.fromarray(out)
    image.save(build/'relief.png')
    image.save(build/'relief.webp',quality=91,method=4)
