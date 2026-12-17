# Crop each gem render so the gem's smallest enclosing circle is centred and fills the image (for round sockets).
import sys,math
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
NAMES=sys.argv[3:] or ['ruby','sapphire','emerald']   # usage: gem_fit_circle.py RAW_DIR OUT_DIR [gem ...]
def hull(pts):
    pts=sorted(set(pts))
    def half(seq):
        h=[]
        for p in seq:
            while len(h)>=2 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h
    return half(pts)[:-1]+half(pts[::-1])[:-1]
def mec(P):
    # minimise max distance by shrinking search (P is small: hull points)
    cx=sum(p[0] for p in P)/len(P); cy=sum(p[1] for p in P)/len(P); step=50.0
    f=lambda x,y:max(math.hypot(x-p[0],y-p[1]) for p in P)
    best=f(cx,cy)
    while step>0.01:
        moved=False
        for dx,dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
            v=f(cx+dx,cy+dy)
            if v<best: best,cx,cy,moved=v,cx+dx,cy+dy,True
        if not moved: step/=2
    return cx,cy,best
for n in NAMES:
    im=Image.open(f'{src}/{n}.png'); a=im.getchannel('A'); W,H=im.size; px=a.load()
    edge=[(x,y) for y in range(H) for x in range(W) if px[x,y]>100 and (x==0 or y==0 or x==W-1 or y==H-1 or min(px[x-1,y],px[x+1,y],px[x,y-1],px[x,y+1])<=100)]
    cx,cy,r=mec(hull(edge))
    side=2*r*1.02; L,T=cx-side/2,cy-side/2
    out=im.transform((256,256),Image.EXTENT,(L,T,L+side,T+side),Image.BICUBIC)
    out.save(f'{dst}/{n}.png',optimize=True); print(n,'centre',round(cx,1),round(cy,1),'r',round(r,1))
