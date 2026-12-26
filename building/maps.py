# Works on finished pictures, inside Blender, which brings everything it needs. render.mjs calls it; by hand:  blender -b --factory-startup -P maps.py -- <what> ...
#   turn  <clear> <solid> <out> <near>   the distance maps of a sequence, for working out the angles between two pictures (src/between.js). Input: film.py with DEPTH=1 (what is seen through the glass) and DEPTH=2 (the glass itself),
#                                        1920 x 1200, 16 bit. Output: 960 x 600, the distance in 13 bits: the high part in the red, the low part in the green. near: the NEAR they were rendered with, 120 for the ring and the arrival, 12 for the flights
#   into  <in> <out>                     the distance maps for stepping into a room without a cut (src/into.js). Input, with DEPTH=1: ph, pn, rs.png (the open homes from above), pano/*.png (every standing point), door/*.png (the way into the lobby)
#   size  <in> <out> <width>             smaller copies of a folder of pictures
import numpy as np, sys, os, OpenImageIO as oiio
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[sys.argv.index('--')+1:]; what=A[0]
def read(f):
    b=oiio.ImageBuf(f); p=b.get_pixels(oiio.UINT16)
    if p is None or p.size==0: raise RuntimeError(f'{f}: {b.geterror()}')
    return p[...,0].astype(np.float32)
def write(f,o):
    b=oiio.ImageBuf(oiio.ImageSpec(o.shape[1],o.shape[0],3,oiio.UINT8)); b.set_pixels(oiio.ROI(),o); b.specmod().attribute('png:compressionLevel',9); b.specmod().attribute('oiio:ColorSpace','')
    if not b.write(f): raise RuntimeError(b.geterror())
def corners(a,round_=False):   # for every point of a map half the size: the sixteen points round it
    H,W=a.shape; p=np.pad(np.pad(a,((1,2),(0,0)),'edge'),((0,0),(1,2)),'wrap' if round_ else 'edge'); return np.stack([p[j:j+H:2,i:i+W:2] for j in range(4) for i in range(4)])
def split(v): o=np.zeros((*v.shape,3),np.uint8); o[...,0]=v>>8; o[...,1]=v&255; return o

def turn(clear,solid,dst,NEAR):
    metres=lambda m: NEAR*65535/np.maximum(m,1.)
    def run(m,n,grow):   # every row: grown (or shrunk) by n points to each side
        p=np.pad(m,((0,0),(n,n)),constant_values=not grow) if not grow else np.pad(m,((0,0),(n,n))); c=np.cumsum(np.pad(p,((0,0),(1,0))),1,dtype=np.int32); k=c[:,2*n+1:]-c[:,:-2*n-1]; return k>0 if grow else k==2*n+1
    def one(f):
        a,b=read(f'{clear}/{f}'),read(f'{solid}/{f}')
        far=b-a>1000 if NEAR==120 else metres(a)-metres(b)>30; broad=lambda m: run(run(run(run(m,3,True),3,False),9,False),9,True); wide=broad(far) if NEAR==120 else broad(far)&broad(far.T).T   # glass with the sky or the city behind it, and where there is a wide stretch of it, posts not counted
        a=np.where(far&~wide,b,a)   # a room behind a window keeps its own place, and so does the city behind the glass of the sky deck; but at the rim of a tower the last hand of a glass rail counts as solid, so that the rim stays in one piece. In the flights a stretch has to be wide both ways: the clear wall of a pool seen from above is a thin strip, and moves with the pool
        w=corners(a); mx=w.max(0); mn=w.min(0); mid=(w[5]+w[6]+w[9]+w[10])/4
        v=np.where(mx-mn>(170 if NEAR==120 else 40),mx,mid)   # near against far: the near thing wins, two points wide, so its soft edge moves with it
        o=split((np.clip(np.round(v/8),0,8191)*8).astype(np.uint16))
        if NEAR!=120: c=w[[5,6,9,10]].max(0); o[...,1]+=(mx-c>40).astype(np.uint8)   # the lowest bit: this point only belongs to the near thing because of the widening, so its colour is that of what lies behind
        write(f'{dst}/{f}',o)
    F=sorted(f for f in os.listdir(clear) if f.endswith('.png')); os.makedirs(dst,exist_ok=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one,F))
    print('MAPS',len(F))

def into(src,dst):
    def one(f,out,rel,low):
        a=read(f); w=corners(a,a.shape[0]*2==a.shape[1]); mx=w.max(0); mn=w.min(0); mid=(w[5]+w[6]+w[9]+w[10])/4
        g=w.reshape(4,4,*mx.shape); jump=np.maximum(np.abs(np.diff(g,axis=0)).max((0,1)),np.abs(np.diff(g,axis=1)).max((0,1))); step=(mx-mn>rel*np.maximum(mx,low))&(jump>.5*(mx-mn))   # an edge, not a floor that runs away from the eye
        v=np.clip(np.round(np.where(step,mx,mid)),0,65535).astype(np.uint16); v=(v&0xfffe)|(step&(mx-mid>.25*(mx-mn))); write(out,split(v))   # near against far: the near thing wins, two points wide. The lowest bit marks the points that are really the far thing's: the picture there does not show the near one, so the page lets them fade out
    J=[(f'{src}/{k}.png',f'{dst}/plan/{k}.png',.004,0.) for k in ('ph','pn','rs') if os.path.exists(f'{src}/{k}.png')]
    for d,rel,low in (('pano',.05,3277.),('door',.02,0.)):
        if os.path.isdir(f'{src}/{d}'): J+=[(f'{src}/{d}/{f}',f'{dst}/{d}/{f}',rel,low) for f in sorted(os.listdir(f'{src}/{d}')) if f.endswith('.png')]
    for j in J: os.makedirs(os.path.dirname(j[1]),exist_ok=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: one(*j),J))
    print('MAPS',len(J))

def size(src,dst,width):
    F=sorted(f for f in os.listdir(src) if f.endswith('.jpg')); os.makedirs(dst,exist_ok=True)
    def one(f):
        b=oiio.ImageBuf(f'{src}/{f}'); s=b.spec(); o=oiio.ImageBufAlgo.resize(b,filtername='box',filterwidth=1.,roi=oiio.ROI(0,width,0,round(s.height*width/s.width),0,1,0,3)); o.specmod().attribute('Compression','jpeg:95')
        if not o.write(f'{dst}/{f}'): raise RuntimeError(o.geterror())
    with ThreadPoolExecutor(4) as ex: list(ex.map(one,F))
    print('SMALLER',len(F))
if what=='turn': turn(A[1],A[2],A[3],float(A[4]))
elif what=='into': into(A[1],A[2])
elif what=='size': size(A[1],A[2],int(A[3]))
