"""Print sheets plotted in block coordinates. No invented waypoints or inter-realm paths."""
from collections import defaultdict
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from lands import LANDMARKS,REALMS,BOSSES,ALPHAS,DATA,HALF
from cosmetics import BUILD

PAPER='#f6f2e6'
INK='#153a36'
GOLD='#f7d499'
colors={'Alfa':'#982f23','Coto':'#935414','Bóveda':'#60457e','Frontera':'#1b5e76','Hábitat':'#286641','Taller':'#2a414b','Paraje':'#2c524c'}
@lru_cache(None)
def font(n,bold=False,serif=False):
    name='DejaVu'+('Serif' if serif else 'Sans')+('-Bold' if bold else '')+'.ttf'
    try:return ImageFont.truetype(name,n)
    except OSError:return ImageFont.load_default(size=n)
def label(d):
    return ('Alfa' if d['site'] in BOSSES else 'Coto' if d['hunt'] else 'Taller' if d['site'] in ('camp','ford')
            else {'vault':'Bóveda','edge':'Frontera','wild':'Hábitat'}.get(d.get('extra'),'Paraje'))
def plots():
    terrain=Image.open(BUILD/'relief.png').convert('RGB')
    for r,realm in enumerate(REALMS):
        left,north,right,south=[(-1536,-1536,1536,128),(-1536,-320,160,1536),(-160,-320,1536,1536)][r]
        W,H=right-left,south-north
        M,T=64,218
        im=Image.new('RGB',(W+M*2+(1344 if r else 0),T+H+(1180 if not r else 118)),PAPER)
        draw=ImageDraw.Draw(im)
        def txt(x,y,s,n=20,c=INK,bold=False,serif=False,anchor='lm'):
            draw.text((x,y),s,font=font(n,bold,serif),fill=c,anchor=anchor)
        draw.rectangle((0,0,im.width,166),INK)
        txt(M,38,'O R I G I N S     /     T R E S   C O R O N A S      •      0.8      /      0'+str(r+1),21,GOLD,True)
        txt(M,104,realm+'     /     '+['Tierras del deshielo','Cuenca del trueno','Dominio de la caldera'][r],54,PAPER,False,True)
        txt(im.width-M,46,'NORTE   ↑       •       1 px = 1 bloque',24,PAPER,True,anchor='rm')
        txt(im.width-M,107,'X aumenta al este     /     Z aumenta al sur     /     Coordenadas X, Z',23,GOLD,anchor='rm')
        im.paste(terrain.crop((left+HALF,north+HALF,right+HALF,south+HALF)),(M,T))
        draw=ImageDraw.Draw(im,'RGBA')
        def mapxy(x,z):return M+x-left,T+z-north
        for i in range(-1280,1281,256):
            if left<i<right:
                x=mapxy(i,0)[0]
                draw.line((x,T,x,T+H),(255,250,235,110),2)
                txt(x,T-25,str(i),18,bold=True,anchor='mm')
            if north<i<south:
                y=mapxy(0,i)[1]
                draw.line((M,y,M+W,y),(255,250,235,110),2)
                txt(M-7,y,str(i),16,bold=True,anchor='rm')
        draw.rectangle((M,T,M+W,T+H),outline=INK,width=4)
        x,y=mapxy(0,0)
        draw.ellipse((x-28,y-28,x+28,y+28),INK,GOLD,4)
        txt(x,y,'0',25,GOLD,True,anchor='mm')
        local=[d for d in LANDMARKS if d['r']==r or (d.get('extra')=='edge' and left+25<d['pos'][0]<right-25 and north+25<d['pos'][2]<south-25)]
        local.sort(key=lambda d:(list(colors).index(label(d)),d['pos'][2],d['pos'][0]))
        lx,ly=(M,T+H+70) if not r else (M+W+52,T+18)
        txt(lx,ly,'00    Ruina de las Tres Alas    /    Eira y taller compartido',25,INK,True)
        txt(lx,ly+45,'Los números identifican lugares. Los recursos corresponden a nodos activos o en regeneración.',21)
        cols,count=(3,15) if not r else (2,21)
        assert len(local)<=cols*count
        def badge(x,y,id,color):
            draw.ellipse((x-21,y-21,x+21,y+21),color,'#fffaeb',3)
            txt(x,y,str(id).zfill(2),18,'white',True,anchor='mm')
        for i,d in enumerate(local):
            x,_,z=d['pos']
            cat=label(d)
            color=colors[cat]
            badge(*mapxy(x,z),i+1,color)
            a,b=lx+23+(i//count)*(1020 if not r else 646),ly+128+(i%count)*(68 if not r else 82)
            badge(a,b,i+1,color)
            X=a+(930 if not r else 580)
            txt(a+35,b-12,d['name'],22,INK,True)
            txt(X,b-12,f'{x}, {z}',18,INK,anchor='rm')
            info=[cat]
            if cat=='Alfa':info+=[ALPHAS[r][BOSSES.index(d['site'])]]
            if d['hunt']:info+=[d['hunt'].title()]
            matches=[u for u in DATA if u['r']==d['r'] and u['site']==d['site']]
            res=list(dict.fromkeys(u['name'] for u in matches if u['kind']=='node'))
            if not res and not d['hunt']:res=list(dict.fromkeys(u['name'].title() for u in matches if u['kind']=='home'))[:3]
            txt(a+35,b+15,'   ·   '.join(info+res),18,color)
            draw.line((a-18,b+32,X,b+32),'#cfcec0',1)
        draw.rectangle((0,im.height-60,im.width,im.height),INK)
        txt(M,im.height-30,'DIARIO    /trigger origins set 180       •       CAZA    /trigger origins set 131       •       ALFA    /trigger origins set 84',20,GOLD,True)
        txt(im.width-M,im.height-30,'ATLAS DE EXPEDICIÓN       /       '+realm.upper(),19,PAPER,True,anchor='rm')
        im.save(BUILD/f'{realm}.png')
if __name__=='__main__':plots()
