# Shared helpers for the tower scripts: shader node helper, dusk sky and haze, materials, mesh helpers, generic city buildings, lights.
# Loaded with exec() by the build scripts, which define S (the scene) and Z (ground level) first.
T=Matrix.Translation
class NT:
    def __init__(s,t): s.N=t.nodes; s.L=t.links
    def n(s,k,**p):
        x=s.N.new(k)
        for q,v in p.items(): setattr(x,q,v)
        return x
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.L.new(v,sock)
        elif v is not None: sock.default_value=v
    def m(s,op,x,y=None,z=None):
        q=s.n('ShaderNodeMath',operation=op); s.put(q.inputs[0],x); s.put(q.inputs[1],y); s.put(q.inputs[2],z); return q.outputs[0]
    def mix(s,f,x,y,blend='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=blend); s.put(q.inputs[0],f); s.put(q.inputs[6],x); s.put(q.inputs[7],y); return q.outputs[2]
    def ramp(s,f,st):
        q=s.n('ShaderNodeValToRGB'); s.put(q.inputs[0],f); e=q.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for i,(p,c) in enumerate(st): e[i].position=p; e[i].color=(*c,1)
        return q.outputs[0]
GLOW=math.radians(200)
sg=bpy.data.node_groups.new('sky','ShaderNodeTree'); sg.interface.new_socket('Dir',in_out='INPUT',socket_type='NodeSocketVector'); sg.interface.new_socket('Color',in_out='OUTPUT',socket_type='NodeSocketColor')
g=NT(sg); gi=g.n('NodeGroupInput'); go=g.n('NodeGroupOutput'); sp=g.n('ShaderNodeSeparateXYZ'); g.L.new(gi.outputs[0],sp.inputs[0]); x,y,z=sp.outputs; zc=g.m('MAXIMUM',z,0.)
hl=g.m('SQRT',g.m('ADD',g.m('MULTIPLY',x,x),g.m('ADD',g.m('MULTIPLY',y,y),1e-6))); ca=g.m('DIVIDE',g.m('ADD',g.m('MULTIPLY',x,math.cos(GLOW)),g.m('MULTIPLY',y,math.sin(GLOW))),hl)
side=g.m('POWER',g.m('MULTIPLY_ADD',ca,.5,.5),2.2)
warm=g.ramp(zc,[(0,(1.0,.40,.15)),(.035,(.95,.47,.25)),(.085,(.60,.42,.42)),(.17,(.25,.31,.50)),(.5,(.085,.15,.32)),(1,(.035,.07,.18))])
cold=g.ramp(zc,[(0,(.22,.22,.36)),(.06,(.38,.30,.44)),(.15,(.28,.31,.52)),(.30,(.17,.24,.46)),(.55,(.10,.17,.37)),(1,(.035,.07,.18))])
base=g.mix(side,cold,warm)
cv=g.n('ShaderNodeCombineXYZ'); dv=g.m('ADD',zc,.09); g.L.new(g.m('DIVIDE',x,dv),cv.inputs[0]); g.L.new(g.m('DIVIDE',y,dv),cv.inputs[1])
mp=g.n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,.5); mp.inputs['Scale'].default_value=(.30,.95,1); g.L.new(cv.outputs[0],mp.inputs[0])
nz=g.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.1; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.62; nz.inputs['Distortion'].default_value=.5; g.L.new(mp.outputs[0],nz.inputs['Vector'])
cl=g.m('MULTIPLY',g.m('SMOOTH_MIN',g.m('MAXIMUM',g.m('MULTIPLY',g.m('SUBTRACT',nz.outputs[0],.46),3.4),0.),1.,.2),g.m('MINIMUM',g.m('MULTIPLY',zc,12.),.70))
cc=g.mix(side,(.26,.20,.32,1),(.92,.40,.27,1)); g.L.new(g.mix(cl,base,cc),go.inputs[0])
w=bpy.data.worlds.new('dusk'); S.world=w; w.use_nodes=True; q=NT(w.node_tree); tc=q.n('ShaderNodeTexCoord'); s1=q.n('ShaderNodeGroup'); s1.node_tree=sg; q.L.new(tc.outputs['Generated'],s1.inputs[0]); q.L.new(s1.outputs[0],w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value=1.
def finish(m,shader,haze):
    q=NT(m.node_tree); out=q.n('ShaderNodeOutputMaterial')
    if not haze: q.L.new(shader,out.inputs[0]); return
    ge=q.n('ShaderNodeNewGeometry'); se=q.n('ShaderNodeSeparateXYZ'); q.L.new(ge.outputs['Incoming'],se.inputs[0]); co=q.n('ShaderNodeCombineXYZ'); q.L.new(q.m('MULTIPLY',se.outputs[0],-1.),co.inputs[0]); q.L.new(q.m('MULTIPLY',se.outputs[1],-1.),co.inputs[1]); co.inputs[2].default_value=.012
    s=q.n('ShaderNodeGroup'); s.node_tree=sg; q.L.new(co.outputs[0],s.inputs[0]); em=q.n('ShaderNodeEmission'); q.L.new(q.mix(.5,s.outputs[0],(.24,.25,.40,1)),em.inputs[0]); em.inputs[1].default_value=.62
    cd=q.n('ShaderNodeCameraData'); f=q.m('SUBTRACT',1.,q.m('EXPONENT',q.m('DIVIDE',cd.outputs['View Distance'],-haze))); mx=q.n('ShaderNodeMixShader'); q.L.new(f,mx.inputs[0]); q.L.new(shader,mx.inputs[1]); q.L.new(em.outputs[0],mx.inputs[2]); q.L.new(mx.outputs[0],out.inputs[0])
HZ=7000.
def new(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); return m,NT(m.node_tree)
def pbr(q,c,r,metal=0.,em=None,es=0.,nrm=None):
    b=q.n('ShaderNodeBsdfPrincipled'); q.put(b.inputs['Base Color'],c); q.put(b.inputs['Roughness'],r); b.inputs['Metallic'].default_value=metal
    if em is not None: q.put(b.inputs['Emission Color'],em); q.put(b.inputs['Emission Strength'],es)
    if nrm: q.L.new(nrm,b.inputs['Normal'])
    return b.outputs[0]
def simple(n,c,r,metal=0.,em=None,es=0.,haze=0,nscale=0,namt=.12):
    m,q=new(n); col=(*c,1)
    if nscale:
        ob=q.n('ShaderNodeNewGeometry'); t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=nscale; t.inputs['Detail'].default_value=8; q.L.new(ob.outputs['Position'],t.inputs['Vector']); col=q.mix(t.outputs[0],tuple(k*(1-namt*2) for k in c)+(1,),tuple(min(1,k*(1+namt*2)) for k in c)+(1,))
    finish(m,pbr(q,col,r,metal,(*em,1) if em else None,es),haze); return m
def glassmat(n,tint,ior,wav):
    m,q=new(n); tr=q.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*tint,1); gl=q.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; ge=q.n('ShaderNodeNewGeometry'); t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.55; t.inputs['Detail'].default_value=1; q.L.new(ge.outputs['Position'],t.inputs['Vector'])
    bu=q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=wav; bu.inputs['Distance'].default_value=.02; q.L.new(t.outputs[0],bu.inputs['Height']); q.L.new(bu.outputs[0],gl.inputs['Normal']); dt=q.n('ShaderNodeVectorMath',operation='DOT_PRODUCT'); q.L.new(ge.outputs['Incoming'],dt.inputs[0]); q.L.new(ge.outputs['Normal'],dt.inputs[1]); f0=((ior-1)/(ior+1))**2; fr=q.m('MULTIPLY_ADD',q.m('POWER',q.m('SUBTRACT',1.,q.m('ABSOLUTE',dt.outputs['Value'])),5.),1-f0,f0); mx=q.n('ShaderNodeMixShader'); q.L.new(fr,mx.inputs[0]); q.L.new(tr.outputs[0],mx.inputs[1]); q.L.new(gl.outputs[0],mx.inputs[2]); finish(m,mx.outputs[0],0); return m
sheer,q=new('sheer'); df=q.n('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.80,.75,.67,1); tl=q.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.80,.74,.64,1); mx=q.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.55; q.L.new(df.outputs[0],mx.inputs[1]); q.L.new(tl.outputs[0],mx.inputs[2]); finish(sheer,mx.outputs[0],0)
def obj(n,bm,m,col,smooth=False):
    me=bpy.data.meshes.new(n); bm.normal_update(); bm.to_mesh(me); bm.free()
    for k in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(k)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(n,me); col.objects.link(o); return o
def bxs(n,L,m,col,bev=0):
    bm=bmesh.new()
    for p,r in L:
        p=Vector(p); r=Vector(r); M=Matrix.Translation((p+r)/2)@Matrix.Diagonal((*(r-p),1)); bmesh.ops.create_cube(bm,size=1,matrix=M)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    return obj(n,bm,m,col)
def new_col(n): return bpy.data.collections.new(n)
def inst(c,M,home,n='i'):
    o=bpy.data.objects.new(n,None); o.instance_type='COLLECTION'; o.instance_collection=c; o.matrix_world=M; home.objects.link(o); return o
def area(col,loc,size,power,colr,spread=180,aim=(0,0,-1)):
    l=bpy.data.lights.new('l','AREA'); l.shape='DISK'; l.size=size; l.energy=power; l.color=colr; l.spread=math.radians(spread); o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=Vector(aim).to_track_quat('-Z','Y').to_euler(); col.objects.link(o); o.visible_camera=False; o.visible_glossy=False; return o
def tinted(src,col):   # same fabric or wood, other colour
    m=src.copy(); q=NT(m.node_tree); b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; s=b.inputs['Base Color']
    if s.is_linked: f=s.links[0].from_socket; q.L.new(q.mix(1.,f,(*col,1),'MULTIPLY'),s)
    else: s.default_value=(*col,1)
    return m
def emis(n,c,s): return simple(n,(.9,.85,.75),.8,em=c,es=s)
def curtain(col,p0,p1,m=sheer):
    bm=bmesh.new(); p0=Vector(p0); p1=Vector(p1); d=p1-p0; L=d.length; d.normalize(); n=Vector((-d.y,d.x,0)); k=int(L*70); r=[]; ph=random.random()*6
    for z in (.02,1.5,2.92): r.append([bm.verts.new((*(p0+d*L*i/k+n*.045*math.sin(i/k*L*2*math.pi/.17+.8*math.sin(i*.05+ph))).xy,z)) for i in range(k+1)])
    for A,B in zip(r,r[1:]):
        for i in range(k): bm.faces.new((A[i],A[i+1],B[i+1],B[i]))
    return obj('curtain',bm,m,col,True)
def leaves(n,shape,num,L,m,col):
    rg=np.random.default_rng(sum(map(ord,n))); p=shape(rg,num); d=rg.normal(size=(num,3)); d/=np.linalg.norm(d,axis=1)[:,None]; s=np.cross(d,rg.normal(size=(num,3))); s/=np.linalg.norm(s,axis=1)[:,None]; l=L*rg.uniform(.6,1.3,(num,1)); v=np.stack([p,p+d*l*.5+s*l*.24,p+d*l,p+d*l*.5-s*l*.24],1).reshape(-1,3)
    me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],np.arange(num*4).reshape(-1,4).tolist()); me.materials.append(m); o=bpy.data.objects.new(n,me); col.objects.link(o); return o
wallc=[(.42,.37,.31),(.30,.28,.27),(.52,.48,.43),(.26,.20,.16),(.38,.27,.20),(.20,.21,.23),(.46,.43,.41)]
def wallmat(i,c):
    m,q=new(f'cw{i}'); ge=q.n('ShaderNodeNewGeometry'); se=q.n('ShaderNodeSeparateXYZ'); q.L.new(ge.outputs['Position'],se.inputs[0]); oi=q.n('ShaderNodeObjectInfo'); t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.25; t.inputs['Detail'].default_value=7; q.L.new(ge.outputs['Position'],t.inputs['Vector'])
    k=q.m('MULTIPLY',q.m('MULTIPLY_ADD',oi.outputs['Random'],.6,.7),q.m('MULTIPLY_ADD',t.outputs[0],.5,.75)); cb=q.n('ShaderNodeCombineXYZ')
    for j in range(3): q.L.new(q.m('MULTIPLY',k,c[j]),cb.inputs[j])
    st=q.m('MULTIPLY',q.m('EXPONENT',q.m('DIVIDE',q.m('SUBTRACT',se.outputs[2],Z),-6.)),q.m('MULTIPLY',t.outputs[0],.42)); finish(m,pbr(q,cb.outputs[0],.85,0,q.mix(1.,cb.outputs[0],(1.6,.95,.48,1),'MULTIPLY'),q.m('MULTIPLY',st,.62)),HZ); return m
cwall=[wallmat(i,c) for i,c in enumerate(wallc)]
cwin,q=new('cwin'); vc=q.n('ShaderNodeVertexColor'); vc.layer_name='c'; sc=q.n('ShaderNodeSeparateColor'); q.L.new(vc.outputs[0],sc.inputs[0]); oi=q.n('ShaderNodeObjectInfo'); wn=q.n('ShaderNodeTexWhiteNoise',noise_dimensions='2D'); cb=q.n('ShaderNodeCombineXYZ'); q.L.new(q.m('MULTIPLY',sc.outputs[0],977.),cb.inputs[0]); q.L.new(q.m('MULTIPLY',oi.outputs['Random'],571.),cb.inputs[1]); q.L.new(cb.outputs[0],wn.inputs['Vector']); s2=q.n('ShaderNodeSeparateColor'); q.L.new(wn.outputs['Color'],s2.inputs[0])
uv=q.n('ShaderNodeUVMap'); uv.uv_map='UVMap'; su=q.n('ShaderNodeSeparateXYZ'); q.L.new(uv.outputs[0],su.inputs[0]); lit=q.m('MAXIMUM',q.m('LESS_THAN',wn.outputs['Value'],q.m('MULTIPLY_ADD',oi.outputs['Random'],.22,.16)),sc.outputs[2])
bl=q.m('MULTIPLY_ADD',q.m('GREATER_THAN',su.outputs[1],q.m('MULTIPLY_ADD',s2.outputs[1],1.3,-.1)),-.55,1.); grad=q.m('MULTIPLY_ADD',su.outputs[1],.7,.45); t=q.n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.4; t.inputs['Detail'].default_value=3; ge=q.n('ShaderNodeNewGeometry'); q.L.new(ge.outputs['Position'],t.inputs['Vector']); clut=q.m('MULTIPLY_ADD',q.m('SUBTRACT',t.outputs[0],.5),1.3,1.)
U_,V_=su.outputs[0],su.outputs[1]; edge=q.m('MINIMUM',q.m('MINIMUM',U_,q.m('SUBTRACT',1.,U_)),q.m('MINIMUM',V_,q.m('SUBTRACT',1.,V_))); bar=q.m('ABSOLUTE',q.m('SUBTRACT',U_,q.m('MULTIPLY_ADD',q.m('GREATER_THAN',oi.outputs['Random'],.5),.17,.5))); fram=q.m('MULTIPLY',q.m('GREATER_THAN',edge,.035),q.m('GREATER_THAN',bar,.022))
low_=q.m('LESS_THAN',V_,q.m('MULTIPLY_ADD',q.m('SINE',q.m('MULTIPLY_ADD',U_,q.m('MULTIPLY_ADD',s2.outputs[2],9.,3.),q.m('MULTIPLY',s2.outputs[0],40.))),.09,.22)); slat=q.m('MULTIPLY_ADD',q.m('MULTIPLY',q.m('GREATER_THAN',s2.outputs[1],.72),q.m('GREATER_THAN',q.m('PINGPONG',V_,.03),.016)),-.45,1.); clut=q.m('MULTIPLY',q.m('MULTIPLY',clut,q.m('MULTIPLY_ADD',low_,-.6,1.)),slat)
ecol=q.ramp(s2.outputs[0],[(0,(1,.50,.20)),(.45,(1,.62,.32)),(.75,(1,.78,.55)),(.93,(.85,.92,1)),(1,(.55,.72,1))]); es=q.m('MULTIPLY',q.m('MULTIPLY',lit,q.m('MULTIPLY',bl,grad)),q.m('MULTIPLY',q.m('MAXIMUM',clut,.15),q.m('MULTIPLY_ADD',q.m('POWER',s2.outputs[2],2.),2.6,.45))); finish(cwin,pbr(q,q.mix(fram,(.16,.15,.14,1),(.018,.022,.028,1)),q.m('MULTIPLY_ADD',fram,-.44,.5),0,ecol,q.m('MULTIPLY',es,fram)),HZ)
croof=simple('croof',(.11,.105,.105),.9,haze=HZ,nscale=.5,namt=.42); cmet=simple('cmet',(.20,.20,.21),.5,.3,haze=HZ); ctile=simple('ctile',(.24,.11,.07),.85,haze=HZ,nscale=.8,namt=.2); cleaf=simple('cleaf',(.035,.052,.022),.7,haze=HZ,nscale=.6,namt=.35); ctr=simple('ctrunk',(.06,.045,.035),.9,haze=HZ)
class B:
    def __init__(s): s.V=[];s.F=[];s.M=[];s.U=[];s.C=[]
    def q(s,p,m,uv=((0,0),(1,0),(1,1),(0,1)),c=(0,0,0)):
        n=len(s.V); s.V+=p; s.F.append(tuple(range(n,n+len(p)))); s.M.append(m); s.U+=list(uv)[:len(p)]; s.C+=[(*c,1)]*len(p)
    def box(s,a,b,m):
        x0,y0,z0=a; x1,y1,z1=b
        for p in (((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)),((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)),((x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)),((x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)),((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),((x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0))): s.q(list(p),m)
    def wall(s,o,u,n,L,z0,nf,fh,bay,win,dep,shop=False,bal=0):
        k=max(1,round(L/bay)); w=L/k; pat=[random.random()<bal for _ in range(k)]
        P=lambda a,z,d:(o[0]+u[0]*a-n[0]*d,o[1]+u[1]*a-n[1]*d,z)
        for f in range(nf):
            h0=z0+f*fh; big=shop and f==0
            for i in range(k):
                a0=i*w; u0,u1,v0,v1=(.06,.94,.08,.80) if big else win; x0,x1=a0+u0*w,a0+u1*w; y0,y1=h0+v0*fh,h0+v1*fh; a1=a0+w; h1=h0+fh
                for p in ((a0,h0,a1,y0),(a0,y1,a1,h1),(a0,y0,x0,y1),(x1,y0,a1,y1)): s.q([P(p[0],p[1],0),P(p[2],p[1],0),P(p[2],p[3],0),P(p[0],p[3],0)],0)
                s.q([P(x0,y0,0),P(x1,y0,0),P(x1,y0,dep),P(x0,y0,dep)],0); s.q([P(x0,y1,dep),P(x1,y1,dep),P(x1,y1,0),P(x0,y1,0)],0); s.q([P(x0,y0,0),P(x0,y0,dep),P(x0,y1,dep),P(x0,y1,0)],0); s.q([P(x1,y0,dep),P(x1,y0,0),P(x1,y1,0),P(x1,y1,dep)],0)
                s.q([P(x0,y0,dep),P(x1,y0,dep),P(x1,y1,dep),P(x0,y1,dep)],1,c=(random.random(),0,1. if big and random.random()<.7 else 0.))
                if pat[i] and f>0:
                    c1=P(a0+.1,h0,-1.3); c2=P(a1-.1,h0,0); lo=[min(c1[j],c2[j]) for j in (0,1)]; hi=[max(c1[j],c2[j]) for j in (0,1)]; s.box((*lo,h0-.12),(*hi,h0+.05),0); e=[P(a0+.1,h0,-1.3),P(a1-.1,h0,-1.22)]; s.box((min(e[0][0],e[1][0]),min(e[0][1],e[1][1]),h0),(max(e[0][0],e[1][0]),max(e[0][1],e[1][1]),h0+1.),3)
    def mass(s,x0,y0,x1,y1,z0,nf,fh,bay,win,dep,shop=False,bal=0):
        for o,u,n,L in (((x0,y0),(1,0),(0,-1),x1-x0),((x1,y0),(0,1),(1,0),y1-y0),((x1,y1),(-1,0),(0,1),x1-x0),((x0,y1),(0,-1),(-1,0),y1-y0)): s.wall(o,u,n,L,z0,nf,fh,bay,win,dep,shop,bal)
        z=z0+nf*fh; s.q([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],2)
        for a_,b_ in (((x0,y0),(x1,y0+.3)),((x0,y1-.3),(x1,y1)),((x0,y0),(x0+.3,y1)),((x1-.3,y0),(x1,y1))): s.box((*a_,z-.05),(*b_,z+.9),0)
        return z
    def clutter(s,x0,y0,x1,y1,z,n):
        cx,cy=random.uniform(x0+2,x1-6),random.uniform(y0+2,y1-5); s.box((cx,cy,z),(cx+4,cy+3,z+2.8),0)
        for _ in range(n): a_,b_=random.uniform(x0+1,x1-3),random.uniform(y0+1,y1-3); s.box((a_,b_,z+.25),(a_+random.uniform(1,2.2),b_+random.uniform(1,2),z+random.uniform(1.1,1.9)),3)
        for _ in range(2): a_=random.uniform(x0+1,x1-6); b_=random.uniform(y0+1,y1-1.5); s.box((a_,b_,z+.3),(a_+5,b_+.45,z+.75),3)
    def col(s,n,mats):
        me=bpy.data.meshes.new(n); me.from_pydata(s.V,[],s.F); me.polygons.foreach_set('material_index',s.M); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(s.U,np.float32).ravel()); me.color_attributes.new('c','FLOAT_COLOR','CORNER').data.foreach_set('color',np.array(s.C,np.float32).ravel())
        for m in mats: me.materials.append(m)
        return me
trees=[]
for i in range(7):
    rg=np.random.default_rng(i); h=rg.uniform(7,13); nb=rg.integers(7,12); cen=np.c_[rg.normal(0,h*.17,nb),rg.normal(0,h*.17,nb),h*rg.uniform(.5,.92,nb)]; n=2600; p=cen[rg.integers(0,nb,n)]; d=rg.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=p+d*h*.15*rg.uniform(.65,1.05,(n,1)); s=np.cross(d,rg.normal(size=(n,3))); s/=np.linalg.norm(s,axis=1)[:,None]; l=rg.uniform(.3,.65,(n,1)); e=np.cross(d,s)*.8+d*.3; v=np.stack([p,p+e*l*.5+s*l*.4,p+e*l,p+e*l*.5-s*l*.4],1).reshape(-1,3); vt=[(x*.18,y*.18,z) for z in (0,h*.6) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]; k=len(v)
    me=bpy.data.meshes.new('ct'); me.from_pydata(v.tolist()+vt,[],np.arange(n*4).reshape(-1,4).tolist()+[(k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4)]); me.materials.append(cleaf); me.materials.append(ctr); me.polygons.foreach_set('material_index',[0]*n+[1]*4); trees.append(me)
def dots(name,p,r,c,m):
    n=len(p); o_=np.array([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)],float); v=(p[:,None]+o_[None]*r[:,None,None]).reshape(-1,3); f=np.array([(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]); F=(np.arange(n)[:,None,None]*6+f[None]).reshape(-1,3); me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],F.tolist()); me.color_attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(np.c_[c,np.ones(n)],6,0).astype(np.float32).ravel()); me.materials.append(m); ob=bpy.data.objects.new(name,me); city.objects.link(ob); ob.visible_diffuse=False; ob.visible_shadow=False
gl,q=new('glowdots'); vc=q.n('ShaderNodeVertexColor'); vc.layer_name='c'; em=q.n('ShaderNodeEmission'); q.L.new(vc.outputs[0],em.inputs[0]); em.inputs[1].default_value=1.; finish(gl,em.outputs[0],9000.); gl.cycles.emission_sampling='NONE'
def carmesh(c):
    m=simple('car',c,.22,.2,haze=HZ); gls=simple('carg',(.01,.012,.015),.05,haze=HZ); bm=bmesh.new()
    for (x0,y0,z0),(x1,y1,z1),tp in (((-.92,-2.25,.28),(.92,2.25,.88),.96),((-.80,-1.35,.88),(.80,.95,1.45),.74)):
        q_=bmesh.ops.create_cube(bm,size=1)['verts']
        for v in q_: k=tp if v.co.z>0 else 1; v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0)*k,(y0+y1)/2+v.co.y*(y1-y0)*k,(z0+z1)/2+v.co.z*(z1-z0)))
    for f in bm.faces: f.material_index=1 if f.calc_center_median().z>.9 and abs(f.normal.z)<.9 else 0
    me=bpy.data.meshes.new('car'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.materials.append(gls); return me
cars=[carmesh(c) for c in ((.45,.45,.46),(.03,.03,.035),(.18,.18,.19),(.25,.03,.025),(.03,.06,.14),(.5,.5,.5))]
