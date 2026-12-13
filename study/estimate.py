"""Volume proxies only for estimating time. Run in a scratch directory."""
from math import cos,sin,pi
from struct import pack
tri=[]
def loft(x,y,rings):
    def face(a,b,c):tri.append(pack('<12fH',0,0,0,*a,*b,*c,0))
    prev=None
    for z,section in rings:
        pts=[(x+i,y+j,z) for i,j in section]
        n=len(pts)
        if prev is None:
            for i in range(1,n-1):face(pts[0],pts[i+1],pts[i])
        else:
            for i in range(n):
                face(prev[i-1],prev[i],pts[i])
                face(prev[i-1],pts[i],pts[i-1])
        prev=pts
    for i in range(1,n-1):face(pts[0],pts[i],pts[i+1])
def slab(x,y,w,h,a,b,c=0):
    poly=[(c,0),(w-c,0),(w,c),(w,h-c),(w-c,h),(c,h),(0,h-c),(0,c)] if c else [(0,0),(w,0),(w,h),(0,h)]
    loft(x,y,[(a,poly),(b,poly)])
def roundpart(x,y,layers):
    loft(x,y,[(z,[(a*cos(i*pi/20),b*sin(i*pi/20)) for i in range(40)]) for z,a,b in layers])
def save(name):
    open(name+'.stl','wb').write(bytes(80)+pack('<I',len(tri))+b''.join(tri))
# Thin-walled open tub with a removable roof
loft(12,12,[(z,[(d,d),(104-d,d),(104-d,46-d),(d,46-d)]) for z,d in [(0,0),(38,0),(38,1.8),(1.8,1.8)]])
slab(12,66,104,46,0,5,4)
roundpart(78,89,[(4.8,14,14),(9,14,14)])
for i in range(7): slab(25+i*4,76,2,26,4.8,6.5)
for y in [120,154]:
    slab(12,y,104,26,0,10,8)
    for i in range(6):
        roundpart(25+15.5*i,y+13,[(9.8,7,7),(12,7,7),(12,3,3),(13,3,3)])
    for i in range(16):
        for j in [0,23]:slab(21+5.4*i,y+j,4.4,3,9.9,11.8)
for x in [132,165]: slab(x,162,22,18,0,2,2)
save('carrier')
slab(130,12,46,126,0,2,4)
for j in range(3):
    roundpart(153,33+42*j,[(1.9,18,18),(4,18,18),(4,16.4,16.4),(1.9,16.4,16.4)])
    x,y=210,35+j*53
    roundpart(x,y,[(0,16,16),(3,15,15)])
    for s in [-1,1]:
        roundpart(x+s*6,y,[(2.9,5,6),(7,5,6),(8,4,4),(14,5,5),(19,4.5,4)])
        roundpart(x+s*10,y,[(22,3,4),(30,5,6),(34,5,6),(36,3,3)])
    roundpart(x,y,[(17,7,5),(23,8,6),(31,10,8),(35,8,5)])
    roundpart(x,y,[(34,4,4),(39,4,4),(41,2,2)])
save('kit')
