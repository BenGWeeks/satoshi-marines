"""Generate two flat-backed, single-piece Bitcoin relief samples in millimetres."""
from pathlib import Path
from struct import pack
from collections import Counter
from math import hypot
edges=Counter()
facets=[]
def triangle(a,b,c):
    u,v=[[p[i]-a[i] for i in range(3)] for p in (b,c)]
    n=[u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]
    edges.update([(a,b),(b,c),(c,a)])
    facets.append(pack('<12fH',*(r/hypot(*n) for r in n),*a,*b,*c,0))

def panel(cx,w,h,s,base,trim):
    # Horizontal bands describe a heavy double-stroke glyph. Outer profile is clipped at corners.
    areas=[(-2.7,-.7,-5.5,5.5),(-4,3,4,5.5),(-4,3,-5.5,-4),
           (-2,3,-.75,.75),(2,4,.75,4),(2,4.4,-4,-.75)]
    for y in (-7,5.5):
        areas.extend([(-2.2,-.85,y,y+1.5),(.25,1.6,y,y+1.5)])
    rects=[tuple(round(q*s,4) for q in a) for a in areas]
    X={-w/2,w/2}
    Y={-h/2,h/2}
    for a,b,c,d in rects:
        X.update([a,b]);Y.update([c,d])
    if trim:
        X.update([-10,10]);Y.update([-8,8])
    Y.update([-h/2+trim if trim else -h/2+.7,h/2-trim if trim else h/2-.7])
    X,Y=sorted(X),sorted(Y)
    heights={}
    for i,(x,u) in enumerate(zip(X,X[1:])):
        for j,(y,v) in enumerate(zip(Y,Y[1:])):
            a,b=(x+u)/2,(y+v)/2
            raised=any(x1<a<x2 and y1<b<y2 for x1,x2,y1,y2 in rects)
            border=trim and (abs(a)>10 or abs(b)>8)
            heights[i,j]=base+(.6 if raised or border else 0)
    def point(i,j,z):
        x,y=X[i],Y[j]
        cut=max(0,abs(y)-h/2+(trim or .7))
        if abs(x)==w/2:x-=cut*(1 if x>0 else -1)
        elif trim and abs(x)==10:x-=(1 if x>0 else -1)*max(0,abs(y)-7)
        return round(cx+x,5),y,z
    for (i,j),z in heights.items():
        ring=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
        for level,orient in ((0,-1),(z,1)):
            a,b,c,d=[point(*p,level) for p in ring[::orient]]
            triangle(a,b,c);triangle(c,d,a)
        for k,neighbor in enumerate(((i,j-1),(i+1,j),(i,j+1),(i-1,j))):
            lo=heights.get(neighbor,0)
            if lo>=z:continue
            a,b=ring[k],ring[(k+1)%4]
            for bottom,top in ((lo,min(z,base)),(max(lo,base),z)):
                if top<=bottom:continue
                p,q,r,t=point(*a,bottom),point(*b,bottom),point(*b,top),point(*a,top)
                triangle(p,q,r);triangle(r,t,p)

panel(0,22,18,.94,1.4,1.5)
panel(21,9,10,.6,1.1,0)
assert all(edges[b,a]==count==1 for (a,b),count in edges.items())
Path(__file__).with_name('Bitcoin-relief.stl').write_bytes(bytes(80)+pack('<I',len(facets))+b''.join(facets))
