"""Profiles shared by the mesh, wearable pattern, sprite projection and comparison catalogue."""
from cosmetics import rows,ARMOR
from math import cos,sin,pi
BOOK={d['species']:d for d in rows('identity')}
assert len(BOOK)==227 and set(BOOK)=={d['species'] for d in rows('equipment')}
# Raised enamels. A = inlay, G = rim, W = glint, S = recess, M = body.
ART="""bell ..GGG../.GWWWG./.GMMMG./.GMSMG./.GMMMG./GGGGGGG/...A...
belt ......./GGGGGGG/GSSSSSG/GSWWWGG/GSSSSSG/GGGGGGG/.......
bolt ....GG./...GGG./..GGG../.GGGGG./...GG../..GG.../.G.....
bud ...G.../..WGG../.WGGGG./.GGGGG./.AAGAA./..AAA../...A...
candle ...G.../..GG.../..WGG../...S.../.WWWWW./..WAW../..WWW..
chain .WWW.../WSSSW../WSSSW../.WGWGG./..GSSSG/..GSSSG/...GGG.
chevron W.....W/GW...WG/.GW.WG./..GWG../A..G..A/.AA.AA./...A...
claw .W.W.W./.W.W.W./.W.W.W./.G.G.G./G.G.G../G.G.G../.......
clock ..WWW../.W.G.W./W..G..W/W..GGGW/W.....W/.W...W./..WWW..
cocoon ...W.../..WWG../.WWGGG./.GSAGG./.GGGAS./..GGA../...A...
cross WW...WW/GWW.WWG/.GWWWG./..GWG../.WWGWW./WWG.GWW/GG...GG
crown ...G.../G.WGG.G/GG.G.GG/.GGGGG./.GGAGG./.GGGGG./.......
curl ..GGG../.GWWWG./GW...GG/G..GG.G/G.G...G/.G.GGG./..G....
drill ...W.../..WW.../..SGW../.GGWWW./.SSSGG./WWWGGGG/..AAA..
egg ...WW../..WWWG./.WWWWG./.WWWWGA/.WWGGGA/..GGGA./...AA..
ember ...A.../.A.AA../.AAAA.A/AAAWAAG/AGGWGGA/.AGGGA./..AAA..
fang WWWWWWW/.WSSSW./.WSSSW./..SSS../..WSW../.WWWWW./.......
flame ...G.../..GG..G/.GGG.GG/.GAAGGG/GGAWAGG/.GAWAG./..GGG..
flare ..G.G../..GWG../.GGWGG./G.WAW.G/.GGWGG./..GWG../..G.G..
flower ..AAA../GGAAAGG/GGGWGGG/.GWWAG./GGAAAGG/.GG.GG./...A...
grin W.....W/WWSSSWW/.WWWWW./.WGWGW./..WWW../...S.../.......
heart .GG.GG./GWGGGGG/GWGGGGG/.GGGGG./..GGG../...G.../.......
hoof .WW.WW./.W...W./.G...G./.G...G./.GG.GG./..GGG../.......
horn .....W./....WW./...WWW./..WWWG./.WWWG../.WWG.../.G.....
ice ...W.../W..W..W/.W.W.W./GGWWWGG/.W.W.W./W..W..W/...W...
jewel ...G.../..WWG../.WGGGA./.WGGGA./.GGGAA./..GAA../...A...
lantern ..SSS../...S.../.SSSSS./.SAWAS./.SGWGS./.SGGGS./..SSS..
leaf .....GG/...GGWG/..GGWGG/.GGWGG./.GWGG../.WG..../W......
mask .WW..WW/WWWWWWW/WSSWSSW/WGGWGGW/.WWWWW./..WSW../..W.W..
moon ...GGW./..GG.../.GG..../.GG..../.GG...W/..GG.W./...GG..
note ...GGG./...G.G./...G.G./...G.../.GGG.../GGGG.../.GG....
pearl ..WWW../.WWWWG./WWWWGGG/WWWGGGG/WGGGGGA/.GGGAA./..AAA..
plate ..WWW../.WAAAG./WMMMMMG/WMMMMMG/GMMMMMG/.GAAAG./..GGG..
quill ....GGW/...GGWG/..GGWG./.GAWGG./.GW.G../.W...../W......
ring ..GGG../.WW..G./W.....G/G.....G/G.....G/.G...G./..GGG..
salt ..WWWW./.WWWWWA/WWWWWAA/WGGGGAA/WGGGGA./WGGGG../.......
scallop ..WWW../.WGWGW./WGWGWGW/WGWGWGW/.GGWGG./..GWG../..GAG..
seed ...A.../..AAA../.AGWGA./.AGGGA./..AGA../...A.../.......
shell ..GGG../.GMMMG./GMMWMMG/GMMMMMG/GMMMMMG/.GMMMG./..GGG..
split W....AG/.W..AG./..W.AG./...G.../..GAW../.GA..W./GA....W
spore ..WWW../.GGWGG./GWGGGWG/GGGGGGG/..AAA../..AAA../..AAA..
star ...G.../...W.../GGGWGGG/.WGGGG./..GGG../.GG.GG./.G...G.
stripe AA...../.AAA.../...AAA./GG...AA/.GGG.../...GGG./.....GG
swirl .WWWWW./WSAAAWW/WAWWWAW/WAWASAW/WAAASAW/WWSSSAW/.WWWWW.
tooth WWWWWWW/.WWGWW./.WWGWW./.WWGWW./.WG.GW./.W...W./.......
tree ...A.../.AAWAA./AAAAAAA/.AAWAA./...G.../..GGG../.GG.GG.
triad ...W.../..WWW../...W.../......./.G...A./GGG.AAA/.G...A.
trident ...G.../G.WGG.G/G..G..G/GG.G.GG/.GGGGG./...G.../...G...
twin .W...W./WWG.GWW/WWG.GWW/GGG.GGG/.G...G./..AAA../...A...
wave ......W/...WWW./..W..../.W..GGG/W..GG../..GG.../GG.....
web G..G..G/.G.G.G./..GGG../GGGWGGG/..GGG../.G.G.G./G..G..G"""
MARK={k:v.split('/') for k,v in (s.split() for s in ART.splitlines())}
assert set(MARK)=={a['figure'] for a in BOOK.values()}
for k,m in MARK.items():assert len(m)==7 and all(len(r)==7 for r in m),k
INK={'W':3,'A':7,'G':2,'M':1,'S':0}
def pattern(name):
    rows=MARK[BOOK[name]['figure']]
    if name in ('Poliwhirl','Poliwrath'):rows=[v[::-1] for v in rows]
    return rows

def anatomy(box,d):
    """Edge volumes attach at structural joints and boss plates, not texture decals."""
    kind=d['kind'];name=d['species'];profile=BOOK[name]
    edge=profile['outline'][:-1];n=int(profile['outline'][-1]);fig=profile['figure']
    twin=kind in ('boots','gauntlets')
    torso=kind in ('chestplate','cloak','robe')
    med=kind in ('charm','shield')
    cross=kind=='crossbow'
    bow=kind=='bow'
    staff=kind in ('staff','wand')
    whip=kind=='whip'
    if twin:anchor=(3.45 if kind=='boots' else 3.76,4.46,0, .58)
    elif torso:anchor=(5,4.4,.23,1)
    elif med:anchor=(4.15,2.92,.23,.87)
    elif cross:anchor=(3.45,1,.04,.67)
    elif bow:anchor=(0,3.75,.12,.77)
    elif staff:anchor=(.5,3.1 if kind=='staff' else 2.25,0,1)
    elif whip:anchor=(0,-3.48,.1,.71)
    else:anchor=(1.5,-.85 if kind=='short_spear' else -2.65,0,.76)
    # Local joint coordinates let a spur follow a bow limb, shoulder or scabbard.
    for sign in (-1,1):
        ax,ay,az,k=anchor
        def b(x,y,z,w,h,t,c):
            if bow:box(y*k+.05,sign*(ay+x*k),az+z*k,h*k,w*k,t*k,c)
            else:box(sign*(ax+x*k),ay+y*k,az+z*k,w*k,h*k,t*k,c)
        def ray(x,y,a,l,c,r=.9,tip=3,z=.15,dz=.1):
            for j in range(l):
                w=r*(1.26-.62*j/l)
                b(x+j*a[0],y+j*a[1],z+j*dz,w+.38,w+.46,w+.26,tip if j==l-1 else c)
        def gem(x,y,z,r,c):
            b(x,y,z,2*r,1.32*r,r*1.45,c);b(x,y,z,r*1.31,2*r,r*1.51,c)
            b(x-.23*sign*r,y+.28*r,z+.77*r,r*.53,r*.56,.19,3)
        b(0,0,0,2.12,2.14,1.9,4)
        # Attached feather vanes, bat membranes, foil wings, sails and scallops.
        if edge in ('feather','plume','wing','fin','leaf','mane','tuft','whisker','petal'):
            for j in range(n):
                t=(j+.5)/n;flat=edge in ('fin','whisker','wing')
                a=(.64 if flat else .2+.49*t,.67-1.08*t if flat else .75-.83*t)
                length=(7 if edge in ('plume','wing','mane') else 5)+int(t<.5)
                col=(7 if edge=='tuft' else 2 if edge in ('whisker','mane','petal') or j%2 else 1)
                ray(.45,1-1.75*t,a,length,col,1.24 if edge in ('leaf','mane','petal') else .91,7 if edge=='feather' else 2,.57-t,.17)
                if edge in ('leaf','petal','fin'):ray(.4,.93-1.75*t,a,4,5,.48,3,1.04,.12)
        elif edge in ('dragon','bat','butterfly'):
            for i in range(1,7):
                h=1.7+i*.6 if edge!='butterfly' else 3+min(i,7-i)*1.1
                lo=.73*sin(i*2.3)-1
                b(i*.77,.5*(h+lo),-.23*i,1,h-lo,1,2 if edge!='bat' else 7)
                b(i*.77,h,-.23*i,1.18,1.38,1.36,1 if edge=='dragon' else 0)
                if i in (3,6):b(i*.77,(h+lo)/2,-.23*i+.44,.45,h-lo,.37,0)
                if edge=='butterfly':b(i*.65,-1.2-abs(3-i)*.21,-.4,1,3.6-abs(i-3)*.8,.98,2 if i<5 else 0)
            ray(.4,.34,(.67,.57),8,1 if edge=='dragon' else 0,1.06,3,.44,-.19)
        elif edge in ('dome','crag','slab','rib','lobe'):
            for i in range(n):
                x=(i%2)*1.8+.46;y=1.25-(i//2)*1.55
                if edge=='slab':x,y=.65+i*.18,1.6-i*.93
                if edge=='rib':x,y=1.12*i,.48
                if edge in ('dome','lobe'):gem(x,y,.7,1.9-.14*i,7 if edge=='lobe' else 1)
                elif edge=='rib':b(x,y,.15,.88,3.6-i*.52,3.6,2)
                else:
                    size=3.85-i*.35 if edge=='slab' else 2.5
                    b(x,y,i*.42,size,1.02 if edge=='slab' else 2.67,3.4,1 if i%2 else 2)
                    b(x,y+.51,i*.42+1.67,size,.29,.24,5)
            if edge=='dome' and name!='Squirtle':
                b(.67,0,2.4,5.2,.66,.62,2)
                b(.67,1.05,2.5,3.65,1.2,.58,1)
        elif edge=='vent':
            if name=='Blastoise':
                for j in range(3):
                    r=2-j*.23
                    b(.65,1.28+j*.52,j*1.45,r*2,r*1.44,2.2,0 if j==1 else 2)
                    b(.65,1.28+j*.52,j*1.45,r*1.44,r*2,2.2,0 if j==1 else 2)
                for s in (-1,1):
                    b(.65+s*1.45,2.32,4.1,.72,3.52,.83,5)
                    b(.65,2.32+s*1.45,4.1,3.5,.72,.83,2)
                b(.65,2.32,4.06,2.31,2.31,.46,0)
                b(.65,2.18,4.32,1.56,1.02,.17,1)
            else:
                for j in range(4):b(.5,j,.2,4-j*.45,1.1,3.72-j*.32,2 if j==3 else 1)
                b(.5,3.53,.16,1.6,.37,1.61,7)
        elif edge in ('spike','horn','fang','tusk','claw','lance','ear'):
            for j in range(1 if edge in ('ear','tusk') else min(3,n)):
                a=j*1.4
                size=(7 if edge in ('lance','tusk') else 4)+n%3
                if edge=='ear':
                    ray(.3,0,(.38,.7),size+1,1,1.75,7)
                    ray(.3,0,(.38,.7),size,7,.68,2,1.38,.05)
                elif edge in ('claw','fang','tusk'):
                    for i in range(size):
                        u=i/size
                        b(.63+a*.85+1.66*sin(pi*u),.4-j*.61-i*.67,.72+u*2.6,1.73-u,1.47-.57*u,1.86-u,2 if i<size-1 else 3)
                else:ray(a,.35-j*.44,(.21+j*.14,.72-j*.18),size-j,2 if j%2==0 else 7,1.35,3)
        elif edge in ('coil','curl','wave','tail'):
            count=1 if edge!='tail' else (n//2+(sign>0 and n%2))
            for j in range(count):
                t=j/max(1,count-1)
                for i in range(10):
                    a=-pi*.79+.56*i
                    r=(2.48-.18*i)*(1 if count==1 else .76)
                    b(1.83+t*1.75+r*cos(a),1.67-t*4.6+r*sin(a),.55+j*.4+i*.09,1.55,1.58,1.5,2 if i<7 else 5)
            if edge=='wave':
                for j in range(3):ray(.4,1.33-.51*j,(.34+j*.12,.74-.14*j),6-j,2,.98,3)
        elif edge in ('candle','ember'):
            for j in range(2 if edge=='candle' else n):
                x=j*(2 if edge=='candle' else .78)
                y=1+j%2
                if edge=='candle':
                    b(x/2,0,.2,x+1,.75,.95,0)
                    b(x,y*.5,.2,.74,y+.8,.91,0)
                    b(x,y,.2,1.7,.65,1.7,7)
                for i in range(4+(j+1)%3):
                    b(x+.36*sin(i*1.9),y+i*.62,.59,1.82-i*.24,1.05,1.42-i*.15,2 if i>1 else 7)
        elif edge=='fan':
            for j in range(7):
                u=(j-3)*.33
                for i in range(4):
                    b(.53+i*sin(u),-.73+i*cos(u),1.18+.33*i,1.39,1.36,1.22,3 if i==3 else (2 if n>1 else 1))
                b(.53+3.53*sin(u),-.73+3.53*cos(u),2.47,.98,1.02,.64,7 if n==1 else 2)
            if n==3:ray(.7,1,(.36,.76),7,2,1.4,3,1.81)
        elif edge=='magnet':
            for y,c in [(-1,7),(1,2)]:
                b(1.05,y,1.4,3.5,1.12,1.8,1)
                b(3,y,1.4,1.1,1.14,1.82,c)
            b(-.35,0,1.4,.91,2.1,1.8,5)
            if n==3:gem(.3,2.1,.3,1.15,1)
        elif edge=='spoon':
            ray(0,.31,(.33,.66),6,3,.58,3)
            if n==2 or sign==1:
                gem(2.2,4.86,.51,1.42,3);b(2.2,4.95,1.68,1.24,1.75,.19,4)
        elif edge=='hood':
            for i in range(5):
                b(i*.53,i*.44-1,.1,1.4,5-i*.46,2.8,1 if i!=4 else 2)
                if i%2==0:gem(i*.53,.56,1.65,.56,2)
        elif edge in ('cord','ribbon'):
            for j in range(n):
                for i in range(6+j%3):
                    b(j*.71+.45*sin(i+j),.5-i*.7,i*.23,1.18,1.18,.92,2 if i%3==0 else 1)
        elif edge=='cap':
            b(.4,1,.25,1.52,2,1.5,7)
            for i in range(3):b(.4,2+i,.25,5.22-i*1.41,1.16,4-i*.85,1 if name=='Parasect' else 2)
            for x in (-.53,1.33):b(x,2.73,2.13,.88,.9,.51,3)
        elif edge=='bolt':
            for i,(x,y) in enumerate([(0,0),(1,1),(2,2),(1,3),(0,4),(1,5),(2,6),(3,7)]):
                b(x*.9,y*.72,.4,1.8+(i==6),1.31,1.39,0 if i==7 else (1 if n==1 else 2))
            gem(.35,.19,1.7,.91,2)
        else:raise ValueError(edge)
        # Independent secondary traits distinguish stages with a shared primary material.
        if name in ('Gloom','Vileplume'):
            for j in range(3 if name=='Vileplume' else 2):
                gem(.64+j*.95,.36+j*.53,1.94,.56,7)
                if name=='Gloom':b(.8+j,-1-j,1.49,.49,3,.68,3)
        if name=='Rufflet':
            for j in range(3):gem(j*.78,1.43-j*.56,1.7,.94,2)
        if name=='Mareep':
            for j in range(3):gem(j*.95,-.52*j,1.2,1.24,5)
            gem(2.7,-1.84,1.34,1.04,2)
        if name in ('Fletchling','Fletchinder'):
            for j in range(2 if name=='Fletchling' else 3):
                ray(1.02,j*.74,(.72,-.42),3+j,7 if not j else 1,1.15,2,.6,.16)
        if name=='Roselia':
            b(1.32,.4,1.5,1.94,1.22,2.21,1)
            for j in range(6):
                angle=pi*j/3
                gem(1.7+cos(angle)*1.38,.64+sin(angle)*1.38,2.58,.91,2 if sign==1 else 7)
            gem(1.7,.64,2.8,1.1,2 if sign==1 else 7)
        if name=='Flygon':
            gem(1.44,1,1.57,1.43,0);gem(1.44,1,2.43,1.25,2)
            ray(.54,1.44,(.39,.83),6,7,1.16,1)
        if name in ('Squirtle','Wartortle','Blastoise'):
            if name=='Squirtle':
                for i in range(4):
                    width=[3.9,4.91,3.72,1.9][i]
                    b(.73,i*.91-.3,0,width,1.12,width,2 if i==0 else 1)
                    b(.73,i*.91-.07,width*.5,.35,.6,.28,4)
            if name=='Wartortle':
                b(1.64,.86,1.59,1.55,2,2.21,2)
                for i in range(14):
                    angle=i*.5
                    b(1.7+cos(angle)*(2.15-.12*i),sin(angle)*(2.15-.12*i),2.5,1.1,1.14,.74,2 if i<11 else 3)
            if med or torso:
                for j in range(3):
                    b(-1.06,-3.62-j*1.17,2.52,2.8,1.26,1.71,7 if name=='Blastoise' else 1)
                    b(-1.06,-4.18-j*1.17,3.26,2.72,.24,.42,2)
        if name in ('Psyduck','Golduck') and (med or torso):
            if name=='Psyduck':
                b(-1.85,-4,3.36,5.38,1.53,2.84,2)
                b(-2.41,-3.15,4.26,.58,.32,.9,0)
            else:
                ray(-2.64,1.13,(.53,.71),5,1,1.23,5)
        if name in ('Dewott','Samurott','Oshawott') and (med or torso):
            for j in range(4):
                b(-1.67+j*.62,-6.1-j*.36,2.24,1.96,2.23,2.1,7 if name!='Samurott' else 1)
                b(-1.67+j*.62,-7.1-j*.36,3.26,2.02,.47,.47,2)
            if name=='Samurott':ray(-ax,1.2,(0,.73),6,2,1.85,3,2,.16)
    if torso or med:
        # Back and mantle respond to the source material, from a hard carapace to split fabric.
        depth=-3.24 if torso else -1.36
        for s in (-1,1):
            if fig in ('shell','plate','cocoon','salt','ice','mask','scallop','horn'):
                for j in range(5):
                    w=3.95-abs(2-j)*.56
                    box(s*w/2,3.4-1.73*j,depth-.48*(2-abs(2-j)),w+.15,1.86,2.32,1 if j%2 else 7)
                    box(s*w/2,4.1-1.73*j,depth-1.15-.48*(2-abs(2-j)),w,.32,.44,2)
            elif torso:
                for j in range(3):
                    u=1.24+j*1.35
                    box(s*u,-2.2+j*.36,depth-.32*j,1.63,9.6-j,1.51,7 if j==1 else 1)
                    box(s*u,-6.84+j*.91,depth-.32*j,1.63,.68,1.6,2)
    # Change the main spine and the skirt as well as the shoulders.
    if kind in ('dagger','focus_sword','short_spear'):
        for j in range(n):
            t=j/max(1,n)
            box(0,ay+1.13+3.3*t,.1,2.9-1.4*t,.44,1.38,7 if j%2 else 2)
    if fig=='tree':
        for j in range(4):box(0,ay+j*.7,1,1.3,1.13,1.53,7)
        for j in range(3):box(0,ay+3+j*.83,1,5-j*1.3,1.21,3-j*.6,1)
