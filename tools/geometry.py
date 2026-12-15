"""Hand-authored voxel silhouettes. Centres relative to the item pivot, front toward +Z.
The same solids feed the Minecraft export, editor files and orbit viewer.
"""
from math import cos, sin, pi
from heraldry import anatomy,pattern,INK,BOOK


def sculpt(item, state='idle'):
    kind, f, n = item['kind'],item['family'],int(item['stage'])
    profile=BOOK[item['species']]
    edge=profile['outline'][:-1]
    cut=int(profile['outline'][-1])
    marks=pattern(item['species'])
    # Palette indices: shadow, body, accent, light, dark body, edge, bright accent, leather.
    cubes=[]
    both=(-1,1)

    def box(x,y,z,w,h,d,c):
        assert min(w,h,d)>0
        cubes.append([round(v,3) for v in (x,y,z,w,h,d)]+[c])

    def badge(x,y,z,u):
        u*=.72
        for j,line in enumerate(marks):
            for i,ch in enumerate(line):
                if ch!='.':
                    box(x+(i-3)*u,y+(3-j)*u,z,u*1.005,u*1.005,.44 if ch=='S' else .57,INK[ch])

    def bud(x,y,z,r,c=2):
        box(x,y,z,2*r,1.25*r,1.3*r,c)
        box(x,y,z,1.25*r,2*r,1.35*r,c)
        box(x-.23*r,y+.28*r,z+.7*r,.53*r,.48*r,.18,3)

    def grip(y,h,w):
        box(0,y,0,w,h,w,7)
        for i in range(4):
            box(0,y+(i-1.5)*h/4,0,w+.14,.33,w+.14,0)
        for s in both:
            box(0,y+s*h/2,0,w+.55,.6,w+.55,2)

    def plume(x,y,z,sign,up,length,c):
        for i in range(length):
            box(x+sign*.69*i,y+up*(i*.63+i*i*.052),z-.07*i,1.06,1.89-.089*i,.68,
                3 if i==length-1 else c)

    if kind=='charm':
        # Narrow waist and pendant cut.
        cut=int(item['series'])%5
        for j in range(-5,6):
            end=max(0,abs(j)-2)
            w=4.96+.16*n-end*(.55+.13*cut)-(.24*abs(j) if edge in ('tuft','leaf','spike') else 0)
            if cut==0 and j<0:w+=j*.39
            if cut==3 and j>0:w-=.25*j
            w=max(1.42,w)
            if j==-5:w=max(w,2.49)
            if j==4:w=max(w,3.12)
            box(0,j-.5,0,w*2,1,1.45,0)
            box(0,j-.5,.91,w*2-.54,1,.5,2 if abs(j)==5 else 4)
            for s in both:
                box(s*(w-.6),j-.5,1.18,.94,1,.58,6 if j%3 else 2)
        box(0,-.5,1.25,6.35,6.35,.68,1)
        box(0,-.5,1.61,5.64,5.64,.39,0)
        badge(0,-.5,1.91,.98)
        for s in both:
            box(1.28*s,5.7,0,.72,2.6,1.01,2)
            for j in range(n):
                bud(s*(j*1.21+.68),3.58,1.25,.51,2)
        box(0,7,0,3.3,.65,1.03,6)
        for i in range(n):
            x=(i-(n-1)/2)*2.18
            box(x,-5.91,0,.46,1.25,.54,2)
            bud(x,-6.76,.03,.81,1 if i==0 else 2)
        if cut in (1,2):
            for s in both: plume(4.16*s,1,.03,s,1,n+2,1)
    elif kind=='shield':
        angular=f in ('geodude','beldum','nacli','bergmite','rhyhorn')
        width=5.2+n*.45
        for j in range(-6,7):
            cut=(0 if abs(j)<5 else 1+(abs(j)-5)*1.4) if angular else (abs(j)/6)**2.8*3.5
            if f in ('piplup','rhyhorn') and j<0: cut+=-j*.32
            w=width-cut
            box(0,j,0,2*w,1,1.65,0)
            box(0,j,.84,w*2-.35,1,.65,2 if abs(j)==6 else 4)
            for s in both:
                box(s*(w-.6),j,1.18,.84,.94,.55,5 if j%3 else 2)
        box(0,0,1.13,7.2,7.2,.7,1)
        box(0,0,1.65,5.9,5.9,.42,0)
        badge(0,0,1.98,1)
        box(0,0,-1.95,1,5,1,7)
        for s in both:
            box(0,2.2*s,-1.39,1.4,1,1.4,2)
            for j in range(n):
                box(s*(3.65+.38*j),3.5-j*2.9,1.45,.62,.62,.68,3)
            if f=='squirtle' and n>=2: plume(s*4.4,3,.55,s,1,n+1,5)
            if f=='shellder':
                for j in (-1,0,1): plume(s*4.55,j*3,.3,s,j,n+1,5)
            if f=='spheal':
                for j in (0,1): plume(3*s,-2-j,.95,s,-j,3,2)
            if f=='beldum':
                for j in both: plume(s*2.75,j*2.8,1.6,s,j,2+n//2,2)
            if f=='piplup': box(2.1*s,6.1,1,.8,2.6,1,2)
            if f=='nacli': box(3.3*s,4.9,1.45,1.8,2.1,1.4,2)
        if f=='piplup': box(0,6.1,1,1,3.7,1,2)
        if f=='rhyhorn':
            for j in range(n+2): box(0,0,2.5+j*.62,2-.35*j,2-.35*j,.75,5 if j%2 else 2)
        if f=='turtwig':
            box(0,5.4,1.45,1,3,1,7)
            box(0,6.1,1.65,1+1.3*n,1.55,1.6,1)
            box(0,7.1,1.65,n,1.3,1.4,5)
        if f=='geodude':
            for s in both:
                for j in range(1+n): box(s*(j-1.5)*1.45,s*4.5,1.25,1.35,1.45,.88+(j%2)*.4,1)
    elif kind in ('focus_sword','dagger','short_spear'):
        spear=kind=='short_spear'
        dagger=kind=='dagger'
        low=-2.65 if dagger else -.6 if spear else -2.25
        grip(-4.7,4 if dagger else 4.7,1.3)
        box(0,-7,0,1.9,1,1.7,1)
        bud(0,-7,.86,.62)
        box(0,low-.36,0,4.3+.55*n,1,1.6,0)
        if spear: box(0,-1.75,0,1.16,3,1.12,4)
        for s in both:
            plume(s*1.65,low,.05,s,-1 if f in ('houndour','zubat','gastly') else 1,1+n,1)
            if f=='charmander' and n==3:
                for j in range(3): box(s*(2.4+j),low+.4+j*.7,-.18,1,2.5+j*.75,.8,4)
            if f=='dreepy': box(s*1.6,low+.8,0,.9,2.5,1.8,4)
            if f=='weedle' and n==3: box(2.6*s,low+1.5,0,.62,3,.8,3)
        # The blade is lofted from a spine and two differently ground edges.
        # Long profiles share a socket but the leading edge follows the source material.
        hook=edge in ('claw','fang','tuft','beak','horn','bat','blade','curl','flame')
        fork=edge in ('ear','fin','antler','lobe','rib','vent','fan','wing')
        broad=edge in ('slab','ice','crag','shell','plate','leaf','dome','salt')
        length=(9 if dagger else 12 if spear else 14)+n
        last=0
        for i in range(length):
            t=i/(length-1)
            y=low+.52+i*.79
            x=(2.15+.36*cut)*(t*t*1.7-.7*t) if hook or dagger else .29*(cut-2)*sin(t*pi)
            if f=='scyther':x=5*t*t-1.6*t
            w=(1.32+.08*n+.44*broad)*max(.14,1-t**(2 if dagger else 4))
            if spear:w=(.39+1.55*sin(pi*t)**1.7)*(1-.57*t)
            if hook:w*=1.1-.3*t
            if i and abs(x-last)>.47:box((x+last)/2,y-.37,0,abs(x-last)+.37,.65,1,1)
            last=x
            box(x,y,0,w*2,.82,1.08-.41*t,1)
            box(x-w+.04,y,0,.54,.82,1.09-.39*t,4 if i%4 else 7)
            box(x+w,y,0,.47,.82,.71-.31*t,3 if i<length//2 or i>=length-3 else 5)
            if i<length-2:
                for sign in both:box(x-w*.36,y,sign*(.57-.19*t),.43,.82,.25,2 if i>1 else 7)
            if i in (2,3,4) and fork:
                for sign in both:
                    for j in range(1,1+min(4,i-1+cut//2)):
                        box(x+sign*(w+j*.52),y+j*.63,-.26,.71,1.24,.66,5 if j==i-1 else 7)
            if edge in ('flame','crag','thorn','spike') and i in (3,6,9):
                plume(x-w+.23,y,-.22,-1,1,n+1,2)
        # Counterweight and open knuckle guard.
        for sign in both:
            box(sign*1.24,low-.58,0,.66,1.88,1.32,2)
            if spear:
                for j in range(4):
                    box(sign*(1.58+.33*j),low-.49-j*.48,0,.75,.93,.94,7 if j==3 else 1)
        if dagger:
            for j in range(6):box(-1.34-.79*sin(j*pi/5),-2.96-.66*j,0,.81,.87,.96,2 if j in (0,5) else 4)
        box(0,low,.84,2.5,2.55,.6,4)
        badge(0,low,1.2,.44)
    elif kind in ('wand','staff','whip'):
        whip=kind=='whip'
        grip(-5.15,3.65,1.22)
        box(0,-7.2,0,1.85,.8,1.8,1)
        if whip:
            for i in range(25):
                t=i/24
                a=t*pi*1.55
                x=-4.9*sin(a)*(1.22-.5*t)
                y=-3.2+5*(1-cos(a))
                box(x,y,.55*sin(2*a),1.28,1.18,1.15,2 if i%4==1 else 1 if i%2 else 4)
            for s in both:
                if f in ('budew','bulbasaur'): plume(x+s*.5,y,.5,s,1,n+1,1)
            if f=="ekans":
                for s in both: box(x+s*1.35,y,.15,.7*n,1.4+n,1,2)
            if f=="joltik":
                for s in both: plume(x,y,.45,s,1,1+n,2)
            bud(x,y,.4,1.45,0)
            badge(x,y,1.35,.45)
            if f=='bulbasaur':
                for i in range(n*2):
                    a=i*pi/n
                    bud(x+1.38*cos(a),y+1.38*sin(a),.82,.66,2 if n>1 else 1)
            if f=='budew':
                bud(x+1.6,y+.7,.84,.78,2)
                bud(x-1.6,y+.7,.84,.78,0)
            if f=='joltik':
                for s in both: plume(x,y,.42,s,-1,3,2)
        else:
            cy=3.45 if kind=='staff' else 2.2
            width=1.1 if kind=='staff' else 1.36
            box(0,(cy-3.4)/2,0,width,cy+3.4,width,4)
            for i in range(n+1): box(0,-2.65+i*1.28,0,width+.38,.52,width+.38,2 if i%2 else 1)
            if f=='pikachu':
                for i,dx in enumerate((0,1,2,1,0,-1,0,1,2,3)):
                    box(dx-1,i*.87-1,.1,1.85,1.24,1.4,1 if i<7 else 2)
            elif f in ('litwick','deino','numel','abra','cherubi'):
                for s in both:
                    plume(s,cy-1.5,0,s,1,n+2,0)
                    x=s*(1+.69*(n+1))
                    if f=='abra':
                        box(x,cy+1,0,.5,3,.7,5)
                        bud(x,cy+2.5,0,.9,5)
                    elif f=='cherubi':
                        box(x,cy-.6,0,.44,3,.5,2)
                        bud(x,cy-2,0,1.15,1)
                    else:
                        box(x,cy+1,0,1.5,1.65,1.5,4)
                        bud(x,cy+2.2,0,.82)
                        if f=='litwick': box(x+.29,cy+3,0,.55,1,.55,6)
            elif f in ('oddish','chikorita','paras','fuecoco'):
                for s in both:
                    for j in range(n): plume(s,cy-1-j*.93,-.38,s,1,4-j,1)
                for j in range(3+n):
                    a=pi*j/(2+n)
                    bud(2.45*cos(a),cy+2.32*sin(a),-.1,1,2 if f!='chikorita' else 1)
            elif f in ('clefairy','ralts','misdreavus','chingling','vanillite'):
                for s in both:
                    plume(1.3*s,cy,-.25,s,1,n+2,1)
                    if f in ('misdreavus','chingling'):
                        box(2.8*s,cy-.5,0,.35,3+n,.35,2)
                        bud(2.8*s,cy-2-.5*n,0,.72)
                    if f=='vanillite': bud(s*1.45,cy+1+n*.5,0,1.15,3)
            else:
                for j in range(16):
                    a=2*pi*j/16
                    box(2.63*cos(a),cy+2.63*sin(a),0,1.1,1.1,1,2 if j%(5-n)==0 else 1)
                if f in ('magnemite','solosis'):
                    for s in both: bud(s*3.35,cy,0,1.05,2 if s>0 else 0)
            if f!='pikachu':
                bud(0,cy+2.6,.06,.65+.2*n,2)
            bud(0,cy,0,1.95,4)
            badge(0,cy,1.42,.58)
    elif kind in ('bow','crossbow'):
        cross=kind=='crossbow'
        pull={'idle':0,'pull0':1,'pull1':2,'pull2':3,'charged':3,'firework':3}[state]
        def limb(x,y,z,w,h,d,c):
            if cross: box(y,x, z,h,w,d,c)
            else: box(x,y,z,w,h,d,c)
        if cross:
            box(0,-.65,0,1.9,12,1.75,0)
            box(0,-4.9,0,2.35,3.35,1.84,4)
            box(0,-.8,1,1.3,11,.35,1)
            if state in ('charged','firework'):
                box(0,.8,1.5,.5,9,.5,3)
                box(0,5,1.52,1.25,1.5,1,2 if state=='firework' else 5)
        else: grip(0,3.5,1.17)
        for s in both:
            for j in range(7):
                t=j/6
                x=-(2.6+.23*n)*t*t-.45*pull*t+(2.2 if cross else 0)
                if f in ('rufflet','bagon','trapinch'): x+=1.28*sin(t*pi)
                limb(x,s*(j+1),0,1.98,1.15,1.42,4 if j%2 else 1)
                limb(x+.67,s*(j+1),0,.6,1.04,.94,5 if j<5 else 2)
                if j in range(2,3+n):
                    direction=-1 if f in ('seel','axew','hoothoot','taillow') else 1
                    for i in range(1,4):
                        limb(x+i*.73,s*(j+1+direction*i*.6),-.22,i*.12+.8,1.05,.77,2 if i==3 else 1)
                if j==6:
                    limb(x,s*7.5,0,.95,.92,.96,2)
                    for k in range(14):
                        limb(x-3.8*pull/3*(1-(k+.5)/14),s*(k+.5)/2,.56,.32,.52,.26,3)
        box(0,1.8 if cross else 0,1,2.85,2.78,.84,0)
        badge(0,1.8 if cross else 0,1.45,.48)
    elif kind in ('gauntlets','boots'):
        boots=kind=='boots'
        for s in both:
            x=s*(3.45 if boots else 3.76)
            box(x,.65,0,4.56,9.8,4.25,0)
            for i in range(4):
                box(x,4.5-i*1.68,.05,5.35-i*.25,1.55,4.9-i*.1,1 if i%2==0 else 4)
                box(x,5.1-i*1.68,2.44-i*.05,5.38-i*.25,.35,.32,5)
            box(x,5.65,0,5.5,.72,5,2)
            if boots:
                box(x,-3.85,1.35,4.8,3.68,7.3,1)
                box(x,-5.9,1.35,5,1,7.5,7)
                for j in range(n+2): box(x,-6.45,4-j*1.8,4.9,.4,.9,0)
                if f=='ponyta':
                    for j in range(n+1): plume(x+1.6*s,4-j,-.7,s,1,3,2)
            else:
                for j in range(4):
                    box(x+j*1.17-1.755,-3.54,1,1.05,3.7-(j==3)*.63,3.82,1 if j%2 else 4)
                    box(x+j*1.17-1.755,-2.44,2.9,1.03,.95,.66,2 if j<n else 5)
                box(x-s*2.42,-2.3,.15,1.4,3,2.5,4)
                for j in range(n):
                    box(x+s*2.3,4.6-j*1.4,0,1.5,1.04,5.3,2 if j==0 else 4)
                if f=="shinx": plume(x+s*2.2,4.65,0,s,1,1+n,0)
                if f in ('riolu','swinub','gible'):
                    for j in range(n+1): box(x+s*2.39,1.55+j,1+j*.6,1.2-j*.23,1.4,1.4,3)
                if f=='mareep': bud(x,-3.5,3.3,.85,2)
            badge(x,2.36,2.67,.74)
    else:
        cape=kind=='cloak'
        tunic=kind=='robe'
        # An empty collar, back yoke, articulated waist and separate fronts.
        box(0,-.78,0,6.58,7.74,4.27,0)
        box(0,4.72,-2.04,7.65,3.24,1.1,7)
        for side in both:
            box(2.91*side,4.76,0,2.07,3.55,4.23,1)
            for j in range(4):
                box((1.86+.44*j)*side,5.57-.44*j,2.21,1.22,1.45,1.19,4)
                box((1.86+.44*j)*side,6.18-.44*j,2.67,1.21,.44,1.03,2)
            if tunic or cape:
                for j in range(6):
                    x=(1.12+.28*j)*side
                    box(x,-3.84-.73*j,-1.2,2.32+.36*j,1.05,4+j*.29,1 if j<5 else 7)
                    box(x,-3.84-.73*j,1.06+.13*j,2.19+.36*j,.98,.72,4 if j==5 else 1)
                    box(x-side*(.98+.18*j),-3.84-.73*j,1.53+.13*j,.49,1.03,.55,2)
            else:
                for j in range(3):
                    box((2.1+.35*j)*side,-4.46-.96*j,.24,3.4-.27*j,1.21,5.75+.11*j,4)
                    box((2.1+.35*j)*side,-4.79-.96*j,3.19,3.32-.27*j,.46,.63,2)

        for s in both:
            box(s*4,4.55,0,4,2.75,5.6,4)
            box(s*5.7,2.58,0,2.9,3.15,4.98,1)
            for j in range(n):
                box(s*(5.45+j*.35),4.3-j*.93,.06,3,.77,5.5-j*.16,2 if j==0 else 5)
            if f in ('aron','larvitar','sandshrew','snom','magikarp'): plume(s*4.54,5.4,0,s,1,n+1,2)
            if cape:
                for j in range(6):
                    box(s*(2.5+.24*j),3.4-j*1.78,-2.65-j*.4,5+j*.44,2.14,1.1,1 if j<5 else 2)
                for j in range(n+1): plume(s*(3.55+j*.67),3,-.3,s,-1,3,2 if j==n else 1)
            if tunic:
                box(s*5.63,.14,0,3.55,2.42,5.2,4)
                box(s*5.63,-1.18,0,3.8,.55,5.4,2)
        for i in range(6):
            w=8-(min(i,3)*.44)+max(i-3,0)*(.72 if not tunic else 2)
            box(0,4-i*1.73,0,w,1.67,5.05+.13*i,1 if i%2 or tunic else 4)
            if not tunic: box(0,3.25-i*1.73,2.65+.065*i,w,.32,.4,5)
        box(0,4.98,-2.57,5.9,1.81,.61,2)
        for s in both:
            box(2.6*s,5.52,.55,1.42,1.66,4.85,2)
            for i in range(4): box(s*(2.95-.75*i),4.78-i*.76,2.98,1.15,1,.65,2)
        box(0,-3.5,.1,8.36,.9,6.2,7)
        box(0,-3.5,3.26,1.89,1.31,.53,2)
        badge(0,.12,3,.83)
        if cape: bud(0,2.8,3.24,.82)
        if f=='chansey': bud(0,-1.36,3.96,1.46,2)
        if f=='lotad': box(0,6.51,0,10,.7,7.2,1)
        if f=='bergmite':
            for s in both: box(s*3.1,.3,3.12,1.38,6.2,1,5)
    # Species-specific finishing work. Keep distinguishing features on the outside contour.
    if not item.get('extra'):
        if f=='squirtle':
            for s in both:
                if n==3:
                    box(s*4.1,5.3,-.42,2.22,4.2,2.32,0)
                    box(s*4.1,7.36,-.42,2.56,.81,2.55,5)
                    box(s*4.1,7.8,-.42,1.3,.19,1.3,0)
                for j in (-1,1): box(3.53*s,j*1.91,1.3,.73,2.95,.58,2)
        if f=='pidgey':
            for s in both:
                for j in range(n):
                    plume(.54,s*(1.65+j*1.35),.35,1,s,n+1-j,2 if j==0 else 5)
        if f in ('buizel','taillow','axew','seel'):
            for s in both:
                if kind=='bow': plume(-1.45,s*4.3,.15,-1,s,n+1,2)
                else: plume(s*4,.5,.18,s,-1,n+1,5)
        if f=='scyther' and n==2:
            for j in range(4): box(2+j*.6,-.75+j*.95,0,1.55-.23*j,1.33,1.12,1)
        if f=='litwick':
            for s in both:
                if n==3:
                    plume(s*2.2,2.73,-.12,s,-1,4,0)
                    bud(s*4.27,.66,0,.86,2)
            if n==1: box(0,2.17,.32,3.93,2.16,1.74,1)
        if f=='paras':
            box(0,5.15,-.13,5+2*n,1.5,2.4,1)
            box(0,6.25,-.13,2.1+2*n,1.4,2.4,1)
            for s in both: bud(s*2.24,5.48,1.17,.51,2)
        if f=='vanillite' and n>1:
            for s in both:
                bud(s*1.96,5.8,0,1.22,3)
                box(s*2.27,6.9,0,1.2,1.55,1,5)
        if f=='gastly' and n>1:
            for s in both:
                for j in range(n): box(s*(1.28+.83*j),-2.6+.2*j,.66,.68,1.55,1,3)
        if f in ('caterpie','snom') and n==int(len(item['colors'].split(','))):
            for s in both:
                for j in range(5):
                    box(s*(4.15+j*.99),1+j*.48,-2.7,1.22,8-j*.76,1.22,5 if j%2 else 0)
                    box(s*(4.15+j*.99),-3.55-j*.21,-3.5,1.22,4.9-j*.55,1,1 if j%2 else 5)
        if f in ('vulpix','growlithe','zorua','cyndaquil','rookidee','sewaddle'):
            for s in both:
                if f in ('growlithe','zorua'):
                    for j in range(4):
                        box(s*(1.49+j*1.49),5.68-j*.45,2.6,1.7,2.95-j*.33,1.9,2 if f=='growlithe' else 0)
                        plume(s*(1.49+j*1.49),6.6-j*.45,2.4,s,1,1+n,2)
                if f=='vulpix':
                    for j in range(n*2):
                        plume(s*(1.93+j),-5+j*.47,-4.62,s,1,j+2,2)
                if f=='cyndaquil':
                    for j in range(3):
                        box(s*(1.42+j*1.49),3.35-j*2.4,-3.98-j*.5,1.67,1.63,2.2,0)
                        plume(s*(1.42+j*1.49),4-j*2.4,-4.9-j*.5,s,1,n+2,2)
                if f=='rookidee':
                    for j in range(n+1): plume(s*5.75,4.58-j*1.33,.5,s,-1,4,4)
            if f=='sewaddle':
                box(0,5.68,-.81,7,3,5,1)
                box(0,5.87,1.71,5,2.56,.5,0)
        if f in ('sandshrew','magikarp','larvitar','onix','dwebble','bergmite'):
            for s in both:
                if f=='magikarp':
                    for j in range(3): plume(s*5.6,3.28-j*1.3,.85,s,1,4-j,2)
                if f in ('sandshrew','larvitar'):
                    for j in range(n+1): plume(s*3,3-j*2.7,-1.93,s,1,n+3,4)
                if f=='onix': box(s*5.41,4.2,0,4.56,4.32,5.91,1)
                if f=='bergmite': box(s*5.45,4.9,0,4.27,2+n,5.63,5)
            if f=='dwebble':
                for j in range(2+n): box(0,2.62+j*1.45,-2.81,12-j*1.31,1.47,3.8,4 if j%2 else 2)
        if f in ('diglett','shroomish'):
            for s in both:
                for j in range(3):
                    box(3.45*s+1.51*(j-1),-4.64,5,1.24,1.63,1.15+n*.49,5 if f=='diglett' else 2)
                if f=='shroomish': box(3.45*s,4.5,0,6.43,1.54,6.55,1)
        if f in ('jigglypuff','togepi','frillish','petilil'):
            for s in both:
                if f=='togepi':
                    for j in range(n+1): plume(5.65*s,3.67-j,.5,s,1,4-j,1)
                if f=='jigglypuff': bud(5.74*s,4.83,1.8,1.85,5)
                if f=='petilil': plume(3.33*s,-2.65,1.64,s,-1,n+3,4)
                if f=='frillish':
                    for j in range(4): box(s*(j*1.65+.87),-5.1-.47*(j%2),0,1.7,2,6.18,5)
    if kind in ('chestplate','robe','cloak'):
        # A stepped breast panel, a curved gorget and a splayed, lined hem.
        for s in both:
            for i in range(4):
                x=s*(.53+i*.97)
                box(x,4.58+.43*i,2.88-i*.19,1.02,.81,.9,2)
                box(x,3.84+.4*i,2.92-i*.18,1.01,.61,.88,5)
                box(s*(4.44+i*.65),2.2-i*.25,2.39-i*.28,1.21,2.4-i*.27,1.63,1 if i%2==0 else 4)
                box(s*(4.44+i*.65),1.21-i*.15,2.4-i*.28,1.21,.47,1.87,2)
            for j in range(4):
                x=s*(1.49+j*.93)
                y=-5.72-(.41*j if tunic else .21*j)
                box(x,y+.7,2.2-j*.32,1.43,2.43,1.83,1 if j%2==0 else 4)
                box(x,y-.37,2.38-j*.32,1.51,.49,1.81,2 if j%2 else 7)
        if f=='squirtle':
            # Staggered carapace plates fit between the ribs.
            for i in (-1,0,1):
                for j in (-1,0,1):
                    x,y=i*2.41,j*1.93-abs(i)*.77
                    z=3.67-.32*abs(i)-.16*abs(j)
                    c=7 if n==3 else 1
                    box(x,y,z,2.56,1.83,1.24,0)
                    box(x,y,z+.61,2.24,1.43,.52,c)
                    box(x,y+.08,z+.68,1.55,1.79,.54,c)
                    box(x-.35,y+.55,z+.98,1.12,.22,.22,2)
        if f=='oshawott':
            for sign in ([0] if n==1 else [-1,1]):
                for i in range(-3,4):
                    X=sign*1.95+i*(.57 if n==1 else .43)
                    box(X,.35-.24*abs(i)-abs(sign)*2,3.41-abs(i)*.08,.82,4.55-.46*abs(i),1.03,2 if n>1 else 1)
                    box(X,.55-.24*abs(i)-abs(sign)*2,4.11-abs(i)*.08,.32,4.04-.44*abs(i),.44,3 if not i%2 else 4)
    if kind=='short_spear':
        # Separate the staff from the head in the inventory silhouette.
        box(0,-9.01,0,1.14,4.1,1.12,4)
        for j in range(4):box(0,-7.78-j*.89,0,1.38,.31,1.38,7 if j%2 else 2)
        bud(0,-11.26,0,.97,2)
    anatomy(box,item)
    # Fit each grip to a longer wooden haft, with a contrasting ferrule.
    if kind in ('wand','staff','whip'):
        length=5.4 if kind=='staff' else 2.4 if kind=='wand' else 1.4
        box(0,-7.25-length/2,0,1.16,length+.42,1.16,7)
        box(0,-7.1-length,0,1.64,.76,1.64,2)
        box(0,-7.67-length,0,.93,.66,.93,1)
        if kind!='whip':
            for j in range(6):
                box(.58*cos(j*.83),-2.14+.66*j,.58*sin(j*.83),.58,.84,.58,2)
    if kind=='shield':
        for side in both:
            for j in range(5):
                box(side*(2.87+.45*j),3.25-j*.8,1.35,1.2,1.04,.95,7 if j%2 else 2)
        box(0,-5.86,0,3.83,2.11,2.18,4)
        box(0,-7.03,0,1.94,.88,1.75,2)
    if kind=='charm':
        box(0,6.4,-.84,1,3.2,1,7)
        box(0,8.2,-.83,1.52,.78,1.56,2)
    if kind in ('gauntlets','boots'):
        for sign in both:
            x=sign*(3.45 if kind=='boots' else 3.76)
            for j in range(3):
                box(x,5.1+j*.52,0,5.4+.29*j,.71,5.03+j*.27,2 if j==2 else 4)
                box(x+sign*2.34,4.55-j*1.39,1.32,1.11,1.12,2.65,7)
    if kind in ('bow','crossbow'):
        for sign in both:
            for j in range(4):
                a=sign*(1.34+j*.96)
                x=1.81+j*.32 if kind=='crossbow' else .79+j*.26
                limb(x,a,-.68,2.2-j*.31,1.33,1.45,7 if j%2 else 4)
    if f=='squirtle' and kind in ('shield','chestplate'):
        for j in range(-2,3):
            for i in range(-1,2):
                if abs(j)==2 and i:continue
                x,y=2.42*i,1.74*j-.64*abs(i)
                z=(4.43 if kind=='chestplate' else 2.04)-.26*abs(i)-.22*abs(j)
                for u in (-1,0,1):
                    box(x,y+u*.51,z,2.41-.55*abs(u),.62,1.24,0)
                    box(x,y+u*.49,z+.56,2.08-.55*abs(u),.52,.66,7 if n==3 else 1)
                box(x-.43,y+.53,z+.91,.93,.23,.17,2 if n==1 else 5)
    if f=='charmander' and n==3 and kind in ('robe','focus_sword'):
        for sign in both:
            for j,h in enumerate([3,5,6,7,6,4]):
                x=(3.28+j*.91 if kind=='robe' else 1.3+j*.64)*sign
                y=(4.5 if kind=='robe' else -1.7)+j*.57
                z=-2.12 if kind=='robe' else -.77
                u=1 if kind=='robe' else .62
                box(x,y,z,u*1.21,h*u*.72,1.2,7)
                box(x,y+h*u*.35,z,u*1.24,.73,1.55,1)
                box(x,y-h*u*.35,z,u*1.22,.54,1.36,4)

    # Separate coincident external faces of overlapping cuboids to avoid depth shimmer.
    planes={}
    for b in cubes:
        for axis in range(3):
            for side in both:
                other=[j for j in range(3) if j!=axis]
                while True:
                    key=(axis,side,round(b[axis]+side*b[axis+3]/2,4))
                    layer=planes.setdefault(key,[])
                    if not any(all(abs(b[j]-a[j])*2<a[3+j]+b[3+j]-.0001 for j in other) for a in layer):
                        layer.append(b)
                        break
                    b[axis]=round(b[axis]+side*.004,4)
                    b[axis+3]=round(b[axis+3]+.008,4)
    return cubes
