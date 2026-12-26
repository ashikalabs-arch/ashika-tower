# The building: two oval towers joined by a sky pool, on a made-up stretch of the Miami shoreline at dusk. Everything in it is made by these scripts; nothing is downloaded.
# You do not have to call this by hand: `npm run render` does (render.mjs). By hand:  blender -b room.blend -P build_tower.py -- <camera> <width> <samples> <output> [exposure] [x0,x1,y0,y1 part of the frame]
# x is east (the ocean), y is north, z is up. Ground is z=0, the sea is z=-2.
import bpy,bmesh,math,os,sys,random,time
import numpy as np
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:]; CAMN,WID,SPP,NAME=a[0],int(a[1]),int(a[2]),a[3]; EXPO=float(a[4]) if len(a)>4 else .75
H0=os.path.dirname(os.path.abspath(__file__)); REN=H0+'/renders'; t0=time.time(); random.seed(21); S=bpy.context.scene
P=bpy.context.preferences.addons['cycles'].preferences; GPU=None
for t_ in ('METAL','OPTIX','CUDA','HIP','ONEAPI'):   # the graphics chip, whichever kind it is; without one the processor does it, many times slower
    try: P.compute_device_type=t_; P.get_devices()
    except Exception: continue
    if any(d.type==t_ for d in P.devices): GPU=t_; break
for d in P.devices: d.use=d.type==GPU
S.cycles.device='GPU' if GPU else 'CPU'; print('RENDERS ON',GPU or 'the processor (slow: no graphics chip was found)',flush=True)
room={n:bpy.data.objects[n] for n in ('arch','furn','plant')}; cam=S.camera   # the test room's furniture is reused as far-away filling
for o in list(bpy.data.objects):
    if o!=cam and o not in room.values(): bpy.data.objects.remove(o)
for o in room.values():
    for c in list(o.users_collection): c.objects.unlink(o)
Z=0.; SEA=-2.; home=S.collection
exec(open(H0+'/tower_lib.py').read())
site=new_col('site'); S.collection.children.link(site); city=site
def tick(n): print('T',n,round(time.time()-t0,1),flush=True)
def sstep(q,v,e0,e1):
    r=q.n('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; q.put(r.inputs[0],v); r.inputs[1].default_value=e0; r.inputs[2].default_value=e1; return r.outputs[0]

# ---------- materials ----------
white=simple('white',(.78,.76,.72),.45,nscale=1.5,namt=.04); plaster=simple('plaster_i',(.72,.68,.62),.9); ifloor=simple('ifloor',(.36,.27,.19),.35,nscale=2.5,namt=.12)
deckm,q=new('deckm'); ge=q.n('ShaderNodeNewGeometry'); se=q.n('ShaderNodeSeparateXYZ'); q.L.new(ge.outputs['Position'],se.inputs[0]); dn=q.n('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value=1.6; dn.inputs['Detail'].default_value=6; q.L.new(ge.outputs['Position'],dn.inputs['Vector'])
finish(deckm,pbr(q,q.mix(q.m('LESS_THAN',q.m('MINIMUM',q.m('PINGPONG',se.outputs[0],.45),q.m('PINGPONG',q.m('ADD',se.outputs[1],.2),.9)),.006),q.mix(dn.outputs[0],(.44,.41,.37,1),(.56,.53,.48,1)),(.22,.21,.19,1)),q.m('MULTIPLY_ADD',dn.outputs[0],.2,.38)),0); bronze=simple('bronze_f',(.05,.045,.04),.32,.6); steel=simple('steel',(.55,.55,.56),.3,.9); trav=simple('trav_p',(.58,.50,.40),.55,nscale=.6,namt=.14)
wglass=glassmat('wglass',(.80,.90,.87),1.6,.30); bglass=glassmat('bglass',(.88,.96,.93),1.5,.08); skyglass=glassmat('skyglass',(.85,.97,.95),1.5,.02); clearg=glassmat('clearg',(.97,.985,.975),1.5,.02); gedge=simple('gedge',(.08,.24,.19),.15)
down=simple('downlight',(1,.8,.6),.5,em=(1,.72,.45),es=45); lawnm=simple('lawn_d',(.045,.085,.025),.8,nscale=4,namt=.2); leaf=simple('leaf_h',(.05,.085,.03),.6,nscale=9,namt=.25); leaf2=simple('leaf_d',(.06,.10,.045),.6,haze=HZ,nscale=3,namt=.3)
RM={m.name:m for o in room.values() for m in o.data.materials}; unlit=simple('off',(.5,.45,.4),.8); W=(1,.62,.32); N3=(1,.78,.56)
walnut=simple('walnut',(.16,.10,.065),.4,nscale=4); darkm=simple('darkm',(.03,.03,.03),.5); linen=simple('linen',(.68,.63,.55),.9,nscale=30,namt=.06); linw=simple('linen_w',(.80,.78,.74),.9)
bluef=simple('blue_f',(.20,.27,.36),.9); terra=simple('terra_f',(.50,.25,.16),.9); stonei=simple('stone_i',(.55,.5,.44),.4); rugm=simple('rugm',(.55,.5,.43),1.)
def poolmat(n,s,haze=0):
    m,q=new(n); ge=q.n('ShaderNodeNewGeometry'); t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.6; t.inputs['Detail'].default_value=2; q.L.new(ge.outputs['Position'],t.inputs['Vector'])
    wp=q.n('ShaderNodeVectorMath',operation='ADD'); q.L.new(ge.outputs['Position'],wp.inputs[0]); q.L.new(t.outputs['Color'],wp.inputs[1]); v=q.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=2.3; q.L.new(wp.outputs[0],v.inputs['Vector'])
    net=q.m('EXPONENT',q.m('MULTIPLY',v.outputs['Distance'],-9.)); em=q.n('ShaderNodeEmission'); q.L.new(q.mix(net,(.0,.30,.42,1),(.22,.85,.84,1)),em.inputs[0]); q.L.new(q.m('MULTIPLY_ADD',net,s*.9,s*.5),em.inputs[1])
    gl=q.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; mx=q.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.12; q.L.new(em.outputs[0],mx.inputs[1]); q.L.new(gl.outputs[0],mx.inputs[2]); finish(m,mx.outputs[0],haze); return m
def calmwater(n):   # the still water of the penthouses' pools (penthouse.py), for the pools seen next to them
    wat,q=new(n); ge=q.n('ShaderNodeNewGeometry'); wn1=q.n('ShaderNodeTexNoise'); wn1.inputs['Scale'].default_value=1.3; wn1.inputs['Detail'].default_value=2; q.L.new(ge.outputs['Position'],wn1.inputs['Vector']); wn2=q.n('ShaderNodeTexNoise'); wn2.inputs['Scale'].default_value=7.; wn2.inputs['Detail'].default_value=3; q.L.new(ge.outputs['Position'],wn2.inputs['Vector'])
    wp=q.n('ShaderNodeVectorMath',operation='ADD'); q.L.new(ge.outputs['Position'],wp.inputs[0]); q.L.new(wn1.outputs['Color'],wp.inputs[1]); vo=q.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=3.2; q.L.new(wp.outputs[0],vo.inputs['Vector']); net=q.m('EXPONENT',q.m('MULTIPLY',vo.outputs['Distance'],-5.))
    em=q.n('ShaderNodeEmission'); q.L.new(q.mix(q.m('MULTIPLY_ADD',net,.35,q.m('MULTIPLY',wn1.outputs[0],.3)),(.02,.42,.50,1),(.30,.86,.84,1)),em.inputs[0]); em.inputs[1].default_value=.75
    bu=q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.05; q.L.new(q.m('ADD',wn2.outputs[0],q.m('MULTIPLY',wn1.outputs[0],1.5)),bu.inputs['Height']); gl_=q.n('ShaderNodeBsdfGlossy'); gl_.inputs['Roughness'].default_value=.015; q.L.new(bu.outputs[0],gl_.inputs['Normal'])
    dt=q.n('ShaderNodeVectorMath',operation='DOT_PRODUCT'); q.L.new(ge.outputs['Incoming'],dt.inputs[0]); q.L.new(bu.outputs[0],dt.inputs[1]); fr=q.m('MULTIPLY_ADD',q.m('POWER',q.m('SUBTRACT',1.,q.m('ABSOLUTE',dt.outputs['Value'])),4.),.94,.04)
    mx=q.n('ShaderNodeMixShader'); q.L.new(fr,mx.inputs[0]); q.L.new(em.outputs[0],mx.inputs[1]); q.L.new(gl_.outputs[0],mx.inputs[2]); finish(wat,mx.outputs[0],0); return wat
pool=calmwater('pool'); poolf=poolmat('pool_far',1.3,HZ); skyp=calmwater('skypool')   # the pools on the bridge and by the beach would glow far more than the penthouses' pools

# ---------- the floor plate: a soft oval, long side to the ocean ----------
NP=160; NB=NP//8; AX,BW=27.,16.5; PIT=3.6; ZP=5.4; FG=4; FB=38; SKY0=34   # NB: window bays to a floor. FG: first of the two gym floors that cross between the towers; FB: first of the three floors that cross between the towers; SKY0: first of the sky floors
CY=33.; NFN,NFS=52,46; DX0=6.   # each tower's distance from the middle; floors, north and south; how far the beach side has moved out to make room for the larger towers
# homes on a floor: name, first and last point of the glass line (NP points, 0 at the ocean tip, running north), living bays, view. The walls between homes stand at the first and last points.
HOMES_T=(('01',0,32,(0,1)),('03',32,48,(4,)),('05',48,80,(8,9)),('06',80,112,(10,11)),('04',112,128,(15,)),('02',128,160,(18,19)))   # levels 1 to 33: six
HOMES_S=(('01',0,40,(0,1)),('03',40,80,(8,9)),('04',80,120,(10,11)),('02',120,160,(18,19)))   # levels 34 and up: four
def oval(a_,b_,n=2.5,N=NP):
    t=np.linspace(0,2*np.pi,4000,endpoint=False); c,s=np.cos(t),np.sin(t); p=np.c_[a_*np.sign(c)*np.abs(c)**(2/n),b_*np.sign(s)*np.abs(s)**(2/n)]; q_=np.r_[p,p[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q_,axis=0),axis=1))]; u=np.arange(N)*d[-1]/N; i=np.searchsorted(d,u,'right')-1; f=(u-d[i])/(d[i+1]-d[i]); return q_[i]*(1-f[:,None])+q_[i+1]*f[:,None]
def nrm(P_): t=np.roll(P_,-1,0)-np.roll(P_,1,0); n_=np.c_[t[:,1],-t[:,0]]; return n_/np.linalg.norm(n_,axis=1)[:,None]
def off(P_,d): return P_+nrm(P_)*(d if np.isscalar(d) else np.asarray(d)[:,None])
G=oval(AX,BW); nG=nrm(G); DEP=2.3+1.1*np.clip(nG[:,0],0,1)**1.5; E=off(G,DEP); BK=oval(AX-6.5,BW-6.5)   # glass line, terrace depth, slab edge, back wall of the rooms
def loft(n,rings,m,col,cap0=False,cap1=False,smooth=True):
    bm=bmesh.new(); R=[[bm.verts.new((p[0],p[1],z)) for p in P_] for P_,z in rings]; k=len(R[0]); caps=[]
    for A1,B1 in zip(R,R[1:]):
        for i in range(k): bm.faces.new((A1[i],A1[(i+1)%k],B1[(i+1)%k],B1[i])).smooth=smooth
    if cap0: caps.append(bm.faces.new(R[0][::-1]))
    if cap1: caps.append(bm.faces.new(R[-1]))
    for f in caps:
        for e in f.edges: e.smooth=False
    return obj(n,bm,m,col)
def post(bm,p,n_,w,d,z0,z1): bmesh.ops.create_cube(bm,size=1,matrix=T((p[0],p[1],(z0+z1)/2))@Matrix.Rotation(math.atan2(n_[1],n_[0]),4,'Z')@Matrix.Diagonal((d,w,z1-z0,1)))
def wall(bm,p,r,th,z0,z1): p=np.array(p); r=np.array(r); d=r-p; c=(p+r)/2; bmesh.ops.create_cube(bm,size=1,matrix=T((c[0],c[1],(z0+z1)/2))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')@Matrix.Diagonal((np.linalg.norm(d),th,z1-z0,1)))
slabc=new_col('slab'); railc=new_col('rail'); body=new_col('body'); CH=PIT-.36
loft('slab',[(off(E,-.12),-.36),(off(E,-.03),-.33),(E,-.27),(E,.38),(off(E,-.03),.45),(off(E,-.17),.45),(off(E,-.2),.42),(off(E,-.2),-.03)],white,slabc,True,True)   # the white ribbon: slab edge turned up into a low wall
loft('deck',[(off(E,-.22),-.02),(off(G,-.02),-.02)],deckm,slabc,smooth=False); loft('ifloor',[(off(G,-.02),0.)],ifloor,slabc,cap1=True)
RB=off(E,-.1); nRB=nrm(RB); bm=bmesh.new(); ed=bmesh.new()   # glass balustrade: separate panels, each a hair out of line, green edges
for k in range(NP//2):
    i=2*k; pa=RB[i]*.97+RB[i+1]*.03; pb=RB[i+1]; pc=RB[(i+2)%NP]*.97+RB[i+1]*.03; o_=nRB[i+1]*random.gauss(0,.003)
    lo=[bm.verts.new((p[0],p[1],.45)) for p in (pa,pb,pc)]; hi=[bm.verts.new((p[0]+o_[0],p[1]+o_[1],1.16)) for p in (pa,pb,pc)]
    for j in range(2): bm.faces.new((lo[j],lo[j+1],hi[j+1],hi[j])).smooth=True
    for p in (pa,pc): bmesh.ops.create_cube(ed,size=1,matrix=T((p[0],p[1],.8))@Matrix.Diagonal((.014,.014,.7,1)))
o=obj('balustrade',bm,bglass,railc); o.visible_shadow=False; obj('edges',ed,gedge,railc)
def link_variant(side):   # where a link meets a tower, the white ribbon and its glass rail are left out, so the floor runs through
    ms={i for i in range(NP) if E[i][1]*side>0 and -9.2<E[i][0]<13.2}; sc=new_col('slab_link'); rc=new_col('rail_link'); bm=bmesh.new()
    R=[[bm.verts.new((p[0],p[1],-.03 if (i in ms and z>-.03) else z)) for i,p in enumerate(P_)] for P_,z in ((off(E,-.12),-.36),(off(E,-.03),-.33),(E,-.27),(E,.38),(off(E,-.03),.45),(off(E,-.17),.45),(off(E,-.2),.42),(off(E,-.2),-.03))]
    for A1,B1 in zip(R,R[1:]):
        for i in range(NP): bm.faces.new((A1[i],A1[(i+1)%NP],B1[(i+1)%NP],B1[i])).smooth=True
    for f in (bm.faces.new(R[0][::-1]),bm.faces.new(R[-1])):
        for e in f.edges: e.smooth=False
    obj('slab',bm,white,sc)
    for o in slabc.objects:
        if o.name.startswith(('deck','ifloor')): sc.objects.link(bpy.data.objects.new(o.name,o.data))
    bm=bmesh.new(); ed=bmesh.new()
    for k in range(NP//2):
        i=2*k
        if {i,i+1,(i+2)%NP}&ms: continue
        pa=RB[i]*.97+RB[i+1]*.03; pb=RB[i+1]; pc=RB[(i+2)%NP]*.97+RB[i+1]*.03; lo=[bm.verts.new((p[0],p[1],.45)) for p in (pa,pb,pc)]; hi=[bm.verts.new((p[0],p[1],1.16)) for p in (pa,pb,pc)]
        for j in range(2): bm.faces.new((lo[j],lo[j+1],hi[j+1],hi[j])).smooth=True
        for p in (pa,pc): bmesh.ops.create_cube(ed,size=1,matrix=T((p[0],p[1],.8))@Matrix.Diagonal((.014,.014,.7,1)))
    o=obj('balustrade',bm,bglass,rc); o.visible_shadow=False; obj('edges',ed,gedge,rc); return sc,rc,{k for k in range(NB) if any((8*k+j)%NP in ms for j in range(9))}
LV={1:link_variant(1),-1:link_variant(-1)}
bm=bmesh.new()   # window wall: flat panes, each slightly tilted so reflections break as on a real facade
for k in range(NP//2):
    i=2*k; p0,p1=G[i],G[(i+2)%NP]; n_=nG[i+1]; t1,t2=random.gauss(0,.004),random.gauss(0,.004)
    bm.faces.new([bm.verts.new((p[0]+n_[0]*d,p[1]+n_[1]*d,z)) for p,z,d in ((p0,.05,-t1-t2),(p1,.05,t1-t2),(p1,3.04,t1+t2),(p0,3.04,-t1+t2))])
o=obj('windows',bm,wglass,body); o.visible_shadow=False
bm=bmesh.new()
for i in range(0,NP,2): post(bm,G[i],nG[i],.05,.13,0,3.04)
obj('mullions',bm,bronze,body); loft('head',[(off(G,.07),3.04),(off(G,.07),CH)],white,body,smooth=False); loft('back',[(BK,0.),(BK,CH)],plaster,body,smooth=False)
GI=off(G,-.15); GF,EF=off(G,.12),off(E,-.45); WV={}   # inside walls, by kind of floor: 'T' six homes, 'S' four homes, 'A' shared floors with no homes
for kind,HL in (('T',HOMES_T),('S',HOMES_S),('A',())):
    c=new_col('walls_'+kind); bm=bmesh.new(); party={h[1] for h in HL}; open_={8*max(h[3]) for h in HL if len(h[3])==2}   # a home with two living bays has no wall between them
    for i in range(0,NP,8):
        if i in party: wall(bm,GI[i],BK[i],.30,0,CH); wall(bm,GF[i],EF[i],.18,0,CH)   # between homes: a thick wall inside and a fin across the terrace
        elif HL and i not in open_: wall(bm,GI[i],BK[i],.12,0,CH)   # between rooms
    obj('walls',bm,white,c); WV[kind]=c
# On the bridge's levels a public corridor, two metres wide, runs from the lift lobby to the bridge, so that nobody has to cross a home to reach it.
# It takes the place of the wall between the two sky homes on the bridge's side. `side` is the side of the tower the bridge is on: -1 for the north tower, 1 for the south.
CW=1.; YGL=BW; YLB=5.6   # half its width; the glass line; the edge of the lift lobby
for side,mid in ((-1,120),(1,40)):
    c=new_col('walls_bridge'); bm=bmesh.new()
    for i in range(0,NP,8):
        if i==mid: continue
        if i in {h[1] for h in HOMES_S}: wall(bm,GI[i],BK[i],.30,0,CH); wall(bm,GF[i],EF[i],.18,0,CH)
        elif i not in {8*max(h[3]) for h in HOMES_S}: wall(bm,GI[i],BK[i],.12,0,CH)
    for x in (-CW-.12,CW+.12): wall(bm,(x,side*YLB),(x,side*(YGL-.12)),.24,0,CH)
    for x0,x1 in ((-1.86,-CW),(CW,1.86)): wall(bm,((x0+x1)/2,side*(YGL-.12)),((x0+x1)/2,side*(YGL+.12)),x1-x0,0,CH)   # solid ends where the glass on both sides stops
    obj('walls',bm,white,c); L_=lambda y0,y1,x0,x1,z0,z1: ((x0,min(side*y0,side*y1),z0),(x1,max(side*y0,side*y1),z1))
    bxs('br_cor_floor',[L_(YLB,YGL+.4,-CW,CW,0,.012)],stonei,c); bxs('br_cor_run',[L_(YLB+.6,YGL-.5,-.6,.6,.012,.02)],rugm,c); bxs('br_cor_back',[L_(YLB+.16,YGL-.28,x,x+.008,0,CH) for x in (-CW,CW-.008)],simple('cor_back',(.05,.032,.02),.75),c); bxs('br_cor_slats',[L_(y,y+.06,x,x+.03,0,CH) for x in (-CW,CW-.03) for y in np.arange(YLB+.2,YGL-.3,.12)],walnut,c)
    bxs('br_cor_light',[L_(YLB+.4,YGL-.4,x,x+.04,CH-.03,CH-.01) for x in (-.8,.76)],emis('br_cor_glow',(1,.66,.36),7),c); area(c,(0,side*11.,CH-.08),1.6,130,W); area(c,(0,side*(YGL-.7),CH-.08),.9,150,W)
    WV['S%+d'%side]=c
def body_bridge(side):   # the tower's glass wall with the opening for that corridor
    c=new_col('body_bridge')
    for o in body.objects:
        if o.type=='MESH' and o.name.split('.')[0] in ('windows','mullions','head','back','columns'):   # the column that stood on this line gives way to the corridor's two walls
            me=o.data.copy(); b_=bmesh.new(); b_.from_mesh(me); nm=o.name.split('.')[0]; lim=1.9 if nm!='mullions' else 1.2
            bmesh.ops.delete(b_,geom=[f for f in b_.faces if abs(f.calc_center_median().x)<(lim if nm!='head' else -1) and f.calc_center_median().y*side>(YGL-.6 if nm not in ('back','columns') else 0) and (nm!='back' or abs(f.calc_center_median().x)<1.)],context='FACES'); b_.to_mesh(me); b_.free(); o2=bpy.data.objects.new(o.name,me); o2.visible_shadow=o.visible_shadow; c.objects.link(o2)
        else: c.objects.link(o)
    return c
bm=bmesh.new(); GC=off(G,-1.2)
for i in range(8,NP,16): bmesh.ops.create_cone(bm,cap_ends=False,segments=20,radius1=.3,radius2=.3,depth=CH,matrix=T((GC[i][0],GC[i][1],CH/2)))
obj('columns',bm,white,body,True)
bm=bmesh.new(); GD=off(G,1.15)
for i in range(2,NP,4): bmesh.ops.create_circle(bm,cap_ends=True,segments=8,radius=.05,matrix=T((GD[i][0],GD[i][1],CH-.004))@Matrix.Rotation(math.pi,4,'X'))
obj('downlights',bm,down,body)
BAY=[]   # the window bays: x along the glass, y pointing out
for k in range(NB):
    p0,p1=G[8*k],G[(8*k+8)%NP]; m_=(p0+p1)/2; t=(p1-p0)/np.linalg.norm(p1-p0); n_=(t[1],-t[0]); BAY.append(Matrix(((-t[0],n_[0],0,m_[0]),(-t[1],n_[1],0,m_[1]),(0,0,1,0),(0,0,0,1))))

# ---------- what is seen in each bay: room, lamps, ceiling light, curtains ----------
MR=T((0,-.15,0))@Matrix.Diagonal((.97,1,1,1))@T((-3.5,-6,0))   # the test room's coordinates to a bay's
def furnset(n,swap,plant=False,base=True,extra=None):
    c=new_col(n)
    for k in (('furn',) if base else ())+(('plant',) if plant else ()):
        me=room[k].data.copy(); kill=[i for i,m in enumerate(me.materials) if m.name=='curtain']
        if kill: bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in kill],context='FACES'); bm.to_mesh(me); bm.free()
        for i,m in enumerate(me.materials):
            if m.name in swap: me.materials[i]=swap[m.name]
        me.transform(MR); c.objects.link(bpy.data.objects.new(k,me))
    if extra:
        had=set(c.objects); extra(c)
        for o in set(c.objects)-had: o.data.transform(MR)
    return c
lampm=emis('shade_a',(1,.66,.36),6); pendm=emis('pendant',N3,16)
def dining(on):
    def f(c):
        bxs('table',[((2.2,2.5,.72),(4.9,3.6,.76))],walnut,c); bxs('legs',[((2.5,2.95,0),(2.6,3.15,.72)),((4.5,2.95,0),(4.6,3.15,.72))],darkm,c); L=[]
        for x in (2.6,3.35,4.1):
            for y,s in ((2.15,-1),(3.75,1)): L+=[((x,y,.42),(x+.45,y+.42,.48)),((x,y+(.40 if s>0 else 0),.48),(x+.45,y+(.44 if s>0 else .04),.86)),((x+.02,y+.02,0),(x+.05,y+.05,.42)),((x+.4,y+.36,0),(x+.43,y+.39,.42))]
        bxs('chairs',L,linen,c,.008); bm=bmesh.new()
        for x in (2.8,3.55,4.3): bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.11,matrix=T((x,3.05,1.75)))
        obj('pend',bm,pendm if on else unlit,c,True); bxs('cord',[((x-.004,3.046,1.85),(x+.004,3.054,2.95)) for x in (2.8,3.55,4.3)],darkm,c)
        bxs('kitchen',[((.06,.4,0),(.7,5.0,.92))],stonei,c,.01); bxs('rugd',[((1.8,1.9,0),(5.3,4.2,.012))],rugm,c)
    return f
def bedset(n,fab,on):
    c=new_col(n); bxs('head',[((-3.36,-5.0,0),(-3.26,-1.4,1.45))],fab,c,.02); bxs('bed',[((-3.25,-4.15,0),(-1.1,-2.25,.30))],walnut,c); bxs('matt',[((-3.22,-4.12,.30),(-1.13,-2.28,.55))],linw,c,.06)
    bxs('duvet',[((-2.55,-4.17,.50),(-1.08,-2.23,.62))],fab,c,.05); bxs('pillows',[((-3.2,-4.05,.55),(-2.7,-3.25,.74)),((-3.2,-3.15,.55),(-2.7,-2.35,.74))],linw,c,.07)
    bxs('night',[((-3.25,-4.85,0),(-2.8,-4.3,.5)),((-3.25,-2.1,0),(-2.8,-1.55,.5)),((-.95,-3.9,0),(-.5,-2.5,.42))],walnut,c,.01); bxs('lamps',[((-3.12,-4.68,.62),(-2.92,-4.48,.92)),((-3.12,-1.93,.62),(-2.92,-1.73,.92))],lampm if on else unlit,c,.02)
    bxs('rugb',[((-3.2,-5.1,0),(.2,-1.3,.012))],rugm,c); bxs('ward',[((3.0,-6.2,0),(3.34,-1.2,2.7))],walnut,c); bxs('chair',[((1.3,-2.2,0),(2.2,-1.3,.42)),((1.3,-2.3,.42),(2.2,-2.1,.85))],fab,c,.06); return c
grey=tinted(RM['boucle'],(.32,.34,.36)); green=tinted(RM['boucle'],(.35,.40,.27)); sand_=tinted(RM['boucle'],(.75,.62,.48))
FS=[(furnset('lo_iv_on',dict(shade=lampm),True),3),(furnset('lo_gr_on',dict(shade=lampm,boucle=grey)),2),(furnset('lo_gn_off',dict(shade=unlit,boucle=green),True),2),(furnset('lo_sa_off',dict(shade=unlit,boucle=sand_)),1.5),
    (furnset('din_on',{},base=False,extra=dining(True)),2),(furnset('din_off',{},True,False,dining(False)),1),(bedset('bed_a',linen,True),2),(bedset('bed_b',bluef,False),1.5),(bedset('bed_c',terra,True),1)]
def lightcol(n,pw,c): k=new_col(n); area(k,(0,-3.2,CH-.06),2.4,pw,c); return k
LS=[(lightcol('L_bright',260,W),4),(lightcol('L_dim',90,W),3),(lightcol('L_neutral',220,N3),1.5),(None,2.2)]
def curtcol(n,x0,x1): k=new_col(n); curtain(k,(x0,-.3,0),(x1,-.3,0)); return k
CS=[(None,5.5),(curtcol('c_half',0.,3.3),1.3),(curtcol('c_half2',-3.3,-.4),1.2),(curtcol('c_full',-3.3,3.3),2)]
seat=new_col('seat'); fab=simple('fab',(.55,.50,.43),.9,nscale=20)   # things people leave on terraces
bxs('fr',[((0,0,.12),(1.9,.8,.17)),((0,0,.17),(.05,.8,.52)),((1.85,0,.17),(1.9,.8,.52)),((.1,.1,0),(.14,.14,.12)),((1.76,.1,0),(1.8,.14,.12)),((.1,.66,0),(.14,.7,.12)),((1.76,.66,0),(1.8,.7,.12))],bronze,seat)
bxs('cu',[((.07,.03,.17),(.94,.78,.36)),((.96,.03,.17),(1.83,.78,.36)),((.07,0,.34),(.94,.2,.72)),((.96,0,.34),(1.83,.2,.72))],fab,seat,.05); bxs('tb',[((.6,1.05,.26),(1.3,1.5,.30)),((.9,1.2,0),(1.0,1.3,.26))],stonei,seat,.008)
planter=new_col('planter'); bxs('box',[((0,0,0),(2.2,.42,.5))],bronze,planter,.01); leaves('hedge_l',lambda r,n:np.c_[r.uniform(.05,2.15,n),.21+r.normal(0,.13,n),.48+np.abs(r.normal(0,.2,n))],4000,.075,leaf,planter)
ptree=new_col('ptree'); o=bpy.data.objects.new('p',room['plant'].data); o.location=(-6.15,-5.25,0); ptree.objects.link(o); pbush=new_col('pbush'); ppalm=new_col('ppalm')   # the last two are filled once the trees exist

# ---------- stack the towers ----------
def pick(L): return random.choices([x for x,_ in L],[w for _,w in L])[0]
exec(open(H0+'/tower_homes.py').read())   # the homes behind the windows, and tower()
BODYB={s_:body_bridge(s_) for s_ in (-1,1)}; pent=new_col('penthouse'); tower(0,CY,NFN,1,pent); tower(0,-CY,NFS,2,pent)   # the top of each tower: two penthouses, built in penthouse.py
import json; q_=json.load(open(H0+'/random_after_towers.json')); random.setstate((q_[0],tuple(q_[1]),q_[2])); print('LEVELS dark, dim, lit',LEVELS)   # everything after this point keeps the places it had
tick('towers')

# ---------- trees ----------
frond=simple('frond',(.06,.11,.03),.5,haze=HZ,nscale=.8,namt=.2); trunkm=simple('ptrunk',(.30,.27,.23),.8,haze=HZ,nscale=6,namt=.2); shaft=simple('pshaft',(.16,.26,.10),.4,haze=HZ)
def palm(sd,H,royal):
    rg=np.random.default_rng(sd); V=[];F=[];MI=[]; n=10; lean=0 if royal else rg.uniform(.3,1.1); az=rg.uniform(0,6.28); r0=.27 if royal else .17; ring=[]
    for i in range(n+1):
        u=i/n; o_=lean*H*.13*u*u; r=r0*(1-.3*u)*(1.2 if royal and .2<u<.55 else 1)*(.75 if royal and u>.86 else 1); k=len(V)
        V+=[(math.cos(az)*o_+r*math.cos(j*.7854),math.sin(az)*o_+r*math.sin(j*.7854),H*u) for j in range(8)]
        if i: F+=[(k-8+j,k-8+(j+1)%8,k+(j+1)%8,k+j) for j in range(8)]; MI+=[2 if royal and u>.86 else 0]*8
    top=np.array((math.cos(az)*lean*H*.13,math.sin(az)*lean*H*.13,H)); K=22 if royal else 18; st=20
    for k in range(K):
        phi=2*math.pi*k/K+rg.uniform(-.25,.25); e0=rg.uniform(-.55,1.3); L=rg.uniform(3.6,4.8)*(H/12)**.3; bend=rg.uniform(1.2,2.0); p=top.copy(); side=np.array([-math.sin(phi),math.cos(phi),0.])
        for s in range(st+1):
            u=s/st; e=e0-bend*u**1.3; d=np.array([math.cos(phi)*math.cos(e),math.sin(phi)*math.cos(e),math.sin(e)])
            if s: p=p+d*L/st
            if s<2: continue
            ll=L*.24*math.sin(math.pi*min(1,u*1.04)**.75)+.12; h=L/st*.48
            for sg in (-1,1):
                tip=p+side*sg*ll*.82+d*ll*.3+np.array([0,0,-ll*(.2+.55*u)]); i0=len(V); V+=[tuple(p-d*h),tuple(p+d*h),tuple(tip+d*h*.5),tuple(tip-d*h*.5)]; F.append((i0,i0+1,i0+2,i0+3)); MI.append(1)
    me=bpy.data.meshes.new('palm'); me.from_pydata(V,[],F); me.polygons.foreach_set('material_index',MI)
    for m in (trunkm,frond,shaft): me.materials.append(m)
    return me
ROY=[palm(i,h,True) for i,h in enumerate((12,14.5,16.5))]; COC=[palm(10+i,h,False) for i,h in enumerate((8,10,11.5))]; PAL=ROY+COC
def blob(sx,sz):
    def f(r,n): d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.abs(d[:,2]); return d*np.array([sx,sx,sz])*r.uniform(.55,1,(n,1))
    return f
corem=simple('bush_core',(.03,.05,.025),.9,haze=HZ); leaf3=simple('leaf_l',(.13,.19,.07),.55,haze=HZ,nscale=4,namt=.3); straw=simple('straw',(.36,.33,.19),.8,haze=HZ,nscale=5,namt=.2)
def bush(sd,sx,sz,n=1500):
    rg=np.random.default_rng(sd); d=rg.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.abs(d[:,2]); lump=1+.22*np.sin(d[:,0]*5+sd)*np.cos(d[:,1]*4+sd); S_=np.array([sx,sx,sz]); p=d*S_*lump[:,None]*rg.uniform(.85,1.03,(n,1))
    t1=np.cross(d,[0,0,1.]); t1/=np.linalg.norm(t1,axis=1)[:,None]+1e-6; t2=np.cross(d,t1); a_=rg.uniform(0,6.28,n); u=t1*np.cos(a_)[:,None]+t2*np.sin(a_)[:,None]; u=u+d*rg.normal(0,.3,(n,1)); v=np.cross(d,u); s_=rg.uniform(.08,.15,(n,1))
    V=np.stack([p-u*s_-v*s_*.75,p+u*s_-v*s_*.75,p+u*s_+v*s_*.75,p-u*s_+v*s_*.75],1).reshape(-1,3); F=np.arange(n*4).reshape(-1,4).tolist(); k=len(V); la,lo=7,14; C=[]
    for i in range(la+1):
        for j in range(lo): t_=math.pi/2*i/la; f_=2*math.pi*j/lo; C.append((sx*.84*math.cos(t_)*math.cos(f_),sx*.84*math.cos(t_)*math.sin(f_),sz*.84*math.sin(t_)))
    F+=[(k+i*lo+j,k+i*lo+(j+1)%lo,k+(i+1)*lo+(j+1)%lo,k+(i+1)*lo+j) for i in range(la) for j in range(lo)]
    me=bpy.data.meshes.new('bush'); me.from_pydata(V.tolist()+C,[],F); me.materials.append(leaf3); me.materials.append(corem); me.polygons.foreach_set('material_index',[0]*n+[1]*(la*lo)); return me
BUSH=[bush(i,s_,h_) for i,(s_,h_) in enumerate(((1.6,1.0),(2.3,1.3),(1.1,.75),(1.9,.9)))]
def tuft(sd,n=46):
    rg=np.random.default_rng(sd); V=[];F=[]
    for i in range(n):
        x,y=rg.normal(0,.16,2); a_=rg.uniform(0,6.28); h=rg.uniform(.45,.95); ln=rg.uniform(.05,.4); dx,dy=math.cos(a_),math.sin(a_); w=.012; k=len(V)
        V+=[(x-dy*w,y+dx*w,0),(x+dy*w,y-dx*w,0),(x+dx*ln*.4+dy*w,y+dy*ln*.4-dx*w,h*.6),(x+dx*ln*.4-dy*w,y+dy*ln*.4+dx*w,h*.6),(x+dx*ln,y+dy*ln,h)]; F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    me=bpy.data.meshes.new('tuft'); me.from_pydata(V,[],F); me.materials.append(straw); return me
TUFT=[tuft(i) for i in range(4)]
bxs('pot',[((-.28,-.28,0),(.28,.28,.5))],white,pbush,.03); o=bpy.data.objects.new('b',BUSH[2]); o.matrix_world=T((0,0,.42))@Matrix.Scale(.5,4); pbush.objects.link(o)
bxs('pot',[((-.26,-.26,0),(.26,.26,.45))],bronze,ppalm,.03); o=bpy.data.objects.new('b',COC[0]); o.matrix_world=T((0,0,.3))@Matrix.Scale(.26,4); ppalm.objects.link(o)
def put(me,x,y,z=0.,r=0.,s=1.,col=None): o=bpy.data.objects.new('i',me); o.matrix_world=T((x,y,z))@Matrix.Rotation(r,4,'Z')@Matrix.Scale(s,4); (col or site).objects.link(o); return o
LD={}
def plight(x,y,z,pw,c=(1,.72,.45),col=None):
    if (pw,c) not in LD: l=bpy.data.lights.new('p','POINT'); l.energy=pw; l.color=c; l.shadow_soft_size=.12; LD[(pw,c)]=l
    o=bpy.data.objects.new('p',LD[(pw,c)]); o.location=(x,y,z); (col or site).objects.link(o)
DP=[];DC=[];DR=[]   # small glowing points: lamps, car lights, far windows
def dot(x,y,z,c,r=.14): DP.append((x,y,z)); DC.append(c); DR.append(r)

# ---------- the upper bridge: two floors of sky club, the bridge residence above them, and the pool deck on the roof ----------
YB=CY-BW-.4; XB0,XB1=-8.,12.; PL=13.2; ox=XB1-9.6; oy=XB0+5.6;   # the bridge's inner half length and its two edges; half the length of the pool; how far things on each side have moved from the first, smaller bridge
zt=ZP+(FB+3)*PIT; timber=simple('timber',(.30,.19,.11),.55,nscale=5,namt=.2); L=[]; bm=bmesh.new(); mu=bmesh.new(); rl=bmesh.new()
def rail(x,y0,y1,z):   # short glass rail on top of a white ribbon
    for y in np.arange(y0,y1-.2,1.5): t1=random.gauss(0,.003); rl.faces.new([rl.verts.new(v) for v in ((x,y+.02,z+.45),(x,min(y+1.5,y1)-.02,z+.45),(x+t1,min(y+1.5,y1)-.02,z+1.15),(x+t1,y+.02,z+1.15))])
for f in range(FB,FB+4):
    z=ZP+f*PIT; L+=[((XB0,-YB,z-.36),(XB1,YB,z-.03)),((XB0,-YB,z-.36),(XB0+.2,YB,z+.45))]; rail(XB0+.1,-YB,YB,z)
    if f<FB+3: L+=[((XB1-.2,-YB,z-.36),(XB1,YB,z+.45))]; rail(XB1-.1,-YB,YB,z)
    else:
        for y0,y1 in ((-YB,-PL),(PL,YB)): L+=[((XB1-.2,y0,z-.36),(XB1,y1,z+.45))]; rail(XB1-.1,y0,y1,z)
    if f==FB+3: break
    for xg,sd_ in ((XB1-1.3,1),(XB0+1.3,-1)):   # window walls and rooms on both faces
        for y0 in np.arange(-YB+.15,YB-.2,1.72):
            t1=random.gauss(0,.004); bm.faces.new([bm.verts.new((xg+d*sd_,y,z+zz)) for y,zz,d in ((y0,.05,-t1),(y0+1.72,.05,t1),(y0+1.72,3.04,t1),(y0,3.04,-t1))]); bmesh.ops.create_cube(mu,size=1,matrix=T((xg,y0,z+1.54))@Matrix.Diagonal((.08,.035,3.,1)))
    for yc in (-11.25,-3.75,3.75,11.25) if f<FB+2 else ():   # the top floor of the link is one home, built in residence.py
        for M in (Matrix(((0,1,0,XB1-1.3),(-1,0,0,yc),(0,0,1,z),(0,0,0,1))),Matrix(((0,-1,0,XB0+1.3),(1,0,0,yc),(0,0,1,z),(0,0,0,1)))):
            for x in (pick(FS),pick(LS),pick(CS)):
                if x: inst(x,M,home)
bxs('br_slab',L,white,home,.05); o=obj('br_glass',bm,wglass,home); o.visible_shadow=False; obj('br_mull',mu,bronze,home); o=obj('br_rail',rl,bglass,home); o.visible_shadow=False
bxs('br_walls',[((1.9,-YB,ZP+f*PIT),(2.1,YB,ZP+f*PIT+CH)) for f in range(FB,FB+2)]+[((XB0+1.3,y-.06,ZP+f*PIT),(XB1-1.3,y+.06,ZP+f*PIT+CH)) for f in range(FB,FB+2) for y in (-7.5,0.,7.5)],plaster,home)
bxs('br_floor',[((XB0+1.3,-YB,ZP+f*PIT-.03),(XB1-1.3,YB,ZP+f*PIT)) for f in range(FB,FB+3)],ifloor,home); bxs('br_head',[((xg-.05,-YB,ZP+f*PIT+3.04),(xg+.05,YB,ZP+f*PIT+CH)) for f in range(FB,FB+3) for xg in (XB1-1.3,XB0+1.3)],white,home)
bm=bmesh.new()
for x in np.arange(XB0+1.6,XB1-1,2.9):
    for y in np.arange(-YB+2,YB-1,2.9): bmesh.ops.create_circle(bm,cap_ends=True,segments=8,radius=.06,matrix=T((x,y,ZP+FB*PIT-.365))@Matrix.Rotation(math.pi,4,'X'))
obj('br_down',bm,down,home)
# the pool floor: a lap pool that hangs two metres out over the ocean side behind a glass wall, a raised sun deck, a bar, palms, people
bxs('deck_pave',[((XB0+.2,-YB,zt-.03),(XB1-.2,YB,zt))],deckm,home)
bxs('pool_wall',[((4.5+ox,-PL,zt),(4.8+ox,PL,zt+1.05)),((4.5+ox,-PL,zt),(11.6+ox,-PL+.3,zt+1.05)),((4.5+ox,PL-.3,zt),(11.6+ox,PL,zt+1.05)),((9.5+ox,-PL,zt-.6),(11.6+ox,-PL+.3,zt)),((9.5+ox,PL-.3,zt-.6),(11.6+ox,PL,zt)),((9.4+ox,-PL,zt-.6),(9.6+ox,PL,zt-.2)),((11.36+ox,-PL,zt-.6),(11.6+ox,PL,zt-.22))],white,home,.03)
o=bxs('pool_glass',[((11.4+ox,-PL+.3,zt-.22),(11.6+ox,PL-.3,zt+1.1)),((9.6+ox,-PL+.3,zt-.22),(11.4+ox,PL-.3,zt-.02))],skyglass,home); o.visible_shadow=False; bxs('pool_water',[((4.8+ox,-PL+.3,zt-.02),(11.4+ox,PL-.3,zt+.98))],skyp,home)
bxs('pool_leds',[((x+ox,y,zt+.02),(x+ox+.12,y+.12,zt+.08)) for x in (5.,11.2) for y in np.arange(-PL+1.2,PL-.7,1.6)],simple('led',(1,1,1),.5,em=(.75,1.,.97),es=60),home)
YL=np.arange(-PL+1.,PL-1.2,2.55); bxs('sun_deck',[((1.5+ox,-PL,zt),(4.5+ox,PL,zt+.55)),((.9+ox,-PL,zt),(1.5+ox,PL,zt+.28))],timber,home); bxs('beds',[((1.9+ox,y,zt+.55),(3.9+ox,y+.72,zt+.83)) for y in YL]+[((1.9+ox,y,zt+.83),(2.5+ox,y+.72,zt+1.05)) for y in YL],linw,home,.05)
bm=bmesh.new()
for y in YL[0::2]: bmesh.ops.create_cone(bm,cap_ends=False,segments=8,radius1=1.45,radius2=.04,depth=.45,matrix=T((3.+ox,y+1.6,zt+3.05))); bmesh.ops.create_cube(bm,size=1,matrix=T((3.+ox,y+1.6,zt+1.7))@Matrix.Diagonal((.05,.05,2.3,1)))
obj('umbrellas',bm,linw,home)
bxs('bar_roof',[((-4.9+oy,-5.6,zt+2.9),(-.4+oy,5.6,zt+3.08))]+[((x+oy,y,zt),(x+oy+.14,y+.14,zt+2.9)) for x in (-4.7,-.74) for y in (-5.4,5.26)],white,home); bxs('bar',[((-4.4+oy,-4.2,zt),(-3.6+oy,4.2,zt+1.1))],walnut,home,.02); bxs('bar_glow',[((-4.86+oy,-4.2,zt+1.3),(-4.8+oy,4.2,zt+2.5))],lampm,home)
bxs('stools',[((-3.2+oy,y,zt),(-2.85+oy,y+.35,zt+.75)) for y in np.arange(-3.8,4,1.05)],darkm,home,.03); area(home,(-2.6+oy,0,zt+2.85),3.,260,W)
PLT=[(-4.6+oy,s_*y) for s_ in (-1,1) for y in (8.6,14.8)]+[(.2,s_*14.9) for s_ in (-1,1)]+[(8.4+ox,s_*14.9) for s_ in (-1,1)]+[(-.6,s_*5.6) for s_ in (-1,1)]; bxs('planters',[((x-.55,y-.55,zt),(x+.55,y+.55,zt+.6)) for x,y in PLT],white,home,.03)
for x,y in PLT: put(random.choice(COC),x,y,zt+.5,random.random()*6,.5,home); plight(x+.5,y,zt+.9,22)
for x,y,rz in ((-4.6,-11.4,1.57),(-4.6,11.4,-1.57),(-3.2,-13.8,0),(-3.2,13.2,3.14),(-.6,-2.2,1.57),(-.6,3.2,1.57),(-.6,9.6,1.57),(-.6,-9.4,1.57)): inst(seat,T((x,y,zt))@Matrix.Rotation(rz,4,'Z'),home)   # seats round the edges and down the middle, between the bar and the sun deck
skin=[simple(f'skin{i}',c,.6) for i,c in enumerate(((.55,.38,.28),(.36,.24,.17),(.62,.46,.36)))]; cloth=[simple(f'cloth{i}',c,.85) for i,c in enumerate(((.8,.78,.74),(.07,.09,.15),(.55,.2,.14),(.2,.3,.28),(.7,.6,.45),(.05,.05,.05)))]
def person(sd):   # a simple figure, for scale: read as a silhouette, never seen close
    r=random.Random(sd); bm=bmesh.new()
    def bx(p,q_,mi):
        v=bmesh.ops.create_cube(bm,size=1,matrix=T(((p[0]+q_[0])/2,(p[1]+q_[1])/2,(p[2]+q_[2])/2))@Matrix.Diagonal((q_[0]-p[0],q_[1]-p[1],q_[2]-p[2],1)))['verts']
        for f in set(f for vv in v for f in vv.link_faces): f.material_index=mi
    bx((-.15,-.08,0),(-.02,.08,.86),1); bx((.02,-.08,0),(.15,.08,.86),1); bx((-.19,-.11,.84),(.19,.11,1.43),2); bx((-.28,-.06,.84),(-.2,.06,1.41),0); bx((.2,-.06,.84),(.28,.06,1.41),0); bx((-.05,-.05,1.42),(.05,.05,1.5),0)
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.035,segments=2,affect='EDGES'); n0=len(bm.faces); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=.105,matrix=T((0,0,1.6))@Matrix.Diagonal((1,1,1.15,1))); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index=0
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new('person'); bm.to_mesh(me); bm.free(); me.materials.append(r.choice(skin)); me.materials.append(r.choice(cloth)); me.materials.append(r.choice(cloth)); return me
PEO=[bpy.data.meshes.new('nobody') for i in range(10)] if not os.environ.get('PEOPLE') else [person(i) for i in range(10)]   # no people: from this far they look like toys (PEOPLE=1 puts them in). Their places stay empty, so that everything set out after them stays where it was
for x,y in ((-5.,-2.6),(-4.8,.3),(-5.1,3.1),(-3.8,-.6),(-2.2,1.4),(1.6,-6.5),(.8,-7.1),(-6.3,9.6),(-5.7,10.3),(11.,14.),(10.6,-14.2),(4.4,-14.4),(1.4,8.),(-1.8,-12.)): put(random.choice(PEO),x,y,zt,random.random()*6,random.uniform(.94,1.03),home)
for y in (YL[1],YL[4],YL[7]): o=put(random.choice(PEO),0,0,0,0,1,home); o.matrix_world=T((2.1+ox,y+.36,zt+.95))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(-math.pi/2,4,'X')   # lying on the sun beds
for y in (YL[2]+1.2,YL[6]+1.2): put(random.choice(PEO),3.4+ox,y,zt+.55,random.random()*6,1,home)
tick('sky club')

# ---------- the lower link: a two-floor glass gym, four floors above the pool deck ----------
XG0,XG1=-6.,10.5; gglass=glassmat('gglass',(.93,.97,.96),1.45,.04); rubber=simple('rubber',(.06,.06,.065),.6); ledw=simple('led_w',(1,1,1),.5,em=(1.,.93,.82),es=20); NW=(1.,.90,.78)
L=[]; bm=bmesh.new(); mu=bmesh.new(); rl=bmesh.new(); eq=[]; scr=[]; strips=[]
for f in range(FG,FG+3):
    z=ZP+f*PIT; L.append(((XG0,-YB,z-.36),(XG1,YB,z-.03)))
    if f==FG+2:
        for x0 in (XG0,XG1-.2): L.append(((x0,-YB,z-.36),(x0+.2,YB,z+.45)))
        rail(XG0+.1,-YB,YB,z); rail(XG1-.1,-YB,YB,z); break
    for xg,sd_ in ((XG1-.12,1),(XG0+.12,-1)):   # clear glass from floor to ceiling on both faces: you see straight through
        for y0 in np.arange(-YB+.2,YB-.3,2.35):
            t1=random.gauss(0,.003); bm.faces.new([bm.verts.new((xg+d*sd_,y,z+zz)) for y,zz,d in ((y0,0.,-t1),(y0+2.35,0.,t1),(y0+2.35,CH,t1),(y0,CH,-t1))]); bmesh.ops.create_cube(mu,size=1,matrix=T((xg,y0,z+CH/2))@Matrix.Diagonal((.1,.04,CH,1)))
    strips+=[((x,-YB+1.2,z+CH-.06),(x+.1,YB-1.2,z+CH-.02)) for x in np.arange(XG0+1.5,XG1-1,2.4)]
    for y in (-9,0,9): area(home,(2.2,y,z+CH-.1),5.,800,NW)
z=ZP+FG*PIT; z2=z+PIT; zr=z2+PIT
for y in np.arange(-14.4,14.3,1.55):   # treadmills facing the ocean
    eq+=[((7.6,y,z),(9.5,y+.8,z+.2)),((9.35,y+.04,z+.2),(9.45,y+.12,z+1.3)),((9.35,y+.68,z+.2),(9.45,y+.76,z+1.3)),((9.25,y+.04,z+1.2),(9.5,y+.76,z+1.32))]; scr.append(((9.24,y+.22,z+1.32),(9.27,y+.58,z+1.55)))
    if random.random()<.45: put(random.choice(PEO),8.4,y+.4,z+.2,-1.57,1,home)
for y in np.arange(-14.3,14.3,1.3):   # bikes on the bay side
    eq+=[((-5.1,y,z),(-4.,y+.12,z+.5)),((-4.8,y-.1,z+.5),(-4.6,y+.22,z+.95)),((-4.2,y-.15,z+.5),(-4.1,y+.27,z+1.15))]
    if random.random()<.3: put(random.choice(PEO),-4.65,y+.06,z+.35,1.57,.95,home)
for y in np.arange(-13.6,-1,2.6): eq+=[((1.2,y,z2),(1.3,y+.1,z2+2.3)),((1.2,y+1.5,z2),(1.3,y+1.6,z2+2.3)),((1.2,y,z2+2.2),(1.3,y+1.6,z2+2.3)),((1.6,y+.5,z2),(2.9,y+.95,z2+.45)),((1.1,y-.3,z2+1.3),(1.4,y+1.9,z2+1.36))]   # racks and benches
eq+=[((-5.3,y,z2),(-4.8,y+.5,z2+.9)) for y in np.arange(-13.6,-1,.9)]+[((8.5,y,z2),(9.6,y+2.2,z2+.7)) for y in np.arange(-13.6,-2,3.)]
for y in np.arange(-14,14.4,4.): eq+=[((1.2,y,z),(1.35,y+2.4,z+2.2)),((3.,y+.3,z),(4.4,y+1.,z+.5)),((3.1,y+.4,z+.5),(3.3,y+.9,z+1.5))]   # weight machines down the middle of the lower floor
bxs('gym_slab',L,white,home,.04); o=obj('gym_glass',bm,gglass,home); o.visible_shadow=False; obj('gym_mull',mu,steel,home); o=obj('gym_rail',rl,bglass,home); o.visible_shadow=False
bxs('gym_floor',[((XG0+.15,-YB,zz-.03),(XG1-.15,YB,zz+.004)) for zz in (z,z2)],rubber,home); bxs('gym_strips',strips,ledw,home); bxs('gym_kit',eq,darkm,home,.015); bxs('gym_screens',scr,simple('screen',(0,0,0),.3,em=(.5,.7,1.),es=4),home)
bxs('gym_mats',[((x,y,z2),(x+.65,y+1.8,z2+.015)) for x in np.arange(-4.,9,1.4) for y in (3.,6.,9.,12.)],simple('mat',(.25,.45,.5),.8),home)   # the yoga end
for x,y in ((0,4),(2,7.5),(4.5,4.5),(5.5,9),(3,-5),(0,-8),(4.5,-3.5)): put(random.choice(PEO),x,y,z2+.01,random.random()*6,1,home)
bxs('gym_lawn',[((XG0+.9,-YB+1.5,zr-.03),(XG1-.9,YB-1.5,zr+.03))],lawnm,home); bxs('gym_roof_hedge',[((XG0+.3,-YB+1,zr),(XG0+.8,YB-1,zr+.7)),((XG1-.8,-YB+1,zr),(XG1-.3,YB-1,zr+.7))],leaf,home)   # its roof: a lawn terrace
for x_,y in ((-1.5,-10),(4,-6),(-1.5,-1),(4,4),(-1.5,10)): inst(seat,T((x_,y,zr+.03)),home)
bm=bmesh.new()
for x in np.arange(XG0+1.5,XG1-1,2.5):
    for y in np.arange(-YB+2,YB-1,2.9): bmesh.ops.create_circle(bm,cap_ends=True,segments=8,radius=.06,matrix=T((x,y,z-.365))@Matrix.Rotation(math.pi,4,'X'))
obj('gym_down',bm,down,home)
tick('gym')

# ---------- the podium and its pool deck ----------
def rrect(x0,x1,y0,y1,r,n=10): return np.array([(cx+r*math.cos(math.pi/2*(k+j/n)),cy+r*math.sin(math.pi/2*(k+j/n))) for k,(cx,cy) in enumerate(((x1-r,y1-r),(x0+r,y1-r),(x0+r,y0+r),(x1-r,y0+r))) for j in range(n+1)])
PD=rrect(-44,52.5,-68,68,9); ZD=ZP-.04; STY=54.   # STY: where the two stairs go down to the beach, at the ends of the deck
LBX0,LBX1,LBY=-43.4,-27.5,15.   # the lobby: a glass hall on the road side that rises through a notch in the deck. Built in lobby.py
i_=max(i for i,p_ in enumerate(PD) if p_[0]<-43.9 and p_[1]>0)+1; PD=np.array(list(PD[:i_])+[(-44.,LBY),(LBX1,LBY),(LBX1,-LBY),(-44.,-LBY)]+list(PD[i_:]))
bxs('podium',[((-27.,y0,0),(46.5,y1,ZD-.5)) for y0,y1 in ((-66,-37),(-30.5,30.5),(37,66))]+[((-20.,s_*33.75-3.25,0),(46.5,s_*33.75+3.25,ZD-.5)) for s_ in (-1,1)]+[((-36.,min(s_*a_,s_*b_),0),(-27.,max(s_*a_,s_*b_),ZD-.5)) for s_ in (-1,1) for a_,b_ in ((17,30.5),(37,66))],trav,home)   # solid, but for the lobby, the galleries along the road and the two passages to the lifts
def plate(n,z,m,up=True):   # one face of the deck, with the lobby's notch
    bm=bmesh.new(); ed=[]
    v=[bm.verts.new((p_[0],p_[1],z)) for p_ in PD]; ed+=[bm.edges.new((v[i],v[(i+1)%len(v)])) for i in range(len(v))]
    bmesh.ops.triangle_fill(bm,use_beauty=True,edges=ed); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if (sum(f.normal.z for f in bm.faces)>0)!=up: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    return obj(n,bm,m,home)
plate('pod_paving',ZD,deckm); plate('pod_soffit',ZD-.5,white,False); loft('pod_edge',[(PD,ZD-.5),(PD,ZD)],white,home,smooth=False)
bxs('pod_cols',[((44.9+DX0,y-.3,0),(45.5+DX0,y+.3,ZD-.5)) for y in np.arange(-58.9,59,6.2) if abs(abs(y)-STY)>7],trav,home)
vglow,q=new('vglow'); oi=q.n('ShaderNodeObjectInfo'); ge=q.n('ShaderNodeNewGeometry'); t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.35; q.L.new(ge.outputs['Position'],t.inputs['Vector'])
on=q.m('GREATER_THAN',q.m('ADD',q.m('MULTIPLY',oi.outputs['Random'],.6),q.m('MULTIPLY',t.outputs[0],.8)),.55); finish(vglow,pbr(q,(.02,.022,.025,1),.05,0,(1,.62,.32,1),q.m('MULTIPLY',on,q.m('MULTIPLY_ADD',t.outputs[0],1.1,.25))),HZ)
lobby=simple('lobby',(.02,.02,.02),.05,em=(1,.66,.38),es=.9); bm=bmesh.new()
for y0 in np.arange(-58.9,53,6.2):
    if abs(y0+3.1)<45: bm.faces.new([bm.verts.new(v) for v in ((46.53,y0+.12,.3),(46.53,y0+6.08,.3),(46.53,y0+6.08,4.5),(46.53,y0+.12,4.5))])
obj('podglow',bm,lobby,home); bxs('steps',[((52+i*.5,s_*STY-5,0),(52.5+i*.5,s_*STY+5,ZD-(i+1)*.45)) for i in range(11) for s_ in (-1,1)],trav,home)
# one pool: a half-moon along the ocean edge of the deck; its straight side is an infinity edge over the beach
ysp=np.linspace(-40,40,81); xin=51.3-(4.6+9.4*np.clip(np.cos(np.pi*ysp/80),0,1)**1.4); PO=np.array([(51.3,y) for y in ysp]+[(x,y) for x,y in zip(xin[::-1],ysp[::-1])])
loft('pool_rim',[(off(PO,.45),ZD+.03)],white,home,cap1=True); loft('pool',[(PO,ZD+.06)],pool,home,cap1=True)
o=loft('isle_rim',[(oval(2.7,2.7,2.,24),0.),(oval(2.7,2.7,2.,24),.16)],white,home,cap1=True,smooth=False); o.location=(45.6,0,ZD+.02); o=loft('isle',[(oval(2.4,2.4,2.,24),0.)],lawnm,home,cap1=True); o.location=(45.6,0,ZD+.2)
for t_ in (0,2.1,4.2): put(random.choice(COC),45.6+1.1*math.cos(t_),1.1*math.sin(t_),ZD+.18,random.random()*6,.7,home); plight(45.6+1.9*math.cos(t_+1),1.9*math.sin(t_+1),ZD+.5,35)
k=len(ysp); me=bpy.data.meshes.new('sun_deck'); me.from_pydata([(x-.45,y,ZD+.035) for x,y in zip(xin,ysp)]+[(x-5.6,y,ZD+.035) for x,y in zip(xin,ysp)],[],[(i,i+1,k+i+1,k+i) for i in range(k-1)]); me.materials.append(timber); home.objects.link(bpy.data.objects.new('sun_deck',me))
bxs('loungers',[((x-3.7,y-.36,ZD+.04),(x-1.6,y+.36,ZD+.34)) for x,y in zip(xin[4:77:3],ysp[4:77:3]) if abs(y)>2.5],linw,home,.04); bm=bmesh.new()
for x,y in zip(xin[5:77:6],ysp[5:77:6]): bmesh.ops.create_cone(bm,cap_ends=False,segments=8,radius1=1.4,radius2=.04,depth=.45,matrix=T((x-2.7,y+.5,ZD+2.55))); bmesh.ops.create_cube(bm,size=1,matrix=T((x-2.7,y+.5,ZD+1.2))@Matrix.Diagonal((.05,.05,2.3,1)))
obj('umbrellas_p',bm,linw,home); cab=[]
for yc in (-31.,-22.5,-13.,13.,22.5,31.):
    xc=float(np.interp(yc,ysp,xin))-10.2; cab+=[((xc,yc-1.6,ZD+2.5),(xc+3.2,yc+1.6,ZD+2.62)),((xc+.5,yc-1.,ZD),(xc+2.7,yc+1.,ZD+.42))]+[((xc+a_,yc+b_,ZD),(xc+a_+.1,yc+b_+.1,ZD+2.5)) for a_ in (0,3.1) for b_ in (-1.6,1.5)]
bxs('cabanas',cab,linw,home)
bxs('pool_bar',[((35,44.5,ZD+2.8),(42.5,50.5,ZD+3.))]+[((x,y,ZD),(x+.15,y+.15,ZD+2.8)) for x in (35.2,42.15) for y in (44.7,50.15)],white,home); bxs('pool_bar_c',[((36.5,48.6,ZD),(41,49.4,ZD+1.1))],walnut,home,.02); bxs('pool_bar_g',[((36.5,50.3,ZD+1.3),(41,50.36,ZD+2.4))],lampm,home); area(home,(38.7,47.5,ZD+2.75),3.,200,W)
# the court between the towers: a lawn walk under the two links, lined with royal palms
bxs('pod_lawn',[((-20,-4.4,ZD),(30,4.4,ZD+.04))]+[((-41,min(s_*18,s_*62),ZD),(-31,max(s_*18,s_*62),ZD+.04)) for s_ in (-1,1)]+[((-18,min(s_*54.5,s_*63),ZD),(26,max(s_*54.5,s_*63),ZD+.04)) for s_ in (-1,1)],lawnm,home)
bxs('pod_hedge',[((50.4,min(s_*42.5,s_*47.5),ZD),(51.4,max(s_*42.5,s_*47.5),ZD+.9)) for s_ in (-1,1)]+[((-20,min(s_*53.2,s_*54.3),ZD),(28,max(s_*53.2,s_*54.3),ZD+1.1)) for s_ in (-1,1)]+[((-20,min(s_*4.5,s_*5.1),ZD),(30,max(s_*4.5,s_*5.1),ZD+.5)) for s_ in (-1,1)],leaf,home)
for x in np.arange(-18,31,6.4):
    for s_ in (-1,1): put(random.choice(ROY),x,s_*8.2,ZD,random.random()*6,.8,home); plight(x+.7,s_*8.2,ZD+.4,45)
for x,y,rz in ((4,-10.6,0),(16,-10.6,0),(4,10.6,3.14),(16,10.6,3.14)): inst(seat,T((x,y,ZD))@Matrix.Rotation(rz,4,'Z'),home)
for y in np.arange(-63,64,7.):   # the garden between the podium and the dune
    if abs(abs(y)-STY)>6: put(random.choice(PAL),54.6+random.uniform(-.6,.6),y,0,random.random()*6,random.uniform(.8,1.),home); plight(55.4,y,.4,40)
for _ in range(34):
    x,y=random.choice([random.uniform(-17,25),random.uniform(-40,-32)]),random.choice([-1,1])*random.uniform(55.5,62.5); put(random.choice(PAL),x,y,ZD,random.random()*6,random.uniform(.7,.9),home); (random.random()<.5 and plight(x+.7,y,ZD+.4,40))
for y in (20,27,41,48): [(put(random.choice(ROY),-36,s_*y,ZD,random.random()*6,.75,home),plight(-35.2,s_*y,ZD+.4,45)) for s_ in (-1,1)]
for x,y in ((44,46),(47.5,44.5),(43,-45.5),(46.5,-44.5),(33,43),(33,-43),(30.5,9.5),(30.5,-9.5)): put(random.choice(COC),x,y,ZD,random.random()*6,.8,home); plight(x+.8,y,ZD+.4,40)
for x,y in ((36,3),(35.2,4.1),(37,-15),(33.5,-22),(34,-23),(39,25),(38,46.5),(39.2,47.2),(40.4,46.8),(24,1.5),(12,-1),(11.2,-.2),(28,-8),(41.5,35),(32,12.5),(-10,1)): put(random.choice(PEO),x,y,ZD+.04,random.random()*6,random.uniform(.94,1.03),home)
tick('podium')

# ---------- the ground: beach, lawns, roads ----------
def shift(y): return DX0+6*np.sin(y/170)+3*np.sin(y/61+1)
XW=62+2/.03   # where the sand meets the water
def island(x,y): return np.maximum(1-((x+820)/170)**2-((y-350)/420)**2,1-((x+1150)/210)**2-((y+750)/520)**2)
def gz(x,y):
    xs=x-shift(y); z=np.where(xs>62,-(xs-62)*.03,0.); zw=np.maximum(np.maximum(np.clip((x+430)*.25,-4,0),np.clip((-2700-x)*.25,-4,0)),np.clip(-4+island(x,y)*30,-4,0)); return np.where(x<-420,zw,z)
gm,q=new('ground'); ge=q.n('ShaderNodeNewGeometry'); se=q.n('ShaderNodeSeparateXYZ'); q.L.new(ge.outputs['Position'],se.inputs[0]); X,Y=se.outputs[0],se.outputs[1]
def noise(q,sc,det=3,rough=.5,dist=0.): t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; t.inputs['Roughness'].default_value=rough; t.inputs['Distortion'].default_value=dist; q.L.new(ge.outputs['Position'],t.inputs['Vector']); return t.outputs[0]
def shore(q,X,Y): return q.m('SUBTRACT',q.m('SUBTRACT',X,q.m('ADD',q.m('MULTIPLY',q.m('SINE',q.m('DIVIDE',Y,170.)),6.),q.m('MULTIPLY',q.m('SINE',q.m('ADD',q.m('DIVIDE',Y,61.),1.)),3.))),XW+DX0)
s_=shore(q,X,Y); gq,gs_=q,s_; n1=noise(q,.06,6); n2=noise(q,2.4,5); n3=noise(q,.5,3)
lawn=q.mix(n1,(.030,.062,.018,1),(.058,.105,.030,1)); yard=q.mix(n1,(.03,.05,.02,1),(.075,.09,.05,1)); sand=q.mix(n2,(.50,.43,.33,1),(.64,.56,.44,1)); sand=q.mix(q.m('MULTIPLY',sstep(q,n3,.45,.7),.35),sand,(.40,.34,.26,1))
wet=sstep(q,q.m('ADD',s_,q.m('MULTIPLY',n3,5.)),-7.,-1.); sand=q.mix(q.m('MULTIPLY',wet,.55),sand,(.20,.17,.14,1))
d52=q.m('ABSOLUTE',q.m('ADD',X,52.)); road=q.m('LESS_THAN',d52,7.); walk=q.m('LESS_THAN',d52,10.5); west=q.m('LESS_THAN',X,-63.)
dsx=q.m('PINGPONG',q.m('ADD',X,200.),70.); dsy=q.m('PINGPONG',Y,120.); street=q.m('MULTIPLY',q.m('MAXIMUM',q.m('LESS_THAN',dsx,4.5),q.m('LESS_THAN',dsy,4.5)),q.m('MULTIPLY',west,q.m('GREATER_THAN',X,-425.)))
paint=q.m('MULTIPLY',q.m('LESS_THAN',d52,.1),q.m('GREATER_THAN',q.m('PINGPONG',Y,3.),1.5)); asph=q.mix(paint,q.mix(n2,(.028,.028,.032,1),(.05,.05,.054,1)),(.42,.40,.34,1))
c=q.mix(west,lawn,yard); c=q.mix(street,c,asph); c=q.mix(walk,c,(.30,.29,.27,1)); c=q.mix(road,c,asph); beach=q.m('GREATER_THAN',s_,44.-XW); c=q.mix(beach,c,sand)
pl=q.m('MULTIPLY',street,q.m('ADD',q.m('EXPONENT',q.m('DIVIDE',q.m('ADD',q.m('MULTIPLY',dsx,dsx),q.m('POWER',q.m('PINGPONG',Y,20.),2.)),-60.)),q.m('EXPONENT',q.m('DIVIDE',q.m('ADD',q.m('MULTIPLY',dsy,dsy),q.m('POWER',q.m('PINGPONG',X,20.),2.)),-60.))))
bu=q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.08; q.L.new(q.m('MULTIPLY',n2,beach),bu.inputs['Height'])
finish(gm,pbr(q,c,q.m('MULTIPLY_ADD',q.m('MULTIPLY',wet,beach),-.62,.85),0,q.mix(1.,c,(1,.58,.26,1),'MULTIPLY'),q.m('MULTIPLY',pl,2.6),bu.outputs[0]),HZ)
xs_=np.unique(np.r_[np.linspace(-7000,-2800,20),np.linspace(-2800,-400,150),np.linspace(-400,40,40),np.linspace(40,420,96),np.linspace(420,470,2)]); ys_=np.unique(np.r_[np.linspace(-7000,-1500,24),np.linspace(-1500,1500,301),np.linspace(1500,7000,24)])
Xg,Yg=np.meshgrid(xs_,ys_,indexing='ij'); I=np.arange(Xg.size).reshape(Xg.shape); me=bpy.data.meshes.new('ground')
me.from_pydata(np.c_[Xg.ravel(),Yg.ravel(),gz(Xg,Yg).ravel()].tolist(),[],np.c_[I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel()].tolist()); me.materials.append(gm); site.objects.link(bpy.data.objects.new('ground',me))
# the sea: swell lines parallel to the shore, turquoise shallows, foam where the waves break
sea,q=new('sea'); ge=q.n('ShaderNodeNewGeometry'); se=q.n('ShaderNodeSeparateXYZ'); q.L.new(ge.outputs['Position'],se.inputs[0]); X,Y=se.outputs[0],se.outputs[1]; s_=shore(q,X,Y); east=q.m('GREATER_THAN',X,0.)
n1=noise(q,.012,2); n2=noise(q,.05,3); n3=noise(q,.9,4,.6); n4=noise(q,.25,3)
sw=q.m('SINE',q.m('MULTIPLY',q.m('ADD',s_,q.m('MULTIPLY',n1,60.)),2*math.pi/26.)); sw2=q.m('SINE',q.m('MULTIPLY',q.m('ADD',q.m('ADD',s_,q.m('MULTIPLY',Y,.35)),q.m('MULTIPLY',n2,25.)),2*math.pi/9.))
bu=q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.6; q.L.new(q.m('ADD',q.m('ADD',q.m('MULTIPLY',sw,.5),q.m('MULTIPLY',sw2,.22)),q.m('ADD',q.m('MULTIPLY',n3,.35),q.m('MULTIPLY',n4,.5))),bu.inputs['Height'])
shal=q.m('MULTIPLY',east,q.m('EXPONENT',q.m('DIVIDE',q.m('MAXIMUM',s_,0.),-40.))); wcol=q.mix(shal,(.010,.035,.055,1),(.04,.30,.29,1)); wob=q.m('MULTIPLY',q.m('SUBTRACT',n2,.5),10.)
def band(c0,wd): d=q.m('DIVIDE',q.m('SUBTRACT',q.m('ADD',s_,wob),c0),wd); return q.m('EXPONENT',q.m('MULTIPLY',q.m('MULTIPLY',d,d),-1.))
f1=q.m('MULTIPLY',q.m('SUBTRACT',1.,sstep(q,q.m('ADD',s_,q.m('MULTIPLY',q.m('SUBTRACT',n4,.5),3.)),.5,3.5)),q.m('MULTIPLY_ADD',sstep(q,n3,.42,.6),.45,.55))
f2=q.m('MULTIPLY',band(16.,3.4),sstep(q,n3,.30,.46)); f2b=q.m('MULTIPLY',q.m('MULTIPLY',q.m('SUBTRACT',1.,sstep(q,s_,4.,19.)),sstep(q,n3,.55,.7)),.7); f3=q.m('MULTIPLY',q.m('MULTIPLY',band(42.,4.),sstep(q,n2,.46,.58)),sstep(q,n3,.45,.6))
# The waves that break on the beach are not in the pictures: the site draws them moving, over a sea without foam (src/sea.js). FOAM=1 puts still ones back, for a picture used on its own.
foam=q.m('MULTIPLY',east if os.environ.get('FOAM') else 0.,q.m('MINIMUM',q.m('MAXIMUM',q.m('MAXIMUM',f1,f2),q.m('MAXIMUM',f2b,f3)),1.)); mx=q.n('ShaderNodeMixShader'); q.L.new(foam,mx.inputs[0]); q.L.new(pbr(q,wcol,.11,nrm=bu.outputs[0]),mx.inputs[1]); q.L.new(pbr(q,(.80,.82,.82,1),.7),mx.inputs[2]); finish(sea,mx.outputs[0],9000.)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=40000,matrix=T((0,0,SEA))); obj('sea',bm,sea,site)
tick('ground')

# ---------- villas ----------
VW=[simple('v_white',(.74,.72,.68),.6,haze=HZ),simple('v_sand',(.62,.55,.45),.7,haze=HZ),simple('v_grey',(.42,.42,.42),.6,haze=HZ)]; VR=simple('v_roof',(.30,.29,.28),.7,haze=HZ); vwood=simple('v_wood',(.25,.14,.08),.5,haze=HZ,nscale=3); vdeck=simple('v_deck',(.48,.45,.40),.6,haze=HZ)
def villa(sd):
    r=random.Random(sd); c=new_col('villa'); w=r.uniform(15,20); d=r.uniform(11,15); x0=r.uniform(-6,0); ux=x0+r.uniform(-1.5,3.5); uw=w*r.uniform(.6,.85); ud=d*r.uniform(.75,1.05); uy=r.uniform(-1.5,1.5)
    bxs('walls',[((x0,-d/2,0),(x0+w,d/2,3.3)),((ux,uy-ud/2,3.3),(ux+uw,uy+ud/2,6.5))],r.choice(VW),c); bxs('roofs',[((x0-.6,-d/2-.9,3.3),(x0+w+1.8,d/2+.9,3.52)),((ux-.6,uy-ud/2-.9,6.5),(ux+uw+2.,uy+ud/2+.9,6.74))],VR,c)
    bxs('wood',[((x0-3.5,-d/2+1,0),(x0+.05,-d/2+7,3.0))],vwood,c); bm=bmesh.new()
    def gq(p): bm.faces.new([bm.verts.new(v) for v in p])
    e=x0+w+.03; gq([(e,-d/2+.5,.15),(e,d/2-.5,.15),(e,d/2-.5,3.05),(e,-d/2+.5,3.05)]); e=ux+uw+.03; gq([(e,uy-ud/2+.5,3.6),(e,uy+ud/2-.5,3.6),(e,uy+ud/2-.5,6.3),(e,uy-ud/2+.5,6.3)])
    for sg in (-1,1):
        yy=sg*(d/2+.03); gq([(x0+w*.45,yy,.15),(x0+w-.4,yy,.15),(x0+w-.4,yy,3.05),(x0+w*.45,yy,3.05)]); yy=uy+sg*(ud/2+.03); gq([(ux+uw*.3,yy,3.8),(ux+uw-.4,yy,3.8),(ux+uw-.4,yy,6.2),(ux+uw*.3,yy,6.2)])
    obj('glow',bm,vglow,c); px=x0+w+4; pl=r.uniform(9,14); pw_=r.uniform(3.6,5); py=r.uniform(-3,3)
    bxs('deck',[((x0+w,-d/2-1.5,0),(px+pl+2.5,d/2+1.5,.12))],vdeck,c); bxs('pool',[((px,py-pw_/2,.1),(px+pl,py+pw_/2,.15))],poolf,c)
    bxs('drive',[((-37,-2.8,0),(x0-3.4,2.8,.03))],vdeck,c); bxs('beds',[((px+1.5+i*1.3,py+pw_/2+.9,.12),(px+2.2+i*1.3,py+pw_/2+2.9,.42)) for i in range(3)],VW[0],c); bxs('roof_kit',[((ux+1,uy-1,6.74),(ux+2.6,uy+.4,7.5)),((x0+2,-d/2+1.5,3.52),(x0+3.2,-d/2+2.7,4.1))],VR,c)
    for i in range(r.randint(1,2)): o=bpy.data.objects.new('car',r.choice(cars)); o.matrix_world=T((-30+i*6.5,r.uniform(-1.3,1.3),0))@Matrix.Rotation(math.pi/2,4,'Z'); c.objects.link(o)
    bxs('hedge',[((-38,17.6,0),(42,18.6,1.8)),((-38,-18.6,0),(42,-17.6,1.8)),((-38,-18.6,0),(-37,-4,1.8)),((-38,4,0),(-37,18.6,1.8))],leaf2,c)
    for _ in range(r.randint(4,7)): o=bpy.data.objects.new('p',r.choice(PAL)); o.matrix_world=T((r.uniform(-34,40),r.choice([-1,1])*r.uniform(d/2+2.5,16),0))@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Scale(r.uniform(.7,1.),4); c.objects.link(o)
    for _ in range(r.randint(1,3)): o=bpy.data.objects.new('t',r.choice(trees)); o.matrix_world=T((r.uniform(-34,-8),r.choice([-1,1])*r.uniform(8,15),0))@Matrix.Scale(r.uniform(.6,.9),4); c.objects.link(o)
    return c
VIL=[villa(i) for i in range(8)]; rv=random.Random(5); MIRY=Matrix.Diagonal((1,-1,1,1))
def vput(x,y,rot=0.,s=1.): inst(rv.choice(VIL),T((x,y,0))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)@(MIRY if rv.random()<.5 else Matrix.Identity(4)),site)
for k in range(12): vput(2.+shift(-92-38.4*k)*.5,-92-38.4*k)   # the oceanfront row south of the towers
for xr,rot in ((-98,0),(-166,math.pi),(-236,0),(-306,math.pi),(-384,math.pi)):   # the neighbourhood west of the road, down to the bay
    for y in np.arange(-3000,3000,31.):
        if abs((y+120)%240-120)>21: vput(xr,y,rot,.8)
for _ in range(900):   # the two islands in the bay
    x,y=rv.uniform(-1400,-640),rv.uniform(-1300,800)
    if island(x,y)>.2:
        if rv.random()<.25: vput(x,y,rv.choice([0,math.pi/2,math.pi,-math.pi/2]),.8)
        else: put(rv.choice(trees),x,y,0,rv.random()*6,rv.uniform(.7,1.3))
for _ in range(6500):
    x,y=rv.uniform(-425,-66),rv.uniform(-3000,3000)
    if abs((x+200+70)%140-70)>6 and abs((y+120)%240-120)>6: put(rv.choice(trees),x,y,0,rv.random()*6,rv.uniform(.7,1.5))
for k in range(12):
    for _ in range(5): put(rv.choice(trees),rv.uniform(-36,-2),-92-38.4*k+rv.uniform(-16,16),0,rv.random()*6,rv.uniform(.7,1.2))
tick('villas')

# ---------- the park north of the towers ----------
pathm=simple('path',(.50,.47,.42),.7,nscale=2,namt=.08); woodm=simple('boardwalk',(.30,.21,.14),.6,nscale=5,namt=.2); pondm=simple('pond',(.01,.02,.02),.03); PATH=[]
def ribbon(n,pts,w,m,z=.04,lights=13.):
    P_=np.array(pts,float); t=np.gradient(P_,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; k=len(P_); V=[(*p,z) for p in P_+nn*w/2]+[(*p,z) for p in P_-nn*w/2]
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],[(i,i+1,k+i+1,k+i) for i in range(k-1)]); me.materials.append(m); site.objects.link(bpy.data.objects.new(n,me)); PATH.append(P_)
    if lights:
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]
        for u in np.arange(4,d[-1],lights): i=int(np.searchsorted(d,u))-1; p=P_[i]+nn[i]*(w/2+.7); plight(p[0],p[1],.9,26); dot(p[0],p[1],.95,(9,5.4,2.6),.07)
t=np.linspace(0,1,160); ang=2*np.pi*t
ribbon('path_a',np.c_[-36+96*t,200+62*np.sin(2.3*np.pi*t+.4)],2.6,pathm); ribbon('path_b',np.c_[12+30*np.sin(3*np.pi*t+1.2),72+262*t],2.6,pathm); ribbon('path_c',np.c_[10+40*np.cos(ang)+5*np.sin(3*ang),205+95*np.sin(ang)],2.2,pathm)
yy=np.linspace(-1400,1400,560); ribbon('beachwalk',np.c_[52+shift(yy),yy],3.6,pathm,.05,22.); ribbon('boardwalk_s',np.c_[np.linspace(57,76,12),np.full(12,-STY)],3.,woodm,.09,0); ribbon('boardwalk_n',np.c_[np.linspace(57,76,12),np.full(12,STY)],3.,woodm,.09,0)
o=loft('pond',[(oval(13,22,2.,64),0.)],pondm,site,cap1=True); o.location=(-14,150,.03); o=loft('pond_rim',[(oval(14,23,2.,64),0.),(oval(13,22,2.,64),0.)],pathm,site,smooth=False); o.location=(-14,150,.025)
bxs('pavilion',[((16,258,3.2),(30,268,3.45))]+[((x,y,0),(x+.25,y+.25,3.2)) for x in (17,22.9,28.7) for y in (259,266.7)],white,site); plight(23,263,2.9,300)
PP=np.concatenate(PATH)
def free(x,y,r=3.5): return np.min(np.hypot(PP[:,0]-x,PP[:,1]-y))>r and ((x+14)/15)**2+((y-150)/24)**2>1 and not (14<x<32 and 255<y<271)
n=0
while n<52:   # palms stand in groups
    x,y=rv.uniform(-36,38),rv.uniform(76,330)
    if not free(x,y): continue
    n+=1
    for _ in range(rv.randint(2,5)):
        x2,y2=x+rv.uniform(-5,5),y+rv.uniform(-5,5)
        if free(x2,y2,2.5): put(rv.choice(PAL),x2,y2,0,rv.random()*6,rv.uniform(.8,1.1)); (rv.random()<.35 and plight(x2+.8,y2,.4,30))
n=0
while n<70:
    x,y=rv.uniform(-38,40),rv.uniform(74,334)
    if free(x,y,6): put(rv.choice(trees),x,y,0,rv.random()*6,rv.uniform(.8,1.5)); n+=1
for _ in range(260):
    x,y=rv.uniform(-38,42),rv.uniform(72,336)
    if free(x,y,2.2): put(rv.choice(BUSH),x,y,0,rv.random()*6,rv.uniform(.6,1.2))
tick('park')

# ---------- dune, beach, road, and what lies further away ----------
for _ in range(2600):   # sea grape and scrub on the dune
    y=rv.uniform(-1400,1400); x=rv.choice([rv.uniform(44.5,49.5),rv.uniform(55,62.5)])+shift(y)
    if abs(abs(y)-STY)>3.5 and not (abs(y)<70 and x<53.5): put(rv.choice(BUSH),x,y,0,rv.random()*6,rv.uniform(.5,1.25))
for _ in range(3800):   # beach grass on the dune and at the top of the beach
    y=rv.uniform(-1400,1400); x=rv.uniform(44.5,67)+shift(y)
    if abs(abs(y)-STY)>2.5 and abs(x-shift(y)-52)>2.4 and not (abs(y)<70 and x<53.5): put(rv.choice(TUFT),x,y,gz(np.array(x),np.array(y)),rv.random()*6,rv.uniform(.7,1.4))
for y in np.arange(-1400,1400,17.):
    if abs(y)>64 or True: put(rv.choice(COC),50+shift(y)+rv.uniform(-1.5,1.5),y+rv.uniform(-5,5),0,rv.random()*6,rv.uniform(.8,1.1))
bxs('beach_beds',[((x,y,gzv-.0),(x+2.,y+.7,gzv+.3)) for x,gzv in ((90,-.66),(95,-.81)) for y in np.arange(-50,50,3.1)],linw,site,.04)
for y in np.arange(-1600,1600,12.):   # the road behind the towers: palms, lamps, cars
    for x in (-42.5,-61.5):
        if x<-50 or abs(y)>72: put(rv.choice(ROY),x,y+rv.uniform(-2,2),0,rv.random()*6,rv.uniform(.7,.95))
for y in np.arange(-1600,1600,34.):
    dot(-45.,y,8.,(14,8.6,4.4),.2)
    if abs(y)<620: plight(-45.,y,8.,170)
for _ in range(90):
    y=rv.uniform(-1500,1500); sd=rv.choice([-1,1]); x=-52-sd*2.2; put(rv.choice(cars),x,y,0,0 if sd>0 else math.pi)
    for e in (-.65,.65): dot(x+e,y+sd*2.3,.75,(16,14.5,12),.11); dot(x+e,y-sd*2.3,.8,(7,.35,.15),.11)
def condo(nf,w_,d_,cw_):
    b=B(); win=(.04,.96,.07,.92) if cw_ else (.14,.86,.2,.86); z=b.mass(-d_/2,-w_/2,d_/2,w_/2,0,nf,3.3,2.4 if cw_ else 3.2,win,.08 if cw_ else .3,True,0 if cw_ else .4); b.clutter(-d_/2+2,-w_/2+2,d_/2-2,w_/2-2,z,6); return b.col('condo',[random.choice(cwall),cwin,croof,cmet])
random.seed(9); CON=[condo(nf,w_,d_,c_) for nf,w_,d_,c_ in ((9,38,24,0),(14,44,24,1),(18,36,26,0),(24,40,26,1),(32,34,28,1),(12,46,22,0))]; HIGH=[condo(nf,30,30,1) for nf in (28,36,44,52,22,30)]
for sgn,y0 in ((1,372),(-1,-572)):   # the coast continues north and south with beach condos
    y=y0
    while abs(y)<5200:
        c_=rv.choice(CON); (sgn<0 or y>575) and put(c_,4+shift(y)*.5,y,0,0); y+=sgn*rv.uniform(62,105)   # none close to the park: the turn round the towers passes over that spot
        for _ in range(5): put(rv.choice(PAL),rv.uniform(-36,42),y-sgn*rv.uniform(20,50),0,rv.random()*6,rv.uniform(.8,1.1))
CROWN=[simple(f'crown{i}',c_,.5,em=c_,es=5,haze=HZ) for i,c_ in enumerate(((.2,.75,1.),(1.,.2,.55),(1.,.85,.6),(.25,.4,1.),(.3,1.,.8)))]
def skytower(sd):   # stepped towers of many shapes, some with a mast or a lit crown
    r=random.Random(sd); random.seed(sd); b=B(); w_=r.uniform(24,46); d_=r.uniform(22,38); nf=r.randint(16,64); cw_=r.random()<.7; win=(.04,.96,.07,.92) if cw_ else (.14,.86,.2,.86); bay=r.choice([1.8,2.4,3.2]); z=0.; x0,y0,x1,y1=-d_/2,-w_/2,d_/2,w_/2; left=nf; tiers=r.choice([1,2,2,3])
    for t in range(tiers):
        n=left if t==tiers-1 else max(4,int(left*r.uniform(.45,.7))); z=b.mass(x0,y0,x1,y1,z,n,3.5,bay,win,.08 if cw_ else .3,t==0,0 if cw_ else .3); left-=n
        if t<tiers-1: k=r.uniform(2,4.5); x0+=k*r.random(); x1-=k*r.random(); y0+=k*r.random(); y1-=k*r.random()
    b.clutter(x0,y0,x1,y1,z,4)
    if r.random()<.35: b.box((-.5,-.5,z),(.5,.5,z+r.uniform(12,38)),3)
    if r.random()<.4: b.box((x0-.15,y0-.15,z-2.2),(x1+.15,y1+.15,z-.9),4)
    return b.col('sky',[r.choice(cwall),cwin,croof,cmet,r.choice(CROWN)])
SKY=[skytower(100+i) for i in range(16)]
for _ in range(230):   # the mainland across the bay: a downtown, a second cluster to the south, low blocks between
    k=rv.random(); x,y=(rv.uniform(-5200,-3250),rv.gauss(950,620)) if k<.5 else (rv.uniform(-4800,-3250),rv.gauss(-2900,480)) if k<.7 else (rv.uniform(-5200,-2740),rv.uniform(-6000,6000))
    put(rv.choice(SKY) if k<.7 else rv.choice(CON[:3]),x,y,0,rv.choice([0,math.pi/2]),rv.uniform(.55,1.) if k<.7 else rv.uniform(.5,.8))
for yc in (-1050.,2300.):   # causeways across the bay, with their lamps
    bxs('causeway',[((-2720,yc-11,4.6),(-425,yc+11,5.8))]+[((x,yc-7,-6),(x+3,yc+7,4.6)) for x in np.arange(-2700,-440,58.)],VR,site)
    for x in np.arange(-2700,-430,36.):
        for s_ in (-9.5,9.5): dot(x,yc+s_,13.,(13,8.,4.),.2)
    for _ in range(46): x=rv.uniform(-2700,-440); sd_=rv.choice([-1,1]); dot(x,yc+sd_*3,6.6,(15,13.5,11) if sd_>0 else (6.5,.3,.15),.16); dot(x,yc+sd_*4.4,6.6,(15,13.5,11) if sd_>0 else (6.5,.3,.15),.16)
boatm=simple('boat',(.80,.80,.78),.3,haze=HZ)
for _ in range(22):   # yachts at anchor in the bay
    x,y=rv.uniform(-2500,-520),rv.uniform(-2400,2600)
    if island(x,y)<-.25 and min(abs(y+1050),abs(y-2300))>60:
        L_=rv.uniform(14,34); a_=rv.random()*3.14; o=bxs('yacht',[((-L_/2,-L_*.11,-.4),(L_/2,L_*.11,1.6)),((-L_*.25,-L_*.085,1.6),(L_*.2,L_*.085,3.4)),((-L_*.12,-L_*.06,3.4),(L_*.08,L_*.06,4.8))],boatm,site,.25); o.matrix_world=T((x,y,SEA))@Matrix.Rotation(a_,4,'Z')
        for t_ in (-.3,0,.3): dot(x+math.cos(a_)*L_*t_,y+math.sin(a_)*L_*t_,SEA+3.2,(12,10,7),.15)
rg=np.random.default_rng(3); n=7000; x,y=rg.uniform(-6500,-2710,n),rg.uniform(-6000,6000,n)
for i in range(n): dot(x[i],y[i],rg.uniform(3,30),tuple(np.array((1,.62,.3) if rg.random()<.7 else (.9,.92,1))*rg.uniform(4,12)),.25)
for xs0 in (-200.,-340.):
    for y in np.arange(-3000,3000,40.): dot(xs0+4.,y,7.5,(11,6.6,3.2),.2)
for _ in range(700):
    x,y=rv.uniform(-1400,-640),rv.uniform(-1300,800)
    if island(x,y)>.12: dot(x,y,rv.uniform(2,7),(10,6,2.8),.2)
tick('far')

for f_ in ('penthouse','residence','residence_ends','lift_lobby','lobby','my_homes'):   # the interiors; NOIN=1 leaves them out, for a quick look at the outside
    if not os.environ.get('NOIN'): exec(open(H0+f'/{f_}.py').read())

# ---------- camera and picture ----------
CAMS=dict(hero=((420,-188,88),(0,0,94),45,(3,4)),front=((478,0,135),(0,0,93),35,(16,10)),wide=((640,-300,170),(0,0,80),35,(16,10)),bridge=((158,-92,122),(4,0,149),45,(16,10)),club=((68,-8,179),(3,0,154.5),30,(16,10)),gym=((122,-54,42),(3,0,24),40,(16,10)),deck=((152,-36,76),(33,0,5),32,(16,10)),beach=((170,-70,1.6),(0,0,82),24,(3,4)),top=((60,-250,360),(0,10,30),35,(16,10)),road=((-150,-40,24),(-20,0,14),30,(16,10)),court=((-80,-24,3.2),(-36,3,5.2),26,(16,10)),lobby=((-42.4,-12.6,1.7),(-30.,3.4,2.9),17,(16,10)),corridor=((0,CY-6.2,ZP+(FB+2)*PIT+1.6),(0,CY-20,ZP+(FB+2)*PIT+1.35),18,(16,10)))
ZT=ZP+NFN*PIT; PH=lambda p:(p[0],p[1]+CY,p[2]+ZT)   # penthouse cameras are given in the penthouse's own coordinates
CAMS.update(ph1=(PH((10.9,-8.3,1.6)),PH((17.2,-3.2,1.25)),18,(16,10)),ph2=(PH((20.4,-6.4,1.6)),PH((12.,-3.,1.2)),20,(16,10)),ph5=(PH((52,-40,24)),PH((4,-3,1)),35,(16,10)))
ZR=ZP+(FB+2)*PIT; RS=lambda p:(p[0],p[1],p[2]+ZR); 

SEQ=CAMN.split(':')[0] in ('fly','flyr','ring','pano','arrive','rise','top','riser','topr','door')   # a film sequence instead of one still: see film.py
if SEQ: exec(open(H0+'/film.py').read())
else: cp,ct,lens,asp=CAMS[CAMN]
cpos=Vector(cp); P_=np.array(DP); dist=np.linalg.norm(P_-np.array(cp),axis=1)
dots('lights',P_,np.array(DR)*np.maximum(1,dist/900),np.array(DC,float),gl)
c=cam.data; c.type='PERSP'; c.sensor_fit='AUTO'; c.sensor_width=36; c.lens=lens; c.clip_start=1; c.clip_end=80000; cam.location=cpos; cam.rotation_euler=(Vector(ct)-cpos).to_track_quat('-Z','Y').to_euler(); c.dof.use_dof=False
cy=S.cycles; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015; cy.use_denoising=True; cy.denoising_use_gpu=bool(GPU); cy.use_light_tree=True; cy.max_bounces=8; cy.diffuse_bounces=4; cy.glossy_bounces=4; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'; S.view_settings.exposure=EXPO
ctn=bpy.data.node_groups.new('post','CompositorNodeTree'); ctn.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); rl=ctn.nodes.new('CompositorNodeRLayers'); gn=ctn.nodes.new('CompositorNodeGlare'); out=ctn.nodes.new('NodeGroupOutput')   # a little glow round the lamps, as in a real lens
for k,v in dict(Type='Bloom',Quality='High',Threshold=1.6,Strength=.16,Size=.35).items(): gn.inputs[k].default_value=v
ctn.links.new(rl.outputs[0],gn.inputs[0]); ctn.links.new(gn.outputs[0],out.inputs[0]); S.compositing_node_group=ctn
r=S.render
if len(a)>5: k=[float(v) for v in a[5].split(',')]; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=k
r.use_persistent_data=False; r.resolution_x=WID; r.resolution_y=round(WID*asp[1]/asp[0]); r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; r.filepath=NAME if os.path.isabs(NAME) else REN+'/'+NAME
for k_ in dir(r):   # no file names, dates or folders of this computer inside the pictures
    if k_.startswith('use_stamp'): setattr(r,k_,False)
tick('scene '+str(len(bpy.data.objects)))
if SEQ: film_render()
else: bpy.ops.render.render(write_still=True); print('OK',round(time.time()-t0,1))
