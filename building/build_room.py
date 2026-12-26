# One furnished living room. The building script takes its furniture and materials from here, through room.blend, and this file also paints every texture in the folder textures.
# You only need it if you want to change that furniture or those textures:
#   blender -b --factory-startup -P build_room.py -- look     two pictures of the room, in the folder renders
#   blender -b --factory-startup -P build_room.py -- save     writes room.blend again
import bpy, bmesh, numpy as np, math, os, sys, random
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=HERE+'/textures'; REN=HERE+'/renders'
MODE=sys.argv[-1]; random.seed(4); rng=np.random.default_rng(4)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene

# ---------- textures (all made here, tiling) ----------
def noise(n,ax,ay,seed,p=1.0):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((n,n)))
    fy=np.fft.fftfreq(n)[:,None]*n; fx=np.fft.fftfreq(n)[None,:]*n
    d=np.sqrt((fx/ax)**2+(fy/ay)**2); f*=1/(1+d**2)**p
    a=np.real(np.fft.ifft2(f)); a-=a.mean(); return a/a.std()
def save(name,a,color=True):
    n=a.shape[0]
    if a.ndim==2: a=np.repeat(a[...,None],3,2)
    px=np.ones((n,n,4),np.float32); px[...,:3]=np.clip(a,0,1)
    im=bpy.data.images.new(name,n,n); im.colorspace_settings.name='sRGB' if color else 'Non-Color'
    im.pixels.foreach_set(px.ravel()); im.filepath_raw=f'{TEX}/{name}.png'; im.file_format='PNG'; im.save(); return im
def normal(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    v=np.dstack([-dx,-dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True); return v*.5+.5
def lerp(a,b,t): return np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]
T={}
def textures():
    n=2048
    # oak planks: 3.2 m tile, 16 rows of 20 cm
    alb=np.zeros((n,n,3)); h=np.zeros((n,n)); ro=np.zeros((n,n))
    g1=noise(n,3,160,1); g2=noise(n,8,500,2,.8); g3=noise(n,2,30,3)
    row=n//16
    for i in range(16):
        off=int(rng.integers(n)); cut=int(rng.integers(n)); sl=slice(i*row,(i+1)*row)
        for k in range(2):
            c0=(cut+k*n//2)%n; cols=(np.arange(n//2)+c0)%n; sh=int(rng.integers(n))
            a=np.roll(g1,(sh,off),(0,1))[sl][:,cols]; b=np.roll(g2,(sh,off),(0,1))[sl][:,cols]; c=np.roll(g3,(sh,sh),(0,1))[sl][:,cols]
            t=np.clip(.5+.17*a+.13*b+.1*c,0,1); tone=rng.uniform(.86,1.1)
            block=lerp((.50,.37,.255),(.70,.565,.42),t)*tone
            alb[np.ix_(range(i*row,(i+1)*row),cols)]=block
            h[np.ix_(range(i*row,(i+1)*row),cols)]=b*.05
            ro[np.ix_(range(i*row,(i+1)*row),cols)]=.42-.05*a*.5+rng.uniform(-.03,.03)
            for d in range(2): alb[sl,(c0+d)%n]*=.45; h[sl,(c0+d)%n]=-.6
        for d in range(2): alb[i*row+d]*=.45; h[i*row+d]=-.6
    T['oak']=save('oak',alb); T['oak_n']=save('oak_n',normal(h,.8),False); T['oak_r']=save('oak_r',ro,False)
    n=1024
    v=noise(n,3,14,5); w=noise(n,30,60,6); pits=(noise(n,26,90,7)>2.15)
    t=np.clip(.55+.2*v+.07*w,0,1); a=lerp((.66,.57,.46),(.86,.80,.71),t); a[pits]*=.72
    T['trav']=save('trav',a); T['trav_n']=save('trav_n',normal(-pits.astype(float)+w*.04,.9),False)
    b=noise(n,60,60,8,1.4)+.7*noise(n,110,110,9,2); b/=b.std()
    T['boucle']=save('boucle',lerp((.70,.66,.59),(.90,.87,.81),np.clip(.6+.22*b,0,1))); T['boucle_n']=save('boucle_n',normal(b,.55),False)
    p=noise(n,5,5,10)+.35*noise(n,60,60,11); T['plaster']=save('plaster',lerp((.76,.72,.66),(.84,.805,.75),np.clip(.5+.2*p,0,1))); T['plaster_n']=save('plaster_n',normal(p,.25),False)
    y=np.arange(n)[:,None]; ribs=np.sin(y/n*2*math.pi*64)*np.ones((n,n)); q=noise(n,90,90,12)
    T['rug']=save('rug',lerp((.60,.545,.47),(.80,.75,.67),np.clip(.5+.22*ribs+.14*q,0,1))); T['rug_n']=save('rug_n',normal(ribs*.6+q*.5,.5),False)
textures()
SIZE=dict(oak=3.2,trav=1.4,boucle=.55,plaster=3.0,rug=1.0)
def mat(name,tex=None,col=(.8,.8,.8),rough=.6,metal=0,nstr=1,emit=None,rot=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Base Color'].default_value=(*col,1)
    if tex:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; mp=N.new('ShaderNodeMapping'); s=1/SIZE[tex]; mp.inputs['Scale'].default_value=(s,s,s); L.new(uv.outputs[0],mp.inputs[0])
        i=N.new('ShaderNodeTexImage'); i.image=T[tex]; L.new(mp.outputs[0],i.inputs[0]); L.new(i.outputs[0],b.inputs['Base Color'])
        i2=N.new('ShaderNodeTexImage'); i2.image=T[tex+'_n']; L.new(mp.outputs[0],i2.inputs[0]); nm=N.new('ShaderNodeNormalMap'); nm.uv_map='UVMap'; nm.inputs[0].default_value=nstr; L.new(i2.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value=(*emit[0],1); b.inputs['Emission Strength'].default_value=emit[1]
    return m
M=dict(floor=mat('floor','oak',rough=.4),oak=mat('oak','oak',rough=.55),wall=mat('wall','plaster',rough=.9),ceil=mat('ceil',col=(.86,.84,.8),rough=.95),
 trav=mat('trav','trav',rough=.45),boucle=mat('boucle','boucle',rough=1),rug=mat('rug','rug',rough=1),dark=mat('dark',col=(.035,.028,.024),rough=.6),
 bronze=mat('bronze',col=(.10,.075,.055),rough=.38,metal=.0),rust=mat('rust','boucle',rough=1),clay=mat('clay',col=(.42,.23,.15),rough=.7),
 ivory=mat('ivory',col=(.82,.78,.7),rough=.5),leaf=mat('leaf',col=(.13,.18,.075),rough=.55),bark=mat('bark',col=(.22,.16,.11),rough=.9),
 cove=mat('cove',col=(1,.8,.55),emit=((1,.66,.36),7)),shade=mat('shade',col=(.9,.84,.74),rough=.9,emit=((1,.72,.45),2.2)),
 curtain=mat('curtain',col=(.86,.83,.77),rough=1),art=mat('art',col=(.62,.27,.13),rough=.9),soil=mat('soil',col=(.05,.035,.025),rough=1))
# rust pillow: tint the boucle
nt=M['rust'].node_tree; b=nt.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(.60,.25,.12,1); nt.links.new(mx.outputs[2],b.inputs['Base Color'])

# ---------- geometry helpers ----------
G={'arch':[],'furn':[],'plant':[]}
def add(name,bm,m,grp,smooth=False,rot90=False):
    if name not in ('leaves','art_sun'):   # every solid must face outwards, or its light bakes black
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(M[m])
    for p in me.polygons: p.use_smooth=smooth
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=p.normal; k=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co
            q=(c.y,c.z) if k==0 else (c.x,c.z) if k==1 else (c.x,c.y)
            uv.data[li].uv=(q[1]*.25,q[0]) if rot90 and k!=2 else q
    G[grp].append(o); return o
def box(name,a,b,m,grp='arch',bev=0,cuts=0,seg=3,warp=None,smooth=None,rot90=False):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); a=Vector(a); b=Vector(b)
    for v in bm.verts: v.co=Vector([(a[i]+b[i])/2+v.co[i]*(b[i]-a[i]) for i in range(3)])
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    if cuts:
        for i in range(1,cuts):
            x=a.x+(b.x-a.x)*i/cuts; bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(x,0,0),plane_no=(1,0,0))
        for i in range(1,8):
            y=a.y+(b.y-a.y)*i/8; bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,y,0),plane_no=(0,1,0))
    if warp:
        for v in bm.verts: v.co=warp(v.co)
    return add(name,bm,m,grp,bool(bev) if smooth is None else smooth,rot90)
def lathe(name,prof,c,m,grp='furn',seg=64,smooth=True):
    bm=bmesh.new(); rings=[[bm.verts.new((c[0]+r*math.cos(2*math.pi*i/seg),c[1]+r*math.sin(2*math.pi*i/seg),c[2]+z)) for i in range(seg)] for r,z in prof]
    for A,B in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return add(name,bm,m,grp,smooth)
def rprof(r,h,b,n=6):  # rounded disc profile
    p=[(r-b,0)]+[(r-b+b*math.sin(t),b-b*math.cos(t)) for t in np.linspace(0,math.pi/2,n)[1:]]+[(r-b+b*math.cos(t),h-b+b*math.sin(t)) for t in np.linspace(0,math.pi/2,n)]; return p
def tube(name,pts,r,m,grp,seg=10):
    bm=bmesh.new(); P=[Vector(p) for p in pts]; rings=[]
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))).normalized(); w=t.cross(u); rr=r(i/(len(P)-1)) if callable(r) else r
        rings.append([bm.verts.new(p+(u*math.cos(2*math.pi*k/seg)+w*math.sin(2*math.pi*k/seg))*rr) for k in range(seg)])
    for A,B in zip(rings,rings[1:]):
        for k in range(seg): bm.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return add(name,bm,m,grp,True)

# ---------- the room: 7 x 6 x 2.95 m, glass on y=6 and x=7 ----------
W,D,H=7.0,6.0,2.95
box('floor',(-.2,-.2,-.2),(W+.12,D+.12,0),'floor')
box('wall_x0',(-.2,-.2,0),(0,D+.12,H),'wall'); box('wall_y0',(0,-.2,0),(W+.12,0,H),'wall'); box('wall_x7',(W,0,0),(W+.12,1.3,H),'wall')
# ceiling: a dropped border with a lit cove around a raised middle
z=H; i0,i1,j0,j1=.8,W-.8,.8,D-.8
box('ceil_top',(-.2,-.2,z+.18),(W+.12,D+.12,z+.3),'ceil')
for n,a,b in (('a',(-.2,-.2),(W+.12,j0)),('b',(-.2,j1),(W+.12,D+.12)),('c',(-.2,j0),(i0,j1)),('d',(i1,j0),(W+.12,j1))): box('ceil_'+n,(*a,z),(*b,z+.09),'ceil')
for n,a,b in (('a',(i0-.12,j0-.12),(i1+.12,j0-.09)),('b',(i0-.12,j1+.09),(i1+.12,j1+.12)),('c',(i0-.12,j0),(i0-.09,j1)),('d',(i1+.09,j0),(i1+.12,j1))): box('cove_'+n,(*a,z+.095),(*b,z+.115),'cove')
box('skirt_y',(0,0,0),(W,.012,.07),'wall')
# window frames
fr=.055
def frame(p,q): box('frame',p,q,'bronze',bev=.004,seg=1,smooth=False)
for x in (0.03,1.77,3.52,5.26,W): frame((x-fr/2,D-.04,0),(x+fr/2,D+.06,H))
for y in (1.33,2.9,4.45): frame((W-.04,y-fr/2,0),(W+.06,y+fr/2,H))
for a,b in ((0,.05),(H-.05,H)): frame((0,D-.04,a),(W+.06,D+.06,b)); frame((W-.04,1.3,a),(W+.06,D+.06,b))
# oak slats on the long wall, with a plaster niche for the art
box('slat_back',(0,.35,0),(.02,5.2,H),'dark')
y=.37
while y<5.18: box('slat',(.02,y,.0),(.055,y+.034,H),'oak',rot90=True); y+=.052
box('console',(.06,.75,.32),(.44,2.35,.5),'trav','furn',bev=.012,seg=2)
box('art_frame',(.056,.95,1.0),(.085,2.15,2.35),'dark','furn'); box('art_mat',(.085,.97,1.02),(.09,2.13,2.33),'ivory','furn')
lathe('art_sun',[(.36,0),(.36,.004)],(0,0,0),'art'); o=G['furn'][-1]
for v in o.data.vertices: v.co=Vector((.092+v.co.z,1.55+v.co.x,1.78+v.co.y))
box('art_line',(.092,1.05,1.3),(.095,2.05,1.315),'art','furn')
# rug, sofa on an arc, table, chair
lathe('rug',rprof(2.02,.022,.01,3),(3.35,3.0,.0),'rug','furn',128)
C=Vector((3.55,2.9,0)); R=1.75
def arc(co): a=math.radians(165)-(co.x)/R; r=R+co.y; return Vector((C.x+r*math.cos(a),C.y+r*math.sin(a),co.z))
half=2.05
box('sofa_plinth',(-half+.08,-.36,.02),(half-.08,.50,.12),'dark','furn',cuts=40,warp=arc,smooth=False)
box('sofa_base',(-half,-.46,.09),(half,.58,.27),'boucle','furn',bev=.08,cuts=48,seg=6,warp=arc)
def puff(a,b):
    def f(co):
        u=(co.x-a)/(b-a)*2-1; v=(co.y+.44)/(.74)*2-1; co=co.copy()
        if co.z>.34: co.z+=.045*max(0,1-u**4)*max(0,1-v**4)+.006*math.sin(co.x*9+co.y*7)
        return arc(co)
    return f
k=2*half/3
for i in range(3): a=-half+i*k+.008; b=a+k-.016; box('sofa_seat',(a,-.48,.25),(b,.34,.45),'boucle','furn',bev=.075,cuts=22,seg=6,warp=puff(a,b))
def back(co):
    co=co.copy(); t=(co.z-.22)/.55; co.y+=.10*t; e=min(1,(half-abs(co.x))/.5); co.z=.22+(co.z-.22)*(.62+.38*math.sqrt(max(0,1-(1-e)**2))); return arc(co)
box('sofa_back',(-half,.26,.22),(half,.56,.77),'boucle','furn',bev=.13,cuts=64,seg=8,warp=back)
def pillow(name,pos,yaw,tilt,s,m,h=.085):
    bm=bmesh.new(); n=28; sd=random.random()*9
    def g(sgn): 
        r=[]
        for i in range(n+1):
            for j in range(n+1):
                u=i/n*2-1; v=j/n*2-1; e=max(0,(1-abs(u)**3.2)*(1-abs(v)**3.2)); sx=1-.07*(1-v*v)*abs(u)**2; sy=1-.07*(1-u*u)*abs(v)**2
                r.append(bm.verts.new((u*s*sx,v*s*sy,sgn*h*e**.55+.006*math.sin(6*u+sd)*math.sin(5*v+sd)*e)))
        return r
    for sgn in (1,-1):
        r=g(sgn)
        for i in range(n):
            for j in range(n):
                q=(r[i*(n+1)+j],r[(i+1)*(n+1)+j],r[(i+1)*(n+1)+j+1],r[i*(n+1)+j+1]); bm.faces.new(q if sgn>0 else q[::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004)
    from mathutils import Matrix
    bm.transform(Matrix.Translation(pos)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt,4,'Y')); return add(name,bm,m,'furn',True)
def onsofa(x,r=.17,z=.70): 
    p=arc(Vector((x,r,z))); a=math.atan2(C.y-p.y,C.x-p.x); return p,a
for x,s,m in ((-1.45,.25,'rust'),(-1.08,.21,'ivory'),(1.38,.25,'boucle'),(1.0,.2,'rust')):
    p,a=onsofa(x,.13 if s>.22 else .02,.69 if s>.22 else .65); pillow('pillow',p,a,math.radians(72),s,m)
for (x,y,r,h) in ((3.45,2.75,.52,.33),(3.98,3.32,.33,.42)):
    lathe('table',rprof(r,.075,.02),(x,y,h-.075),'trav',seg=96); lathe('table_leg',rprof(r*.5,h-.09,.02),(x,y,.02),'trav',seg=64)
box('book1',(3.22,2.62,.331),(3.52,2.84,.356),'clay','furn',bev=.003,seg=1); box('book2',(3.24,2.63,.357),(3.5,2.83,.378),'ivory','furn',bev=.003,seg=1)
lathe('bowl',[(.05,0),(.09,.012),(.13,.05),(.145,.085),(.138,.085),(.12,.052),(.08,.022),(.0005,.02)],(3.68,2.93,.331),'dark')
lathe('vase',[(.05,0),(.085,.03),(.105,.10),(.09,.18),(.045,.235),(.035,.27),(.047,.30),(.04,.30),(.03,.27),(.0005,.25)],(.25,2.05,.5),'clay')
lathe('vase2',[(.04,0),(.06,.03),(.065,.12),(.03,.17),(.03,.20),(.024,.20),(.0005,.18)],(.25,1.78,.5),'ivory')
# lounge chair by the glass
cc=Vector((5.15,4.35,0)); lathe('chair_foot',rprof(.26,.05,.012,3),(*cc.xy,.0),'dark'); lathe('chair_seat',rprof(.42,.32,.12,8),(*cc.xy,.09),'boucle',seg=72)
def cb(co): a=math.radians(52)+co.x/.40; r=.40+co.y+.05*((co.z-.3)/.4); return Vector((cc.x+r*math.cos(a),cc.y+r*math.sin(a),.2+(co.z-.2)*(1-.42*(abs(co.x)/.80)**3)))
box('chair_back',(-.80,-.07,.2),(.80,.09,.76),'boucle','furn',bev=.075,cuts=40,seg=7,warp=cb)
# floor lamp
lathe('lamp_foot',rprof(.15,.025,.008,3),(1.05,5.25,0),'bronze'); tube('lamp_pole',[(1.05,5.25,.02),(1.05,5.25,.8),(1.05,5.25,1.52)],.009,'bronze','furn'); lathe('lamp_shade',[(.21,0),(.17,.3),(.168,.3),(.208,0)],(1.05,5.25,1.42),'shade')
# curtains, drawn back
def curtain(name,p0,p1,folds):
    bm=bmesh.new(); p0=Vector(p0); p1=Vector(p1); d=(p1-p0); n=Vector((-d.y,d.x,0)).normalized(); m=folds*12; r=[]
    for j in range(9):
        z=.015+(H-.05)*j/8; row=[]
        for i in range(m+1):
            t=i/m; A=.05*(1+.25*math.sin(i*.7))*(1-.25*j/8); q=p0+d*t+n*A*math.sin(t*folds*2*math.pi)+d.normalized()*.012*math.sin(t*folds*4*math.pi); row.append(bm.verts.new((q.x,q.y,z)))
        r.append(row)
    for A,B in zip(r,r[1:]):
        for i in range(m): bm.faces.new((A[i],A[i+1],B[i+1],B[i]))
    top=bm.faces[:]; bm.normal_update(); bmesh.ops.solidify(bm,geom=top,thickness=.006)   # real thickness, so each side gets its own light
    return add(name,bm,'curtain','furn',True)
curtain('curtain_a',(.12,5.80,0),(.78,5.80,0),8); curtain('curtain_b',(6.80,1.42,0),(6.80,2.1,0),8)
# olive tree
pc=(6.15,5.25,0); lathe('pot',[(.17,0),(.235,.05),(.27,.25),(.25,.42),(.225,.42),(.23,.36)],pc,'clay'); lathe('soil',[(.228,.355),(.2,.37)],pc,'soil')
def leafs(bm,p,d,n):
    for _ in range(n):
        q=p+Vector([random.gauss(0,.055) for _ in range(3)]); a=(d+Vector([random.gauss(0,.8) for _ in range(3)])).normalized(); s=a.cross(Vector([random.gauss(0,1) for _ in range(3)])).normalized(); up=a.cross(s); L=random.uniform(.05,.085); w=L*.16
        v=[bm.verts.new(x) for x in (q,q+a*L*.5+s*w+up*.004,q+a*L,q+a*L*.5-s*w+up*.004)]; bm.faces.new(v)
lb=bmesh.new()
def branch(p,d,L,r,lv):
    pts=[p]; q=p.copy(); dd=d.copy()
    for _ in range(6): dd=(dd+Vector([random.gauss(0,.11) for _ in range(3)])+Vector((0,0,.05))).normalized(); q=q+dd*L/6; pts.append(q.copy())
    tube('branch',pts,lambda t:r*(1-.45*t),'bark','plant',7)
    if lv==0:
        for q in pts[1:]: leafs(lb,q,dd,34)
        return
    for i in range(3 if lv>1 else 4):
        a=2*math.pi*i/3+random.random(); nd=(dd*.75+Vector((math.cos(a),math.sin(a),.35))*.75).normalized(); branch(pts[-1-(i%2)],nd,L*.62,r*.55,lv-1)
branch(Vector((pc[0],pc[1],.36)),Vector((-.04,-.03,1)),.85,.022,2); add('leaves',lb,'leaf','plant',False)

# ---------- outside: a hazy golden city, 75 m below ----------
city=bpy.data.collections.new('city'); S.collection.children.link(city)
def citymat():
    m=bpy.data.materials.new('city'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mix=N.new('ShaderNodeMixShader'); d=N.new('ShaderNodeBsdfDiffuse'); e=N.new('ShaderNodeEmission'); cam=N.new('ShaderNodeCameraData')
    r=N.new('ShaderNodeMath'); r.operation='DIVIDE'; r.inputs[1].default_value=-950; ex=N.new('ShaderNodeMath'); ex.operation='EXPONENT'; sub=N.new('ShaderNodeMath'); sub.operation='SUBTRACT'; sub.inputs[0].default_value=1
    L.new(cam.outputs['View Distance'],r.inputs[0]); L.new(r.outputs[0],ex.inputs[0]); L.new(ex.outputs[0],sub.inputs[1]); L.new(sub.outputs[0],mix.inputs[0]); e.inputs[0].default_value=(1.0,.77,.58,1); e.inputs[1].default_value=2.0
    info=N.new('ShaderNodeVertexColor'); info.layer_name='c'; br=N.new('ShaderNodeTexBrick'); geo=N.new('ShaderNodeUVMap'); geo.uv_map='UVMap'; L.new(geo.outputs[0],br.inputs[0]); br.inputs['Scale'].default_value=1; br.offset=0; br.inputs['Mortar Size'].default_value=.5; br.inputs['Brick Width'].default_value=2.6; br.inputs['Row Height'].default_value=3.1; br.inputs['Color1'].default_value=(.16,.17,.19,1); br.inputs['Color2'].default_value=(.42,.40,.38,1); br.inputs['Mortar'].default_value=(1,1,1,1)
    mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L.new(info.outputs[0],mu.inputs[6]); L.new(br.outputs[0],mu.inputs[7]); L.new(mu.outputs[2],d.inputs[0]); L.new(d.outputs[0],mix.inputs[1]); L.new(e.outputs[0],mix.inputs[2]); L.new(mix.outputs[0],o.inputs[0]); return m
def build_city():
    V=[];F=[];Cc=[];UV=[]; Z=-75
    def bx(x,y,w,d,h,c):
        n=len(V); V.extend([(x,y,Z),(x+w,y,Z),(x+w,y+d,Z),(x,y+d,Z),(x,y,Z+h),(x+w,y,Z+h),(x+w,y+d,Z+h),(x,y+d,Z+h)])
        for f,l in (((0,1,5,4),w),((1,2,6,5),d),((2,3,7,6),w),((3,0,4,7),d)): F.append(tuple(n+i for i in f)); Cc.append(c); UV.append([(0,0),(l,0),(l,h),(0,h)])
        F.append((n+4,n+5,n+6,n+7)); Cc.append(tuple(k*random.uniform(.35,.6) for k in c)); UV.append([(-.2,-.2)]*4)
    for i in range(-46,47):
        for j in range(-46,47):
            x,y=i*62,j*78; r=math.hypot(x,y)
            if r<95: continue
            dt=math.exp(-((x-900)**2+(y-1500)**2)/(2*330**2)); dt2=.45*math.exp(-((x+1300)**2+(y-1100)**2)/(2*260**2))
            for a in range(2):
                for b in range(3):
                    if random.random()<.12: continue
                    h=random.uniform(5,14)+(random.random()**3)*22; 
                    if random.random()<(dt+dt2)*.9: h=random.uniform(60,250)*(dt+dt2)**.5
                    c=random.choice([(.46,.41,.36),(.36,.33,.31),(.56,.52,.47),(.30,.25,.22),(.42,.30,.23),(.22,.23,.25)]); w=random.uniform(15,23); d=random.uniform(13,20); bx(x+a*25,y+b*22,w,d,min(h,62) if r<420 else h,c)
    for i in range(5200):   # street trees
        a=random.random()*6.283; r=100+1500*random.random()**.7; x,y=r*math.cos(a),r*math.sin(a); s=random.uniform(3,6.5); n=len(V); h=random.uniform(6,12)
        x=round(x/62)*62-4+random.uniform(-3,3) if i%2 else x
        ring=[(s*math.cos(k*1.0472)*random.uniform(.7,1.2),s*math.sin(k*1.0472)*random.uniform(.7,1.2)) for k in range(6)]
        V.extend([(x+u*.6,y+v*.6,Z+h*.25) for u,v in ring]+[(x+u,y+v,Z+h*.6) for u,v in ring]+[(x,y,Z+h)]); g=random.uniform(.6,1.2); c=(.075*g,.10*g,.045*g)
        for k in range(6): F.append((n+k,n+(k+1)%6,n+6+(k+1)%6,n+6+k)); Cc.append(c); UV.append([(-.2,-.2)]*4); F.append((n+6+k,n+6+(k+1)%6,n+12)); Cc.append(c); UV.append([(-.2,-.2)]*3)
    me=bpy.data.meshes.new('city'); me.from_pydata(V,[],F); uv=me.uv_layers.new(name='UVMap'); col=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); li=0
    for f,(q,c) in enumerate(zip(UV,Cc)):
        for k in range(len(q)): uv.data[li].uv=q[k]; col.data[li].color=(*c,1); li+=1
    cm=citymat(); me.materials.append(cm); o=bpy.data.objects.new('city',me); city.objects.link(o)
    n=120; vs=[]; fs=[]   # ground and a line of hills
    for i in range(n+1):
        for j in range(n+1):
            x=(i/n*2-1)*9000; y=(j/n*2-1)*9000; r=math.hypot(x,y); hh=max(0,(r-3300)/3000); hz=min(1,hh)*(260+170*math.sin(x*.0011+1)*math.cos(y*.0013)+70*math.sin(x*.004+y*.003)); vs.append((x,y,Z+hz))
    for i in range(n):
        for j in range(n): a=i*(n+1)+j; fs.append((a,a+n+1,a+n+2,a+1))
    g=bpy.data.meshes.new('ground'); g.from_pydata(vs,[],fs); uv=g.uv_layers.new(name='UVMap'); col=g.color_attributes.new('c','FLOAT_COLOR','CORNER')
    for l in col.data: l.color=(.24,.25,.17,1)
    for l in uv.data: l.uv=(-.2,-.2)
    g.materials.append(cm); city.objects.link(bpy.data.objects.new('ground',g))
build_city()
# light
w=bpy.data.worlds.new('sky'); S.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); cr=N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'],sp.inputs[0]); L.new(sp.outputs[2],cr.inputs[0]); L.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements; e[0].position=0; e[0].color=(1,.77,.58,1); e[1].position=.55; e[1].color=(.24,.44,.80,1); q=e.new(.16); q.color=(.72,.74,.80,1); bg.inputs[1].default_value=2.1
sun=bpy.data.lights.new('sun','SUN'); sun.energy=15; sun.color=(1,.80,.60); sun.angle=math.radians(1.2); so=bpy.data.objects.new('sun',sun); S.collection.objects.link(so)
az,el=math.radians(38),math.radians(17); so.rotation_euler=(-Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))).to_track_quat('-Z','Y').to_euler()

# ---------- render set-up ----------
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; GPU=None
for t_ in ('METAL','OPTIX','CUDA','HIP','ONEAPI'):
    try: P.compute_device_type=t_; P.get_devices()
    except Exception: continue
    if any(d.type==t_ for d in P.devices): GPU=t_; break
for d in P.devices: d.use=d.type==GPU
S.cycles.device='GPU' if GPU else 'CPU'; S.cycles.max_bounces=10; S.cycles.diffuse_bounces=8; S.cycles.use_denoising=True; S.cycles.sample_clamp_indirect=8; S.render.use_persistent_data=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=-.35
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); S.collection.objects.link(cam); S.camera=cam
def shoot(name,p,t,lens=22,res=(1512,900),spp=48):
    cd.type='PERSP'; cd.lens=lens; cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x,S.render.resolution_y=res; S.cycles.samples=spp; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92; S.render.filepath=os.path.join(REN,name); bpy.ops.render.render(write_still=True)
bad=[o.name for g in ('arch','furn') for o in G[g] if (lambda b:(b.from_mesh(o.data),b.calc_volume(signed=True))[1])(bmesh.new())<0]; print('INSIDE OUT',bad)
if MODE=='look':
    shoot('room 1.jpg',(6.1,.55,1.5),(1.9,4.6,.95)); shoot('room 2.jpg',(.75,.7,1.55),(5.6,5.2,1.0))
if MODE=='save':   # the same room as three objects, arch, furn and plant: what build_tower.py takes from room.blend
    for grp,obs in G.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); bpy.context.view_layer.objects.active.name=grp
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/room.blend',relative_remap=True)
print('DONE',{k:len(v) for k,v in G.items()} if MODE=='look' else '')
