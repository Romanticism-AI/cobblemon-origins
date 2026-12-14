"""Original 24px stepped silhouettes, exported as vanilla sprite layers and atlas entries."""
from PIL import Image,ImageDraw
from io import BytesIO
from math import sin,cos,pi
from trades import CAT
from cosmetics import NS
from models import write

def icon(d):
    canvas=Image.new('L',(24,24))
    q=ImageDraw.Draw(canvas)
    k,t=d['shape'],d['stage']
    def poly(*args,c=1):q.polygon(args,fill=c)
    def oval(a,b,x,y,c=1):q.ellipse((a,b,x,y),c)
    def line(*args,c=2,w=1):q.line(args,fill=c,width=w)
    if k in ('ring','pendant','relic'):
        if k=='ring':
            oval(4,6,19,21,2);oval(7,9,16,18,0)
            line(6,10,8,8,14,7,c=3);poly(8,6,11,2,16,3,19,6,14,11,9,10)
        elif k=='pendant':
            line(2,2,6,8,12,11,18,8,21,2,w=2)
            poly(12,7,19,13,12,22,5,13,c=2);poly(12,9,16,13,12,19,8,13)
        else:
            poly(3,5,11,8,12,2,14,8,21,5,18,16,12,21,5,16,c=2)
            poly(5,9,10,10,12,6,15,10,19,9,16,16,12,19,7,16)
            oval(9,11,15,16,2)
        for j in range(t):
            a=(8+j*3 if t>1 else 12)
            oval(a,5 if k=='ring' else 12,a+1,6 if k=='ring' else 13,3)
    elif k in ('feather','leaf','wing'):
        poly(4,17,5,11,12,5,21,2,20,9,16,11,20,11,15,16,8,18)
        line(2,21,17,6,w=2)
        for i in range(2+t):
            j=i*2
            if k=='wing':line(6+j,16-j,10+j,21-j,c=1,w=2)
            else:line(7+j,14-j,6+j,11-j,c=2)
    elif k in ('tail','magnet'):
        q.arc((3,3,20,19),-45,228,1,5)
        if k=='magnet':line(3,7,5,4,c=2,w=4);line(18,5,20,8,c=2,w=4)
        else:
            poly(3,13,2,5,8,2,14,5,12,10,8,9,10,7,7,6,6,12)
            line(19,10,21,5,20,2,w=2,c=2)
            for j in range(t):line(9+j*3,15,9+j*3,18,c=2)
    elif k in ('shell','scale','egg','ore'):
        if k=='egg':oval(5,2,18,21)
        elif k=='ore':poly(2,11,6,5,14,3,21,9,19,18,8,21,3,17)
        else:poly(3,8,9,3,16,3,21,9,20,16,12,21,4,17)
        if k=='shell':
            poly(4,10,8,6,15,5,19,10,17,15,11,18,6,15,c=2)
            poly(7,10,10,7,14,7,17,10,15,14,10,15)
            for a,b,x,y in [(7,10,3,9),(14,7,16,3),(15,14,19,17),(10,15,9,19)]:line(a,b,x,y)
        else:
            for j in range(t+1):oval(7+j*2,7+j*3,10+j*2,9+j*3,2)
    elif k in ('fang','spoon','hoof'):
        if k=='spoon':
            oval(11,2,20,12);oval(13,4,18,10,2);line(15,10,3,21,c=1,w=3)
        else:
            poly(2,20,8,14,11,6,15,2,21,5,19,12,14,17,8,20)
            line(10,7,19,13,w=2)
            if k=='hoof':oval(3,14,11,21,2)
    elif k in ('bud','flame','fur','crystal'):
        poly(4,18,2,10,7,14,6,6,10,10,14,2,16,12,21,7,19,18,13,21,9,21)
        if k=='bud':oval(5,4,17,15,2);line(7,11,11,6,15,11,c=1,w=2)
        else:poly(8,18,10,12,12,15,15,9,16,16,12,20,c=2)
        if k=='crystal':line(14,2,10,17,c=3)
    elif k=='fish':
        poly(2,13,5,8,12,5,17,8,21,4,20,11,22,15,17,13,11,17,5,17)
        line(4,15,10,15,16,11,w=2);oval(6,10,7,11,3)
    elif k=='star':
        poly(*[(int(12+cos(i*pi/5-1.57)*(10 if i%2==0 else 5)),int(12+sin(i*pi/5-1.57)*(10 if i%2==0 else 5))) for i in range(10)]);oval(9,9,15,15,2)
    elif k in ('wood','cloth'):
        poly(3,13,13,3,20,5,21,11,11,21,4,19)
        oval(3,12,12,21,2);oval(5,14,10,19);line(8,15,9,17,7,18)
        line(11,7,17,13,w=2 if k=='cloth' else 1)
    elif k in ('cup','bell'):
        oval(13,8,21,16,2);oval(15,10,19,14,0);poly(3,6,16,6,15,17,12,20,7,20,4,17)
        oval(3,4,16,9,2);line(4,14,15,14,c=2,w=2)
    else:oval(3,3,20,20);oval(6,6,10,9,3);line(8,17,15,16,17,12,w=2)
    base=bytes.fromhex(d['base']);accent=bytes.fromhex(d['accent'])
    result=Image.new('RGBA',canvas.size)
    for y in range(1,23):
        for x in range(1,23):
            v=canvas.getpixel((x,y))
            near=[canvas.getpixel((x+i,y+j)) for i,j in [(-1,0),(0,-1),(0,1),(1,0)]]
            if not v:
                if any(near):result.putpixel((x,y),(32,31,45,255))
                continue
            # Facets and edge highlights. Each tier has its own enamel glints.
            f=.63 if 0 in near[2:] else 1.2 if 0 in near[:2] else 1-((y+x)//6)*.038
            rgb=base if v==1 else accent if v==2 else (255,249,214)
            lift=28 if 0 in near[:2] else (10 if (3*x+y+d['code'])%11==0 else 0)
            result.putpixel((x,y),tuple(min(255,int(ch*f)+lift) for ch in rgb)+(255,))
    for i in range(t):
        x=20-3*i
        for dx,dy in [(0,0),(0,1),(1,0),(-1,0),(0,-1)]:result.putpixel((x+dx,20+dy),tuple(accent if dx or dy else (255,255,231))+(255,))
    buf=BytesIO()
    result.save(buf,format='PNG')
    return buf.getvalue()
def export_sprites(z):
    rules=[]
    base={'parent':'item/generated','textures':{'layer0':'minecraft:item/echo_shard'}}
    for code,d in sorted(CAT.items()):
        path='item/sprite/'+str(code)
        write(z,'assets/'+NS+'/textures/'+path+'.png',icon(d))
        write(z,'assets/'+NS+'/models/'+path+'.json',dict(parent='minecraft:item/generated',textures=dict(layer0=NS+':'+path)))
        rules.append(dict(predicate=dict(custom_model_data=430000+code),model=NS+':'+path))
    write(z,'assets/'+NS+'/models/item/base/echo_shard.json',base)
    rules.append(dict(predicate=dict(custom_model_data=435000),model=NS+':item/base/echo_shard'))
    write(z,'assets/minecraft/models/item/echo_shard.json',dict(base,overrides=rules))
