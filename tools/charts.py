"""Print sheets plotted in block coordinates. No invented waypoints or inter-realm paths."""
from collections import defaultdict
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from lands import LANDMARKS,REALMS,BOSSES,ALPHAS,DATA,HALF
from cosmetics import BUILD

PAPER='#f6f2e6'
INK='#153a36'
GOLD='#f7d499'
colors={'Altar':'#116579','Alfa':'#982f23','Coto':'#935414','Bóveda':'#60457e','Frontera':'#1b5e76','Hábitat':'#286641','Taller':'#2a414b','Paraje':'#2c524c'}
@lru_cache(None)
def font(n,bold=False,serif=False):
    name='DejaVu'+('Serif' if serif else 'Sans')+('-Bold' if bold else '')+'.ttf'
    try:return ImageFont.truetype(name,n)
    except OSError:return ImageFont.load_default(size=n)
def label(d):
    return ('Altar' if d['site']=='altar' else 'Alfa' if d['site'] in BOSSES else 'Coto' if d['hunt'] else 'Taller' if d['site'] in ('camp','ford')
            else {'vault':'Bóveda','edge':'Frontera','wild':'Hábitat'}.get(d.get('extra'),'Paraje'))
def plots():
    terrain=Image.open(BUILD/'relief.png').convert('RGB')
    for r,realm in enumerate(REALMS):
        left,north,right,south=[(-1960,-2016,1960,170),(-2020,-805,175,2016),(-175,-805,2020,2016)][r]
        W,H=right-left,south-north
        M,T=64,218
        im=Image.new('RGB',(W+M*2+(1344 if r else 0),T+H+(1180 if not r else 118)),PAPER)
        draw=ImageDraw.Draw(im)
        def txt(x,y,s,n=20,c=INK,bold=False,serif=False,anchor='lm'):
            draw.text((x,y),s,font=font(n,bold,serif),fill=c,anchor=anchor)
        draw.rectangle((0,0,im.width,166),INK)
        txt(M,38,'O R I G I N S     /     T R E S   C O R O N A S      •      0.15      /      0'+str(r+1),21,GOLD,True)
        txt(M,104,realm+'     /     '+['Tierras del deshielo','Cuenca del trueno','Dominio de la caldera'][r],54,PAPER,False,True)
        txt(im.width-M,46,'NORTE   ↑       •       1 px = 1 bloque',24,PAPER,True,anchor='rm')
        txt(im.width-M,107,'X aumenta al este     /     Z aumenta al sur     /     Coordenadas X, Z',23,GOLD,anchor='rm')
        im.paste(terrain.crop((left+HALF,north+HALF,right+HALF,south+HALF)),(M,T))
        draw=ImageDraw.Draw(im,'RGBA')
        def mapxy(x,z):return M+x-left,T+z-north
        for i in range(-1792,1793,256):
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
        cols,count=(3,15) if not r else (2,23)
        assert len(local)<=cols*count
        def badge(x,y,id,color):
            draw.ellipse((x-21,y-21,x+21,y+21),color,'#fffaeb',3)
            txt(x,y,str(id).zfill(2),18,'white',True,anchor='mm')
        for i,d in enumerate(local):
            x,_,z=d['pos']
            cat=label(d)
            color=colors[cat]
            badge(*mapxy(x,z),i+1,color)
            a,b=lx+23+(i//count)*(1290 if not r else 660),ly+128+(i%count)*(68 if not r else 112)
            badge(a,b,i+1,color)
            X=a+(1190 if not r else 580)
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

def continent(areas):
    """Shared graticule and biome labels fixed to dry ground."""
    side=2048
    im=Image.new('RGB',(3000,2400),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,col=INK,b=False,serif=False,anchor='lm'):
        d.text((x,y),s,font=font(n,b,serif),fill=col,anchor=anchor)
    d.rectangle((0,0,3000,176),INK)
    text(68,48,'O R I G I N S      /      A T L A S   D E   C A M P O      •      0.15',23,GOLD,True)
    text(65,116,'Tres Coronas',67,PAPER,False,True)
    text(2930,58,'21 SUBBIOMAS     /     3 REINOS      •      NORTE ↑',25,PAPER,True,False,'rm')
    text(2930,114,'4.096 × 4.096 bloques    ·    1 píxel por cada 2 bloques',29,GOLD,False,False,'rm')
    im.paste(Image.open(BUILD/'relief.png').convert('RGB').resize((side,side),Image.Resampling.LANCZOS),(64,230))
    d=ImageDraw.Draw(im,'RGBA')
    colors=['#154d75','#225238','#962f23']
    def badge(i,x,y,r):
        d.ellipse((x-r,y-r,x+r,y+r),colors[(i-1)//7] if i else INK,'#fff8dc' if i else GOLD,3)
        text(x,y,str(i).zfill(2),r,'#fff8dc',True,False,'mm')
    for tick in range(-1536,1537,512):
        a=1088+tick//2
        text(a,202,str(tick),20,INK,True,False,'mm')
        text(57,a+166,str(tick),16,INK,True,False,'rm')
        d.line((a,230,a,2278),(255,255,245,55),2)
        d.line((64,a+166,2112,a+166),(255,255,245,55),2)
    d.rectangle((64,230,2112,2278),outline=INK,width=4)
    badge(0,1088,1254,32)
    badge(0,2196,276,24)
    text(2244,274,'Ruina de las Tres Alas',34,INK,False,True)
    text(2930,275,'0, 0',23,INK,True,False,'rm')
    for j,realm in enumerate(REALMS):
        t=383+635*j
        d.line((2170,t-49,2930,t-49),colors[j],4)
        text(2170,t,realm,45,colors[j],False,True)
        text(2930,t,'3.000.000 bloques',27,colors[j],True,False,'rm')
        for k in range(7):
            i=7*j+k
            item=areas[i]
            x,_,z=item['pos']
            y=t+91+k*71
            badge(i+1,1088+x//2,1254+z//2,30)
            badge(i+1,2196,y,23)
            text(2244,y,item['name'],29)
            text(2930,y,f"{item['area']:,}".replace(',','.'),26,INK,True,False,'rm')
    d.rectangle((109,2164,411,2250),INK)
    text(260,2190,'512 bloques',20,PAPER,True,False,'mm')
    for k in range(4):d.rectangle((132+64*k,2215,196+64*k,2228),GOLD if k%2 else PAPER)
    d.rectangle((0,2325,3000,2400),INK)
    text(64,2360,'SUPERFICIE TERRESTRE    /    9.000.000 de bloques antes de las construcciones. Se excluyen el agua y el asentamiento común.',24,PAPER)
    text(2930,2360,'X  →  ESTE     •     Z  ↓  SUR',22,GOLD,True,False,'rm')
    im.save(BUILD/'Continente.png')


def pilgrimage():
    """Field reference for reaching a mine entrance, altar or open court."""
    from lands import here,LEVELS
    chart=Image.new('RGB',(2200,1450),PAPER)
    side=1450
    with Image.open(BUILD/'relief.png') as relief:
        chart.paste(relief.resize((side,side),Image.Resampling.LANCZOS))
    d=ImageDraw.Draw(chart)
    hues=['#225476','#235239','#923b21']
    def line(x,y,label,n,ink=INK,bold=False,anchor='lm',serif=False):
        d.text((x,y),label,fill=ink,font=font(n,bold,serif),anchor=anchor)
    def pin(x,y,tag,c,rad):
        if tag=='A':
            points=[(x-rad-5,y),(x,y-rad-5),(x+rad+5,y),(x,y+rad+5)]
            d.polygon(points,fill=c,outline=GOLD,width=4)
        else:
            d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=c,outline=PAPER,width=4)
        line(x,y,tag,round(rad*1.05),PAPER,True,'mm')
    def mark(a,b,tag,c):
        pin(round((a+HALF)*side/4096),round((b+HALF)*side/4096),tag,c,30)
    mark(0,0,'0',INK)
    line(54,62,'O R I G I N S     /     T R E S   C O R O N A S',23,PAPER,True)
    line(side-50,63,'N  ↑',31,PAPER,True,'rm')
    line(55,1359,'512 bloques',24,PAPER)
    for i in range(4):
        d.rectangle((55+45*i,1390,100+45*i,1400),GOLD if i%2 else PAPER)
    d.rectangle((side,0,2200,200),INK)
    line(1502,49,'GUÍA DE CAMPO     /     VERSIÓN 0.15',22,GOLD,True)
    line(1500,127,'La ruta de los alfas',55,PAPER,serif=True)
    line(1504,253,'0   Tres Alas     ·     A   Altar del reino',29,INK,True)
    line(1504,300,'Los números señalan el nivel de acceso.',26)
    for r,name in enumerate(REALMS):
        t=372+r*326
        c=hues[r]
        d.line((1504,t-23,2147,t-23),fill=c,width=3)
        line(1502,t+23,name,42,c,False,'lm',True)
        line(2145,t+26,'X    /    Z',23,c,True,'rm')
        for j,k in enumerate(['mine','temple','peak','altar']):
            x,_,z=here(r,k)
            label=str(LEVELS[j]) if j<3 else 'A'
            mark(x,z,label,c)
            h=t+92+54*j
            pin(1528,h,label,c,21)
            desc=ALPHAS[r][j] if j<3 else 'Altar de '+name
            line(1578,h,desc,29,INK,True)
            line(2144,h,f'{x}   /   {z}'.replace('-','−'),28,INK,False,'rm')
    line(1505,1353,'Nivel 3   ·   La marca indica la entrada de la mina.',24,INK,True)
    line(1505,1399,'Activa las dos luces en orden antes de combatir.',24)
    chart.save(BUILD/'ORIGINS-Ruta-0.15.png')
