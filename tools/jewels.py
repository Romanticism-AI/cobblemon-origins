"""Three distinct presentations of each profile at accessory scale."""
from math import pi,cos,sin
from heraldry import BOOK,pattern,INK,anatomy
def jewels(d,kind):
    name=d['species']
    p=BOOK[name]
    boxes=[]
    def b(*args):boxes.append([round(x,3) for x in args])
    def contour(x,y,z,rx,ry,width,depth,c,n=36):
        for j in range(n):
            a=j*pi*2/n
            b(x+rx*cos(a),y+ry*sin(a),z,width,width,depth,3 if j==13 else c)
    if kind=='ring':
        contour(0,-.32,0,5.1,5.4,2.18,3.75,4)
        contour(0,-.32,1.98,5.1,5.4,1.6,.52,1)
        contour(0,-.32,2.24,5.55,5.85,.62,.45,2,56)
        contour(0,-.32,2.23,4.4,4.7,.49,.51,5,56)
        y,z,r=4.7,2.4,2.45
    elif kind=='pendant':
        for sign in (-1,1):
            for i in range(13):
                a=(i+1)/13
                x,y=sign*a*5.43,1.48+a*a*6.2
                b(x,y,0,1.18,1.33,.87,2 if i%2 else 4)
                b(x-.16,y+.15,.42,.43,.58,.43,3 if i%2 else 5)
        contour(0,1.34,.2,1,1.35,.65,1.21,2,16)
        y,z,r=-2,.24,3.24
    else:
        y,z,r=.4,.44,3.61
        for j in range(4):
            b(0,-5.65+j*.72,0,10.54-j*1.5,.87,5.33-j*.44,[0,2,1,4][j])
        for s in (-1,1):
            for j in range(5):
                b(s*(4.7+.42*sin(j)),j*1.52-3.6,0,1.21,1.69,1.83,2 if j%3==0 else 1)
            b(s*4.44,4.04,0,.84,2.24,1.3,2)
        b(0,3.12,0,1.84,3.15,1.42,2)
        b(0,5.11,0,1.27,2.14,1.18,7)
    def edge(x,h,d,w,a,t,c):
        s=r*.41
        b(x*s+(r*.83 if x>0 else -r*.83),y+(h-2.14)*s,z-1.34+d*s,w*s,a*s,t*s,c)
    anatomy(edge,dict(d,kind='wand'))
    contour(0,y,z+.94,r*.97,r*.94,.9,1.41,2)
    for i in range(-4,5):
        w=r*(1.92-.065*i*i)
        b(0,y+i*r*.19,z+1.21,w,r*.23,1.28,4 if abs(i)<4 else 0)
    u=r*.223
    for j,row in enumerate(pattern(name)):
        for i,c in enumerate(row):
            if c!='.':b((i-3)*u,y+(3-j)*u,z+2.21,u,u,.61,INK[c])
    return boxes
