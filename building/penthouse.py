# The top of a tower: two penthouses, half a floor each, one north and one south of the long axis.
# Loaded with exec() by build_tower.py, which has already made the empty collection `pent` and put it on both towers.
# Local coordinates: origin at the centre of the tower, z=0 on the roof slab, x toward the ocean, y north.
# The south home is built here, in the collection `phalf`. The north one, `phalf_n`, is the same plan in a mirror in materials of its own (at the end of this file): the south
# home is walnut, cream and terracotta on stone; the north one pale oak, petrol blue and ochre on timber. What the two share (glass, roof, terrace floor) goes into `pent`.
# From the ocean to the bay: living, dining and kitchen; the entrance hall with its two lifts; two guest suites along a corridor and a study; the primary suite.
HP=4.4; H=HP; exec(open(H0+'/interior_lib.py').read())
mar,q=new('marble'); ge=q.n('ShaderNodeNewGeometry'); wv=q.n('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='DIAGONAL'; wv.inputs['Scale'].default_value=.16; wv.inputs['Distortion'].default_value=10; wv.inputs['Detail'].default_value=5; wv.inputs['Detail Scale'].default_value=1.2; q.L.new(ge.outputs['Position'],wv.inputs['Vector'])
w2=q.n('ShaderNodeTexWave'); w2.wave_type='BANDS'; w2.bands_direction='X'; w2.inputs['Scale'].default_value=.6; w2.inputs['Distortion'].default_value=22; w2.inputs['Detail'].default_value=6; q.L.new(ge.outputs['Position'],w2.inputs['Vector']); nz=q.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.5; nz.inputs['Detail'].default_value=5; q.L.new(ge.outputs['Position'],nz.inputs['Vector'])
vein=lambda w_,a_,b_: q.ramp(w_.outputs[0],[(0,(0,0,0)),(a_,(0,0,0)),(.5,(1,1,1)),(b_,(0,0,0)),(1,(0,0,0))])
mc=q.mix(nz.outputs[0],(.80,.78,.74,1),(.66,.64,.60,1)); mc=q.mix(q.m('MULTIPLY',vein(wv,.38,.62),.5),mc,(.36,.32,.28,1)); mc=q.mix(q.m('MULTIPLY',vein(w2,.44,.56),.3),mc,(.52,.40,.24,1)); finish(mar,pbr(q,mc,.14),0)
IM=dict(RM); IM.update(marble=mar,walnut=tinted(RM['oak'],(.50,.36,.28)),leather=simple('leather',(.30,.14,.065),.45,nscale=40,namt=.05),grey=tinted(RM['boucle'],(.36,.37,.38)),sandf=tinted(RM['boucle'],(.78,.66,.52)),
    glow=emis('ph_glow',(1,.66,.36),7),globe=emis('ph_globe',N3,14),cove2=emis('ph_cove',(1,.68,.40),12),flame=emis('ph_flame',(1,.42,.10),28),lampsh=emis('ph_shade',(1,.70,.42),5),plain=white,teak=simple('teak',(.33,.21,.12),.6,nscale=6,namt=.15),canvas=simple('canvas',(.78,.74,.66),.9))
fl,q=new('ph_stone'); ge=q.n('ShaderNodeNewGeometry'); se=q.n('ShaderNodeSeparateXYZ'); q.L.new(ge.outputs['Position'],se.inputs[0]); jt=q.m('LESS_THAN',q.m('MINIMUM',q.m('PINGPONG',se.outputs[0],.6),q.m('PINGPONG',q.m('ADD',se.outputs[1],.3),.9)),.0035)
cb_=q.n('ShaderNodeCombineXYZ'); q.L.new(q.m('FLOOR',q.m('DIVIDE',se.outputs[0],1.2)),cb_.inputs[0]); q.L.new(q.m('FLOOR',q.m('DIVIDE',q.m('ADD',se.outputs[1],.3),1.8)),cb_.inputs[1]); wn=q.n('ShaderNodeTexWhiteNoise',noise_dimensions='2D'); q.L.new(cb_.outputs[0],wn.inputs['Vector'])
n1=q.n('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.9; n1.inputs['Detail'].default_value=7; n1.inputs['Roughness'].default_value=.6; q.L.new(ge.outputs['Position'],n1.inputs['Vector'])
fc=q.mix(n1.outputs[0],(.60,.555,.49,1),(.72,.68,.61,1)); fc=q.mix(1.,fc,q.ramp(wn.outputs['Value'],[(0,(.93,.93,.93)),(1,(1.05,1.05,1.05))]),'MULTIPLY'); fc=q.mix(jt,fc,(.30,.28,.25,1)); finish(fl,pbr(q,fc,q.m('MULTIPLY_ADD',n1.outputs[0],.14,.17)),0)
phb=simple('ph_bronze',(.30,.22,.14),.35,.8)
def uvbox(o):   # tiling UVs in metres for a mesh made outside the interior builders
    me=o.data; uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=p.normal; k=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(c.y,c.z) if k==0 else (c.x,c.z) if k==1 else (c.x,c.y)
    return o
def boxes(name,L,m,grp='arch',bev=0,rot90=False):
    bm=bmesh.new()
    for a_,b_ in L: a_=Vector(a_); b_=Vector(b_); bmesh.ops.create_cube(bm,size=1,matrix=T((a_+b_)/2)@Matrix.Diagonal((*(b_-a_),1)))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    return add(name,bm,m,grp,bool(bev),rot90)
def ball(name,c,r,m,grp='furn'): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=r,matrix=T(c)); return add(name,bm,m,grp,True)
def made(f,*a_,**k):   # run a builder, give back what it made
    n={g:len(v) for g,v in GR.items()}; f(*a_,**k); return [o for g,v in GR.items() for o in v[n[g]:]]
def place(objs,x,y,yaw=0.,z=0.,s=1.):   # builders work round the origin, facing +x; this moves the pieces to their spot
    Mx=T((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(s,4)
    for o in objs: o.data.transform(Mx)
def spot(x,y,pw,ang=58,z=HP-.03,c=(1,.74,.50),col=None):
    l=bpy.data.lights.new('s','SPOT'); l.energy=pw; l.color=c; l.spot_size=math.radians(ang); l.spot_blend=.6; l.shadow_soft_size=.04; o=bpy.data.objects.new('s',l); o.location=(x,y,z); (col or phalf).objects.link(o)

def stairwell(x0,x1,y,d,h,col,side=False):   # the fire stair behind a glass door: x0 to x1 is the door, y the face of the wall, d how deep the well goes (toward +y). side: the flight climbs to the west along the wall, for a door that is seen from the east
    if side:
        x_=x0-2.4; boxes('sw_walls',[((x_-.03,y+.14,0),(x_,y+d,h)),((x_,y+.14,0),(x0-.05,y+.16,h)),((x1,y+.1,0),(x1+.05,y+d,h)),((x_,y+d-.03,0),(x1,y+d,h))],'ivory'); boxes('sw_floor',[((x_,y,0),(x1,y+d,.015))],'trav')
        boxes('sw_steps',[((x_,y+.16,.17*i),(x0-.02-i*.28,y+d-.03,.17*(i+1))) for i in range(8)],'trav'); boxes('sw_led',[((x0-.02-i*.28,y+.2,.17*(i+1)-.035),(x0-.012-i*.28,y+d-.07,.17*(i+1)-.02)) for i in range(8)],'glow')
        tube('sw_rail',[(x0+.15,y+d-.1,.92),(x0-.02-8*.28,y+d-.1,.92+.17*8)],.02,'bronze','furn',8); spot(x0-.9,y+d/2+.05,190,100,h-.1,(1,.80,.60),col)
    else: boxes('sw_walls',[((x0-.05,y+.1,0),(x0,y+d,h)),((x1,y+.1,0),(x1+.05,y+d,h)),((x0,y+d-.03,0),(x1,y+d,h))],'ivory'); boxes('sw_floor',[((x0,y,0),(x1,y+d,.015))],'trav')
    n_=0 if side else int((d-.75)/.28)
    if n_: boxes('sw_steps',[((x0,y+.7+i*.28,0),(x1,y+.7+(i+1)*.28+.02,.17*(i+1))) for i in range(n_)],'trav'); boxes('sw_led',[((x0+.04,y+.692+i*.28,.17*(i+1)-.035),(x1-.04,y+.698+i*.28,.17*(i+1)-.02)) for i in range(n_)],'glow')
    if n_: tube('sw_rail',[(x1-.09,y+.62,.92),(x1-.09,y+.7+n_*.28,.92+.17*n_)],.02,'bronze','furn',8)
    boxes('sw_frame',[((x0-.06,y-.09,0),(x0,y,2.41)),((x1,y-.09,0),(x1+.06,y,2.41)),((x0-.06,y-.09,2.35),(x1+.06,y,2.41)),((x0,y-.05,0),(x0+.05,y-.01,2.35)),((x1-.05,y-.05,0),(x1,y-.01,2.35)),((x0,y-.05,2.27),(x1,y-.01,2.35)),((x0,y-.05,0),(x1,y-.01,.12)),((x0+.09,y-.1,.8),(x0+.115,y-.05,1.5))],'bronze')
    g_=bxs('sw_glass',[((x0+.05,y-.035,.12),(x1-.05,y-.025,2.27))],clearg,col); g_.visible_shadow=False
    c=(x0+x1)/2; boxes('sw_sign',[((c-.13+i*.065,y-.075,2.46),(c-.13+(i+1)*.065-.006,y-.06,2.49+i*.035)) for i in range(4)],'glow')   # four small steps of light over the door, a sign that reads the same in a mirror
    spot(c,y+min(.9,d/2),170,100,h-.1,(1,.80,.60),col); n_ and spot(c,y+d-.9,120,100,h-.1,(1,.80,.60),col)

phalf=new_col('penthouse_half'); phalf_n=new_col('penthouse_half_n'); inst(phalf,Matrix.Identity(4),pent); inst(phalf_n,Matrix.Diagonal((1,-1,1,1)),pent)
mir=simple('mirror',(.9,.9,.9),.02,1.); IM.update(mirror=mir,towel=simple('towel',(.82,.80,.76),.95),halo=emis('su_halo',(1,.74,.5),2.4),canopy=emis('su_canopy',(1,.66,.38),30))
for i,c_ in enumerate(((.78,.75,.70),(.12,.13,.15),(.45,.36,.28),(.30,.34,.30),(.60,.52,.44),(.20,.16,.14))): IM[f'cloth{i}']=simple(f'su_cloth{i}',c_,.9)
def shift(objs,x,y=0.,a=0.):   # move finished pieces: turn round the origin, then slide
    for o in objs: o.data.transform(T((x,y,0))@Matrix.Rotation(a,4,'Z'))
def shell_loft(n,rings,m,col=None,**k): return loft(n,rings,m,col or phalf,**k)

# ---------- shell: glass, roof, ceiling with a lit oval over the lounge, floor ----------
P1=oval(22.4,13.4); nP=nrm(P1); P2=oval(24.6,15.4); LX,LY=15.0,-5.0; TC=np.array([LX,LY-.3]); TRi=oval(4.7,4.1)+TC; TRo=oval(5.2,4.6)+TC
GV=lambda x: 13.4*max(0.,1-abs(x/22.4)**2.5)**.4   # how far the glass is from the long axis at x
bm=bmesh.new(); mu=bmesh.new(); OPEN={1,2,3,37,38,39}
for k in range(NP//4):   # curved panes 3 m wide; three panes of each home are slid away toward the ocean, so the living room is open to the terrace
    ii=[(4*k-2+j)%NP for j in range(5)]; (k not in (2,3,38,39) and post(mu,P1[ii[0]],nP[ii[0]],.035,.10,0,HP))
    for dd in ((0,) if k not in OPEN else ())+((-.13,) if k in (4,36) else ()):
        lo=[bm.verts.new((P1[i][0]+nP[i][0]*dd,P1[i][1]+nP[i][1]*dd,.03)) for i in ii]; hi=[bm.verts.new((P1[i][0]+nP[i][0]*dd,P1[i][1]+nP[i][1]*dd,HP-.03)) for i in ii]
        for j in range(4): bm.faces.new((lo[j],lo[j+1],hi[j+1],hi[j])).smooth=True
o=obj('ph_glass',bm,wglass,pent); o.visible_shadow=False; obj('ph_mullions',mu,phb,pent)
loft('ph_roof',[(off(P2,-.12),HP+.02),(P2,HP+.08),(P2,HP+.56),(off(P2,-.12),HP+.62)],white,pent,cap1=True); loft('ph_floor',[(off(G,-.02),.015)],fl,pent,cap1=True)
# the roof from above, which the way to the bridge passes over: a roof garden in two halves, a planted line of light between the two homes, the lift house, a glazed ring over each lounge
RZ=HP+.62; rfs=simple('rf_stone',(.50,.47,.42),.8,nscale=3,namt=.12); rfg=simple('rf_green',(.050,.080,.030),.9,nscale=1.2,namt=.35); rgl=emis('rf_glow',(1,.70,.42),2.6); Q1,Q2=off(P2,-1.3),off(P2,-3.1); rt=random.Random(5)
def hp_(Q_,s_,g): return [p_ for p_ in Q_ if p_[1]*s_>g]   # the part of a loop on one side, clear of the middle line
for s_ in (1,-1):
    for Q_,g,z,m_ in ((Q1,1.2,RZ+.03,rfs),(Q2,2.4,RZ+.10,rfg)):
        L_=sorted(hp_(Q_,s_,g),key=lambda p_:p_[0]); L_=[(L_[0][0]-.3,s_*g)]+[tuple(p_) for p_ in L_]+[(L_[-1][0]+.3,s_*g)]; bm=bmesh.new(); f_=bm.faces.new([bm.verts.new((*p_,z)) for p_ in L_]); f_.normal_update()
        if f_.normal.z<0: f_.normal_flip()
        obj('rf_garden',bm,m_,pent)
    bxs('rf_path',[((x,min(s_*2.4,s_*GV(x)*.80),RZ+.1),(x+1.1,max(s_*2.4,s_*GV(x)*.80),RZ+.14)) for x in (-15.,8.6)],rfs,pent)
    for _ in range(150):
        x=rt.uniform(-20,20); y=s_*rt.uniform(2.9,max(3.,GV(x)*1.0-1.1))
        if abs(x+14.45)>1.1 and abs(x-9.15)>1.1 and ((x-TC[0])/4.2)**2+((abs(y)+TC[1])/3.7)**2>1 and not (abs(x)<6.6 and abs(y)<4.6): put(rt.choice(BUSH),x,y,RZ+.08,rt.random()*6,rt.uniform(.16,.42),pent)
    TS=np.array([TC[0],s_*abs(TC[1])]); loft('rf_ring',[(oval(3.5,3.0)+TS,RZ+.10),(oval(3.5,3.0)+TS,RZ+.34),(oval(3.15,2.65)+TS,RZ+.34)],white,pent,smooth=False); loft('rf_ring_l',[(oval(3.15,2.65)+TS,RZ+.30),(oval(2.7,2.2)+TS,RZ+.30)],rgl,pent,smooth=False); loft('rf_ring_in',[(oval(2.7,2.2)+TS,RZ+.33)],rfs,pent,cap1=True)
bxs('rf_core',[((-6.,-3.8,RZ),(6.,3.8,RZ+2.1))],trav,pent,.04); bxs('rf_louvre',[((x,-3.2,RZ+2.1),(x+.12,3.2,RZ+2.3)) for x in np.arange(-5.4,5.3,.36)],bronze,pent)
bxs('rf_spine',[((xa,-.95,RZ),(xb,.95,RZ+.5)) for xa,xb in ((-22.6,-6.4),(6.4,22.6))],white,pent,.03); bxs('rf_spine_l',[((xa+.2,s_*.99-.03,RZ+.02),(xb-.2,s_*.99+.03,RZ+.08)) for xa,xb in ((-22.6,-6.4),(6.4,22.6)) for s_ in (-1,1)],rgl,pent)
for i_,(xa,xb) in enumerate(((-22.4,-6.6),(6.6,22.4))): leaves(f'rf_hedge{i_}',lambda r,n,xa=xa,xb=xb:np.c_[r.uniform(xa,xb,n),r.normal(0,.36,n).clip(-.85,.85),RZ+.55+np.abs(r.normal(0,.3,n))],11000,.10,leaf,pent)
bm=bmesh.new(); ed=[]   # the ceiling of one home: half the roof, with the oval cut out of it
for Q_ in ([p_ for p_ in off(P2,-.12) if p_[1]<-1e-3]+[(24.48,0.),(-24.48,0.)],TRi):
    v=[bm.verts.new((p_[0],p_[1],HP)) for p_ in (sorted([p_ for p_ in Q_[:-2]],key=lambda p_:p_[0])+[(24.48,0.),(-24.48,0.)] if Q_ is not TRi else Q_)]; ed+=[bm.edges.new((v[i],v[(i+1)%len(v)])) for i in range(len(v))]
bmesh.ops.triangle_fill(bm,use_beauty=True,edges=ed); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
if sum(f.normal.z for f in bm.faces)>0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
obj('ph_ceiling',bm,IM['ceil'],phalf)
shell_loft('ph_lip',[(TRi,HP),(TRi,HP+.06),(TRo,HP+.06),(TRo,HP+.5)],IM['ceil'],smooth=False); uvbox(shell_loft('ph_tray',[(TRo,HP+.5)],IM['walnut'],cap0=True)); shell_loft('ph_cove',[(oval(4.8,4.2)+TC,HP+.075),(oval(5.1,4.5)+TC,HP+.075)],IM['cove2'],smooth=False)
bm=bmesh.new(); SO=off(P1,1.3)
for i in range(0,NP,5): bmesh.ops.create_circle(bm,cap_ends=True,segments=8,radius=.05,matrix=T((SO[i][0],SO[i][1],HP-.004))@Matrix.Rotation(math.pi,4,'X'))
obj('ph_soffit_lights',bm,down,pent)

# ---------- the wall between the two homes, and the core with the lift car that stands open ----------
boxes('ph_party',[((5.2,-.15,0),(22.25,0,HP)),((-22.25,-.15,0),(-5.2,0,HP))],'wall')
boxes('ph_core',[((-5.2,-3.2,0),(-1.9,0,HP)),((-1.9,-3.2,0),(.55,-3.06,HP)),((1.55,-3.2,0),(1.95,0,HP)),((-1.9,-1.5,0),(1.55,0,HP)),((.55,-3.2,2.35),(1.55,-3.06,HP)),((3.,-3.2,0),(5.2,0,HP)),((1.95,-1.5,0),(3.,0,HP)),((1.95,-3.2,2.35),(3.,-1.5,HP))],'dark')
boxes('ph_core_slats',[((x,-3.236,0 if x<.48 else 2.42),(x+.042,-3.2,HP)) for x in np.arange(-5.18,.3,.058)],'walnut'); boxes('ph_core_slats_e',[((5.2,y,0),(5.236,y+.042,HP)) for y in np.arange(-3.2,-.2,.058)],'walnut',rot90=True)   # fluted walnut along the corridor and beside the front door
boxes('ph_divider',[((22.6,-.06,0),(30.1,0,1.9)),((-29.0,-.06,0),(-22.6,0,1.9))],'wall')   # between the two terraces
for i,(xa,xb) in enumerate(((22.7,25.6),(-28.6,-22.8))): leaves(f'ph_hedge{i}',lambda r,n,xa=xa,xb=xb:np.c_[r.uniform(xa,xb,n),-.28+r.normal(0,.09,n),.62+np.abs(r.normal(0,.5,n))],5200,.09,leaf,phalf); boxes('ph_hedge_box',[((xa-.05,-.52,0),(xb+.05,-.08,.55))],'dark','furn')

# ---------- living: a curved sofa facing the marble wall, with a fire along it and a large screen above; the ocean is on the right hand ----------
boxes('lv_marble',[((LX-4.6,-.21,0),(LX+4.6,-.15,HP))],'marble'); boxes('lv_slats',[((x,-.186,0),(x+.042,-.15,HP)) for x in list(np.arange(5.25,LX-4.64,.058))+list(np.arange(LX+4.62,22.2,.058))],'walnut')
boxes('fire_box',[((LX-2.4,-.225,.42),(LX+2.4,-.2,.86))],'dark'); boxes('fire',[((LX-2.2,-.235,.44),(LX+2.2,-.22,.56))],'flame'); boxes('hearth',[((LX-3.2,-.66,.28),(LX+3.2,-.21,.36))],'marble',bev=.008)
tvm,q=new('tv_on'); ge=q.n('ShaderNodeNewGeometry'); tn=q.n('ShaderNodeTexNoise'); tn.inputs['Scale'].default_value=.55; tn.inputs['Detail'].default_value=2; tn.inputs['Distortion'].default_value=1.2; q.L.new(ge.outputs['Position'],tn.inputs['Vector'])
finish(tvm,pbr(q,(.005,.005,.006,1),.08,0,q.ramp(tn.outputs[0],[(.25,(.01,.04,.07)),(.48,(.03,.17,.21)),(.62,(.72,.33,.11)),(.8,(.95,.72,.42))]),1.0),0); IM['tvon']=tvm
boxes('tv_bezel',[((LX-1.42,-.27,1.18),(LX+1.42,-.21,2.68))],'dark','furn'); boxes('tv_screen',[((LX-1.39,-.275,1.21),(LX+1.39,-.27,2.65))],'tvon','furn')
lathe('tv_vase',[(.05,0),(.085,.03),(.105,.10),(.09,.18),(.045,.235),(.035,.27),(.047,.30),(.04,.30),(.03,.27),(.0005,.25)],(LX-2.85,-.44,.36),'clay'); lathe('tv_vase2',[(.04,0),(.06,.03),(.065,.12),(.03,.17),(.03,.20),(.024,.20),(.0005,.18)],(LX-2.55,-.42,.36),'ivory'); boxes('tv_books',[((LX+2.5,-.56,.36),(LX+2.95,-.3,.39)),((LX+2.55,-.54,.39),(LX+2.9,-.32,.42))],'canvas','furn',bev=.003)
SR,SH=2.9,3.0
def sofa(fab='boucle'):
    def arc(co): a_=math.pi-co.x/SR; r=SR+co.y; return Vector((r*math.cos(a_),r*math.sin(a_),co.z))
    box('sofa_plinth',(-SH+.08,-.36,.02),(SH-.08,.50,.12),'dark','furn',cuts=60,warp=arc,smooth=False); box('sofa_base',(-SH,-.46,.09),(SH,.58,.27),fab,'furn',bev=.08,cuts=72,seg=6,warp=arc)
    def puff(a_,b_):
        def f(co):
            u=(co.x-a_)/(b_-a_)*2-1; v=(co.y+.44)/.74*2-1; co=co.copy()
            if co.z>.34: co.z+=.045*max(0,1-u**4)*max(0,1-v**4)+.006*math.sin(co.x*9+co.y*7)
            return arc(co)
        return f
    k=2*SH/4
    for i in range(4): a_=-SH+i*k+.008; b_=a_+k-.016; box('sofa_seat',(a_,-.48,.25),(b_,.34,.45),fab,'furn',bev=.075,cuts=24,seg=6,warp=puff(a_,b_))
    def back(co): co=co.copy(); t=(co.z-.22)/.55; co.y+=.10*t; e=min(1,(SH-abs(co.x))/.5); co.z=.22+(co.z-.22)*(.62+.38*math.sqrt(max(0,1-(1-e)**2))); return arc(co)
    box('sofa_back',(-SH,.26,.22),(SH,.56,.77),fab,'furn',bev=.13,cuts=96,seg=8,warp=back)
    for x,s_,m_ in ((-2.5,.25,'rust'),(-2.1,.21,'ivory'),(-.5,.23,'sandf'),(.35,.2,'rust'),(2.05,.21,'grey'),(2.48,.25,'boucle')):
        p=arc(Vector((x,.13 if s_>.22 else .02,.69 if s_>.22 else .65))); pillow('pillow',p,math.atan2(-p.y,-p.x),math.radians(72),s_,m_)
place(made(sofa),LX,LY,math.pi/2)
lathe('rug',rprof(3.7,.022,.01,3),(LX,LY+.3,.016),'rug','furn',128)
for (x,y,r_,h) in ((LX-.35,LY-.55,.62,.33),(LX+.5,LY+.25,.4,.42)): lathe('table',rprof(r_,.075,.02),(x,y,h-.075),'trav',seg=96); lathe('table_leg',rprof(r_*.5,h-.09,.02),(x,y,.02),'trav',seg=64)
boxes('book',[((LX-.62,LY-.82,.331),(LX-.39,LY-.49,.356)),((LX-.6,LY-.8,.357),(LX-.41,LY-.52,.378))],'clay','furn',bev=.003)
lathe('bowl',[(.05,0),(.09,.012),(.13,.05),(.145,.085),(.138,.085),(.12,.052),(.08,.022),(.0005,.02)],(LX-.12,LY-.42,.331),'dark')
def tub(fab='grey'):
    lathe('ch_foot',rprof(.26,.05,.012,3),(0,0,0),'dark'); lathe('ch_seat',rprof(.42,.32,.12,8),(0,0,.09),fab,seg=72)
    def cb(co): a_=math.pi+co.x/.40; r=.40+co.y+.05*((co.z-.3)/.4); return Vector((r*math.cos(a_),r*math.sin(a_),.2+(co.z-.2)*(1-.42*(abs(co.x)/.80)**3)))
    box('ch_back',(-.80,-.07,.2),(.80,.09,.76),fab,'furn',bev=.075,cuts=40,seg=7,warp=cb)
for s_ in (-1,1): place(made(tub,'leather'),LX+s_*3.15,-2.5,math.atan2(LY-.2+2.5,-s_*3.15))   # two armchairs beside the fire, turned to the sofa
boxes('console',[((LX-1.7,-9.12,.74),(LX+1.7,-8.76,.79))],'walnut','furn',bev=.006); boxes('console_legs',[((x,-9.08,0),(x+.03,-8.8,.74)) for x in (LX-1.5,LX+1.47)],'bronze','furn')
lathe('vase',[(.05,0),(.085,.03),(.105,.10),(.09,.18),(.045,.235),(.035,.27),(.047,.30),(.04,.30),(.03,.27),(.0005,.25)],(LX-1.1,-8.94,.79),'clay'); boxes('books2',[((LX+.1,-9.06,.79),(LX+.46,-8.8,.82)),((LX+.14,-9.04,.82),(LX+.42,-8.82,.845))],'ivory','furn',bev=.003)
lathe('tl_base',[(.07,0),(.09,.02),(.05,.12),(.03,.3)],(LX+1.15,-8.94,.79),'bronze'); lathe('tl_shade',[(.17,0),(.13,.24),(.128,.24),(.168,0)],(LX+1.15,-8.94,1.07),'lampsh')
def floorlamp(x,y): lathe('lamp_foot',rprof(.15,.025,.008,3),(x,y,0),'bronze'); tube('lamp_pole',[(x,y,.02),(x,y,.8),(x,y,1.52)],.009,'bronze','furn'); lathe('lamp_shade',[(.21,0),(.17,.3),(.168,.3),(.208,0)],(x,y,1.42),'lampsh')
floorlamp(LX+4.05,-6.9)
def olive():
    global lb
    lb=bmesh.new(); lathe('pot',[(.17,0),(.235,.05),(.27,.25),(.25,.42),(.225,.42),(.23,.36)],(0,0,0),'clay','plant'); lathe('soil',[(.228,.355),(.2,.37)],(0,0,0),'soil','plant'); branch(Vector((0,0,.36)),Vector((-.04,-.03,1)),.85,.022,2); add('leaves',lb,'leaf','plant',False)

# ---------- dining: a long walnut table by the south glass, ten chairs, a bar of lights ----------
def dchair(fab='sandf'):
    for x,y in ((.2,.2),(.2,-.2),(-.2,.2),(-.2,-.2)): tube('dc_leg',[(x*1.05,y*1.05,0),(x,y,.38)],.013,'bronze','furn',6)
    lathe('dc_seat',rprof(.255,.1,.04),(0,0,.37),fab,seg=48)
    def cb(co): a_=math.pi+co.x/.25; r=.245+co.y; return Vector((r*math.cos(a_),r*math.sin(a_),co.z))
    box('dc_back',(-.3,-.03,.42),(.3,.035,.82),fab,'furn',bev=.03,cuts=24,seg=4,warp=cb)
DX,DY=9.0,-10.75
boxes('dt_top',[((DX-1.75,DY-.6,.715),(DX+1.75,DY+.6,.775))],'walnut','furn',bev=.012)
for x in (DX-.95,DX+.95): lathe('dt_leg',rprof(.3,.715,.02),(x,DY,0),'trav',seg=64)
for x in (DX-1.3,DX-.43,DX+.43,DX+1.3): place(made(dchair),x,DY-.83,math.pi/2); place(made(dchair),x,DY+.83,-math.pi/2)
place(made(dchair),DX-2.05,DY,0); place(made(dchair),DX+2.05,DY,math.pi)
boxes('dp_bar',[((DX-1.35,DY-.025,1.98),(DX+1.35,DY+.025,2.02))],'bronze','furn')
for x in np.linspace(DX-1.2,DX+1.2,5): ball('dp_globe',(x,DY,1.89),.062,'globe')
for x in (DX-.9,DX+.9): tube('dp_cord',[(x,DY,2.02),(x,DY,HP)],.004,'dark','furn',6)
boxes('dt_rug',[((DX-2.5,DY-1.5,.016),(DX+2.5,DY+1.5,.03))],'rug','furn'); boxes('dt_runner',[((DX-.9,DY-.16,.776),(DX+.9,DY+.16,.779))],'canvas','furn'); lathe('dt_bowl',[(.06,0),(.12,.015),(.2,.06),(.23,.1),(.22,.1),(.18,.06),(.1,.028),(.0005,.025)],(DX,DY,.779),'dark')

exec(open(H0+'/kitchen_things.py').read())   # what stands on the counters
# ---------- the kitchen, on the back of the entrance hall's wall, and the front door beside it ----------
XW_=5.2
boxes('wall_core',[((XW_-.3,-9.1,0),(XW_,-4.25,HP))],'wall')
boxes('kit_tall',[((XW_,-9.1,0),(XW_+.7,-8.05,HP)),((XW_,-8.05,2.35),(XW_+.48,-4.25,HP))],'walnut',rot90=True); boxes('kit_base',[((XW_,-8.05,.1),(XW_+.68,-4.25,.9))],'walnut',rot90=True)
boxes('kit_top',[((XW_,-8.05,.9),(XW_+.72,-4.25,.94))],'marble'); boxes('kit_splash',[((XW_,-8.05,.94),(XW_+.02,-4.25,2.35))],'marble'); boxes('kit_glow',[((XW_+.03,-8.0,2.31),(XW_+.44,-4.3,2.34))],'glow'); boxes('kit_ovens',[((XW_+.7,-8.9,.9),(XW_+.71,-8.25,2.1))],'dark')
IX=XW_+3.1; boxes('island',[((IX-.6,-7.9,.1),(IX+.6,-3.9,.93))],'marble',bev=.012); boxes('island_kick',[((IX-.5,-7.8,0),(IX+.5,-4.,.1))],'dark')
def stool():
    lathe('st_foot',rprof(.2,.02,.008,3),(0,0,0),'bronze'); tube('st_leg',[(0,0,.02),(0,0,.66)],.02,'bronze','furn'); lathe('st_ring',rprof(.16,.015,.006,3),(0,0,.28),'bronze'); lathe('st_seat',rprof(.2,.085,.035),(0,0,.66),'leather')
for y in (-7.3,-6.4,-5.5,-4.6): place(made(stool),IX+1.05,y)
for y in (-7.,-5.9,-4.8): ball('pend_k',(IX,y,2.15),.06,'globe'); tube('cord_k',[(IX,y,2.2),(IX,y,HP)],.004,'dark','furn',6)
carve([o for o in GR['arch'] if o.name.startswith('island') and 'kick' not in o.name][-1],(IX-.43,-5.56,.73),(IX-.07,-4.94,.95)); place(made(k_sink,.62,.36,.2),IX-.25,-5.25,0,.93); place(made(k_tap),IX+.03,-5.25,math.pi,.93); place(made(k_soap),IX+.04,-5.03,math.pi,.93)
for f_,x,y,yw in ((k_books,IX+.1,-7.52,.2),(k_bread,IX+.12,-6.9,.12),(k_wine,IX-.18,-6.5,0),(k_fruitbowl,IX+.12,-5.95,0),(k_vase,IX+.05,-4.38,0),(k_towel,IX+.6,-5.05,0)): place(made(f_),x,y,yw,.93)
for f_,x,y in ((k_coffee,XW_+.31,-7.64),(k_jars,XW_+.2,-7.08),(k_hob,XW_+.37,-6.1),(k_kettle,XW_+.26,-5.9),(k_crock,XW_+.16,-5.52),(k_boards,XW_+.02,-5.2),(k_oil,XW_+.17,-4.76),(k_herbs,XW_+.2,-4.47)): place(made(f_),x,y,0,.947 if f_ is k_kettle else .94)
seams('kit_seam',XW_+.68,(-7.42,-6.79,-6.16,-5.53,-4.9),.1,.9,'y',1); seams('kit_seam',XW_+.48,(-7.42,-6.79,-6.16,-5.53,-4.9),2.35,HP,'y',1); seams('kit_oven',XW_+.71,(),0,0,'y',1,((-8.85,-8.3,1.36,1.375),(-8.85,-8.3,1.9,1.915)))
boxes('kit_oven_gap',[((XW_+.71,-8.9,1.478),(XW_+.7115,-8.25,1.486))],'steel'); boxes('kit_oven_clock',[((XW_+.71,-8.62,2.02),(XW_+.7112,-8.53,2.045))],'glow')
boxes('ph_portal',[((XW_-.3,-4.25,0),(XW_+.7,-4.2,HP)),((XW_-.3,-3.25,0),(XW_+.7,-3.2,HP))],'walnut',rot90=True)
boxes('ph_frontdoor',[((XW_+.66,-4.2,0),(XW_+.7,-3.25,3.))],'walnut',rot90=True); GR['arch'][-1].data.transform(T((5.88,-3.25,0))@Matrix.Rotation(math.radians(78),4,'Z')@T((-5.88,3.25,0)))   # it stands open into the living room
boxes('ph_front_glow',[((XW_-.2,-4.19,2.94),(XW_+.55,-3.26,2.96))],'glow'); boxes('ph_frontdoor_over',[((XW_+.66,-4.2,3.),(XW_+.7,-3.25,HP))],'walnut',rot90=True)

# ---------- the entrance hall: two lifts and the stair face you from the north wall; the front door is on the right, the way to the bedrooms on the left ----------
LA,LB=(1.95,3.0),(3.6,4.65); DH=2.35; XH=1.7; YN=-3.2
boxes('eh_clad',[((.36,YN-.06,0),(.54,YN,HP)),((.54,YN-.06,2.41),(1.56,YN,HP)),((1.56,YN-.06,0),(LA[0]-.06,YN,HP)),((LA[1]+.06,YN-.06,0),(LB[0]-.06,YN,HP)),((LB[1]+.06,YN-.06,0),(4.9,YN,HP)),((LA[0]-.06,YN-.06,DH+.06),(LA[1]+.06,YN,HP)),((LB[0]-.06,YN-.06,DH+.06),(LB[1]+.06,YN,HP))],'marble')
for a_,b_ in (LA,LB):
    boxes('eh_frame',[((a_-.06,YN-.09,0),(a_,YN,DH+.06)),((b_,YN-.09,0),(b_+.06,YN,DH+.06)),((a_-.06,YN-.09,DH),(b_+.06,YN,DH+.06))],'bronze'); boxes('eh_floor_no',[(((a_+b_)/2-.13,YN-.075,DH+.12),((a_+b_)/2+.13,YN-.06,DH+.2))],'glow')
stairwell(.6,1.5,YN,1.7,HP,phalf,True)
boxes('eh_art',[((4.8,-7.2,1.),(4.84,-5.6,2.35))],'dark','furn'); boxes('eh_art_c',[((4.794,-7.16,1.04),(4.8,-5.64,2.31))],'canvas','furn')
for cy_,cz_,r_,m_ in ((-6.62,1.6,.42,'art'),(-6.08,1.86,.27,'walnut')): lathe('eh_art_d',[(r_,0),(r_,.004)],(0,0,0),m_); GR['furn'][-1].data.transform(T((4.79,cy_,cz_))@Matrix.Rotation(-math.pi/2,4,'Y'))
boxes('eh_call',[((3.24,YN-.07,1.),(3.36,YN-.06,1.3))],'bronze'); boxes('eh_call_lit',[((3.28,YN-.075,1.2),(3.32,YN-.07,1.24))],'glow')
boxes('eh_doors_b',[((LB[0],YN-.04,0),((LB[0]+LB[1])/2-.006,YN-.01,DH)),(((LB[0]+LB[1])/2+.006,YN-.04,0),(LB[1],YN-.01,DH))],'bronze')
boxes('eh_car_floor',[((LA[0],YN,0),(LA[1],-1.5,.03))],'marble'); boxes('eh_car_back',[((LA[0],-1.56,0),(LA[1],-1.5,1.02))],'walnut',rot90=True); boxes('eh_car_mir',[((LA[0],-1.56,1.02),(LA[1],-1.5,DH))],'mirror')
boxes('eh_car_sides',[((LA[0],YN+.06,0),(LA[0]+.04,-1.5,DH)),((LA[1]-.04,YN+.06,0),(LA[1],-1.5,DH))],'walnut',rot90=True); boxes('eh_car_light',[((LA[0]+.1,-3.,DH-.02),(LA[1]-.1,-1.7,DH))],'glow'); tube('eh_car_rail',[(LA[0]+.12,-1.66,.95),(LA[1]-.12,-1.66,.95)],.018,'bronze','furn',8)
boxes('eh_east',[((4.84,-9.1,0),(4.9,-4.25,HP))],'walnut',rot90=True); boxes('eh_rug',[((2.4,-10.4,.016),(4.2,-5.,.03))],'rug','furn')
boxes('eh_console',[((XH,-8.6,.74),(XH+.44,-6.8,.8))],'walnut','furn',bev=.006); boxes('eh_console_legs',[((XH+.06,y,0),(XH+.1,y+.04,.74)) for y in (-8.56,-6.88)],'bronze','furn')
for y in (-8.38,-7.02): lathe('eh_lamp_base',[(.05,0),(.03,.04),(.012,.06),(.012,.3)],(XH+.22,y,.8),'bronze',seg=20); lathe('eh_lamp',[(.1,0),(.13,.22)],(XH+.22,y,1.08),'lampsh',seg=32)
for r_,m_,d_ in ((.56,'halo',.02),(.52,'mirror',.035)): lathe('eh_mirror',[(r_,0),(r_,.012)],(0,0,0),m_,seg=64); GR['furn'][-1].data.transform(T((XH+d_,-7.7,1.75))@Matrix.Rotation(math.pi/2,4,'Y'))
boxes('eh_bench',[((4.32,-8.6,.2),(4.82,-6.9,.44))],'sandf','furn',bev=.045); boxes('eh_bench_legs',[((4.38,y,0),(4.76,y+.03,.2)) for y in (-8.54,-6.99)],'bronze','furn'); place(made(olive),3.3,-12.3,2.2,0,1.3)
for y in (-8.6,-7.4,-6.2): ball('eh_pend',(3.3,y,2.75),.08,'globe'); tube('eh_cord',[(3.3,y,2.82),(3.3,y,HP)],.004,'dark','furn',6)

# ---------- walls of the private side ----------
g3=GV(1.6)-.12; g2=GV(4.3)-.12; g1=GV(10.26)-.12
boxes('pv_walls',[((1.58,-g3,0),(1.7,-4.6,HP)),((-4.36,-g2,0),(-4.24,-4.6,HP)),((-10.32,-g1,0),(-10.2,-4.55,HP)),((-10.32,-3.25,0),(-10.2,-.15,HP)),
    ((-2.95,-4.72,0),(1.58,-4.6,HP)),((-8.85,-4.72,0),(-4.36,-4.6,HP)),((-3.07,-7.5,0),(-2.95,-4.6,HP)),((-8.97,-7.5,0),(-8.85,-4.6,HP)),((-3.07,-7.62,0),(1.58,-7.5,HP)),((-8.97,-7.62,0),(-4.36,-7.5,HP))],'wall')
boxes('pv_doors',[((-10.3,-4.55,0),(-9.4,-4.5,2.7)),((-3.05,-5.6,0),(-3.,-4.75,2.7)),((-8.95,-5.6,0),(-8.9,-4.75,2.7))],'walnut','furn',rot90=True)
boxes('pv_runner',[((-9.6,-4.35,.016),(1.2,-3.55,.03))],'rug','furn')
for x in (-8.,-5.6): boxes('pv_art',[((x-.6,-4.64+.04,1.2),(x+.6,-4.6+.035,2.2))],'canvas','furn')

# ---------- pieces used in more than one bedroom. Each is built with its back on the line y=0, facing +y ----------
rs=random.Random(31)
for i,c_ in enumerate(((.78,.75,.70),(.12,.13,.15),(.45,.36,.28),(.30,.34,.30),(.60,.52,.44),(.20,.16,.14))): IM[f'cloth{i}']=simple(f'su_cloth{i}',c_,.9)
def wardrobe(n,w=1.2,top=2.6):
    X=np.arange(n+1)*w; ZS=(.02,.5,1.0,2.1,top-.05); boxes('wd_back',[((0,0,0),(n*w,.02,top))],'dark','furn'); boxes('wd_frame',[((x-.02,0,0),(x+.02,.6,top)) for x in X]+[((0,0,z),(n*w,.6,z+.035)) for z in ZS],'walnut','furn',rot90=True)
    boxes('wd_led',[((.03,.05,z-.012),(n*w-.03,.08,z-.004)) for z in ZS[2:]],'glow','furn'); boxes('wd_rail',[((.03,.3,1.97),(n*w-.03,.32,1.99))],'bronze','furn'); CL={f'cloth{i}':[] for i in range(6)}
    for x0 in X[:-1]:
        x=x0+.08
        while x<x0+w-.1 and rs.random()<.94: w_=rs.uniform(.035,.07); CL[f'cloth{rs.randrange(6)}'].append(((x,.08,1.97-rs.uniform(.6,.9)),(x+w_,.52,1.95))); x+=w_+.012
        for z in (.535,2.135): CL[f'cloth{rs.randrange(6)}']+=[((x0+.1+i*.36,.1,z),(x0+.4+i*.36,.5,z+rs.uniform(.08,.26))) for i in range(rs.randint(0,3))]
    for m_,L_ in CL.items(): (L_ and boxes('wd_clothes',L_,m_,'furn',bev=.008))
def vanity(L_=3.,n=2):   # a stone basin counter on the wall, round mirrors with a halo
    boxes('vn_top',[((-L_/2,0,.52),(L_/2,.6,.84))],'marble','furn',bev=.012); boxes('vn_shelf',[((-L_/2+.1,.04,.2),(L_/2-.1,.54,.24))],'walnut','furn'); boxes('vn_towels',[((-.3,.1,.24),(.3,.44,.24+.045*i)) for i in range(1,5)],'towel','furn',bev=.012)
    for x in ([0.] if n==1 else [-L_*.27,L_*.27]):
        lathe('vn_basin',[(.1,0),(.2,.02),(.24,.11),(.235,.13),(.215,.13),(.2,.06),(.0005,.04)],(x,.3,.84),'ivory',seg=48); tube('vn_tap',[(x,.07,.84),(x,.07,1.12),(x,.2,1.14)],.012,'bronze','furn',8)
        for r_,m_,d_ in ((.45,'halo',.02),(.41,'mirror',.035)): lathe('vn_mirror',[(r_,0),(r_,.012)],(0,0,0),m_,seg=64); GR['furn'][-1].data.transform(T((x,d_,1.62))@Matrix.Rotation(-math.pi/2,4,'X'))
def shower(w,d):   # a glass box in a corner, with a stone floor and a rain head
    boxes('sh_floor',[((0,0,.016),(w,d,.03))],'marble','furn'); lathe('sh_rain',[(.2,0),(.2,.015)],(w/2,d/2,2.3),'bronze',seg=40); tube('sh_arm',[(w/2,d/2,2.315),(w/2,d/2,2.5),(w/2,.02,2.5)],.012,'bronze','furn',8); boxes('sh_bench',[((.1,.02,0),(w-.1,.36,.44))],'marble','furn',bev=.01)
def wcp(): box('wc_pan',(-.19,.12,.16),(.19,.66,.42),'ivory','furn',bev=.09,seg=5); boxes('wc_plate',[((-.13,0,.95),(.13,.012,1.1))],'bronze','furn')
def bed2(throw='rust',art=True):   # a guest bed with its headboard, two hanging lamps and a bench
    boxes('gb_head',[((x+.01,.0,.3),(x+.5,.12,1.4)) for x in np.arange(-1.75,1.7,.5)],'sandf','furn',bev=.035); boxes('gb_base',[((-1.05,.12,.1),(1.05,2.3,.3))],'walnut','furn',bev=.01); boxes('gb_kick',[((-.95,.2,0),(.95,2.2,.1))],'dark','furn')
    box('gb_matt',(-1.,.14,.3),(1.,2.26,.56),'ivory','furn',bev=.07,seg=5); box('gb_duvet',(-1.04,.95,.5),(1.04,2.3,.66),'sandf','furn',bev=.06,seg=5); box('gb_fold',(-1.04,.85,.6),(1.04,1.15,.7),'ivory','furn',bev=.045,seg=4); box('gb_throw',(-.9,1.75,.655),(.9,2.24,.7),throw,'furn',bev=.02,seg=3)
    for x,s_,m_,z_ in ((-.55,.29,'ivory',.81),(.55,.29,'ivory',.81),(-.48,.24,'sandf',.77),(.48,.24,'sandf',.77),(0,.19,throw,.73)): pillow('pillow',Vector((x,.3+(0 if s_>.27 else .2 if s_>.22 else .36),z_)),math.pi/2,math.radians(66),s_,m_)
    boxes('gb_night',[((s_*1.42-.26,.02,.3),(s_*1.42+.26,.48,.5)) for s_ in (-1,1)],'walnut','furn',bev=.008)
    for s_ in (-1,1): ball('gb_pend',(s_*1.42,.26,1.12),.065,'globe'); tube('gb_cord',[(s_*1.42,.26,1.18),(s_*1.42,.26,H-.04)],.004,'dark','furn',6)
    boxes('gb_bench',[((-.8,2.5,.2),(.8,2.92,.44))],'leather','furn',bev=.045); boxes('gb_bench_legs',[((x,2.54,0),(x+.03,2.88,.2)) for x in (-.75,.72)],'bronze','furn'); boxes('gb_rug',[((-1.85,.7,.016),(1.85,3.25,.03))],'rug','furn')

# ---------- two guest suites: each a bedroom at the south glass and a bathroom behind it ----------
for x0,x1,th in ((-2.95,1.58,'rust'),(-8.85,-4.36,'grey')):
    c_=(x0+x1)/2; place(made(bed2,th),c_-.35,-7.62,math.pi); place(made(wardrobe,3,1.1),x1,-11.95,math.pi/2)
    place(made(tub,'boucle'),x0+.1,-11.2,.7); place(made(vanity,2.2,1),x0+1.4,-4.72,math.pi); place(made(shower,1.5,2.6),x1-.02,-4.74,math.pi); place(made(wcp),x0+.55,-7.5,0.)
    o=bxs('sh_glass',[((x1-1.56,-7.45,0),(x1-1.53,-4.74,2.3))],skyglass,phalf); o.visible_shadow=False
# ---------- the study, off the corridor, against the wall between the homes ----------
boxes('st_shelf',[((x-.02,-.5,0),(x+.02,-.15,2.6)) for x in np.arange(-10.1,-5.2,1.2)]+[((-10.1,-.5,z),(-5.3,-.15,z+.035)) for z in (.02,.5,.95,1.4,1.85,2.3)],'walnut','furn',rot90=True); BK_={'ivory':[],'clay':[],'dark':[],'canvas':[],'walnut':[]}
for x0 in np.arange(-10.1,-5.8,1.2):
    for z in (.02,.5,.95,1.4,1.85):
        x=x0+.08+rs.uniform(0,.3)
        while x<x0+1.08 and rs.random()<.9: w_=rs.uniform(.025,.06); BK_[rs.choice(list(BK_))].append(((x,-.42,z+.035),(x+w_,-.2,z+.035+rs.uniform(.2,.32)))); x+=w_+.003
for m_,L_ in BK_.items(): (L_ and boxes('st_books',L_,m_,'furn',bev=.002))
boxes('st_desk',[((-8.8,-2.4,.72),(-6.8,-1.6,.76))],'walnut','furn',bev=.006); boxes('st_desk_legs',[((x,-2.35,0),(x+.03,-1.65,.72)) for x in (-8.7,-6.93)],'bronze','furn'); place(made(dchair,'leather'),-7.8,-1.25,-math.pi/2); lathe('st_lamp',[(.07,0),(.09,.02),(.05,.12),(.03,.3)],(-7.1,-1.9,.76),'bronze'); lathe('st_shade',[(.15,0),(.115,.2),(.113,.2),(.148,0)],(-7.1,-1.9,1.02),'lampsh')

# ---------- the primary suite: the bed looks west, to the bay and the sunset; dressing and bath behind its wall ----------
CX=-7.9
def primary():
    boxes('su_bedwall',[((CX-.036,y,0),(CX,y+.042,HP)) for y in np.arange(-3.2,3.17,.058)],'walnut',rot90=True)
    boxes('su_headboard',[((CX-.16,y+.01,.32),(CX-.036,y+.5,1.55)) for y in np.arange(-2.5,2.4,.5)],'sandf','furn',bev=.035)   # channelled upholstery
    boxes('su_bed_base',[((-10.45,-1.22,.1),(CX-.16,1.22,.32))],'walnut','furn',bev=.01); boxes('su_bed_kick',[((-10.3,-1.1,0),(CX-.3,1.1,.1))],'dark','furn')
    box('su_mattress',(-10.4,-1.12,.32),(CX-.18,1.12,.58),'ivory','furn',bev=.07,seg=5); box('su_duvet',(-10.43,-1.16,.5),(-9.0,1.16,.66),'sandf','furn',bev=.06,seg=5); box('su_fold',(-9.12,-1.16,.6),(-8.8,1.16,.7),'ivory','furn',bev=.045,seg=4)
    for y,s_,m_,z_ in ((-.62,.3,'ivory',.82),(.62,.3,'ivory',.82),(-.55,.25,'sandf',.78),(.55,.25,'sandf',.78),(0,.2,'rust',.74)): pillow('pillow',Vector((CX-.34-(0 if s_>.27 else .2 if s_>.22 else .36),y,z_)),math.pi,math.radians(66),s_,m_)
    box('su_throw',(-10.38,-.95,.655),(-9.85,.95,.7),'rust','furn',bev=.02,seg=3)
    boxes('su_night',[((CX-.56,s_*1.5-.3,.3),(CX-.04,s_*1.5+.3,.5)) for s_ in (-1,1)],'walnut','furn',bev=.008)
    for s_ in (-1,1): ball('su_pend',(CX-.3,s_*1.5,1.18),.075,'globe'); tube('su_cord',[(CX-.3,s_*1.5,1.25),(CX-.3,s_*1.5,HP)],.004,'dark','furn',6); boxes('su_book',[((CX-.5,s_*1.5-.14,.5),(CX-.26,s_*1.5+.06,.53))],'clay','furn',bev=.003)
    boxes('su_bench',[((-11.15,-.9,.2),(-10.7,.9,.44))],'leather','furn',bev=.045); boxes('su_bench_legs',[((-11.1,y,0),(-10.75,y+.03,.2)) for y in (-.85,.82)],'bronze','furn')
    for sy in (-1,1): place(made(tub,'boucle'),-13.5,sy*1.35,math.atan2(-sy*1.35,1.3))
    lathe('su_table',rprof(.3,.42,.02),(-13.9,0,0),'trav',seg=48); lathe('su_table_vase',[(.04,0),(.06,.03),(.065,.12),(.03,.17),(.03,.20),(.024,.20),(.0005,.18)],(-13.9,0,.42),'clay')
    lathe('su_fl_foot',rprof(.15,.025,.008,3),(-14.6,2.6,0),'bronze'); tube('su_fl_pole',[(-14.6,2.6,.02),(-14.6,2.6,.8),(-14.6,2.6,1.52)],.009,'bronze','furn'); lathe('su_fl_shade',[(.21,0),(.17,.3),(.168,.3),(.208,0)],(-14.6,2.6,1.42),'lampsh')
PRM=made(primary); shift(PRM,-6.2,-5.2); uvbox(shell_loft('su_rug',[(oval(3.8,3.4,2.3,72)+np.array([-17.2,-5.2]),.017)],IM['rug'],cap1=True))
CP=oval(3.2,3.7,2.5,72)+np.array([-17.4,-5.2])   # a walnut canopy floating under the ceiling, light spilling over its edge
uvbox(loft('su_canopy',[(CP,HP-.34),(CP,HP-.28)],IM['walnut'],phalf,cap0=True,cap1=True,smooth=False)); loft('su_canopy_light',[(off(CP,-.35),HP-.275),(off(CP,-.04),HP-.275)],IM['canopy'],phalf,smooth=False)
boxes('su_headwall',[((-14.1,-8.4,0),(-13.94,-2.,HP))],'marble'); place(made(olive),-18.1,-8.3,1.79,0,1.25)
boxes('su_art',[((-19.6,-.2,1.05),(-16.6,-.15,2.75))],'dark','furn'); boxes('su_art_c',[((-19.55,-.207,1.1),(-16.65,-.2,2.7))],'canvas','furn')   # a large picture on the wall behind you when you look at the bed
for cx_,cz_,r_,m_ in ((-18.6,1.75,.55,'rust'),(-17.6,2.05,.36,'walnut')): lathe('su_art_d',[(r_,0),(r_,.004)],(0,0,0),m_); GR['furn'][-1].data.transform(T((cx_,-.209,cz_))@Matrix.Rotation(math.pi/2,4,'X'))
place(made(wardrobe,3,1.15),-10.42,-.16,math.pi); boxes('dr_bench',[((-13.,-2.5,.2),(-11.4,-2.05,.44))],'sandf','furn',bev=.045); boxes('dr_bench_legs',[((x,-2.45,0),(x+.03,-2.1,.2)) for x in (-12.95,-11.48)],'bronze','furn'); boxes('dr_rug',[((-13.4,-3.,.016),(-10.9,-1.,.03))],'rug','furn')
place(made(vanity,3.),-13.94,-6.7,-math.pi/2)
o=bxs('su_shower_glass',[((-11.9,-7.4,0),(-11.87,-4.75,2.4)),((-11.87,-7.4,0),(-10.32,-7.37,2.4))],skyglass,phalf); o.visible_shadow=False; place(made(shower,2.6,1.5),-10.34,-7.36,math.pi/2)
TB=np.array([-12.2,-9.75]); tb=lambda a_,b_: oval(a_,b_,2.4,56)+TB
shell_loft('su_tub_island',[(tb(1.6,1.15),.016),(tb(1.6,1.15),.09)],mar,cap1=True,smooth=False)
shell_loft('su_tub',[(tb(.86,.36),.09),(tb(.99,.44),.17),(tb(1.05,.49),.62),(tb(1.04,.48),.68),(tb(.96,.41),.68),(tb(.93,.38),.62),(tb(.82,.29),.25)],IM['ivory'],cap0=True,cap1=True)
tube('su_tub_tap',[(-11.,-9.25,.09),(-11.,-9.25,1.08),(-11.28,-9.32,1.12),(-11.3,-9.33,1.05)],.02,'bronze','furn',10); boxes('su_tub_tray',[((-12.55,-10.28,.685),(-12.3,-9.25,.705))],'walnut','furn',bev=.004)
for x,y in ((-12.42,-9.5),(-12.44,-9.7),(-12.4,-9.98)): lathe('su_candle',[(.028,0),(.028,.09)],(x,y,.705),'ivory',seg=16); ball('su_flame',(x,y,.815),.012,'flame')
lathe('su_stool',rprof(.2,.46,.02),(-13.72,-10.87,.0),'trav',seg=40); boxes('su_stool_towel',[((-13.87,-11.,.46),(-13.57,-10.74,.46+.04*i)) for i in range(1,4)],'towel','furn',bev=.012); place(made(olive),-10.95,-11.4,1.65,0,1.1)
place(made(wcp),-10.34,-8.5,math.pi/2)

# ---------- light ----------
SP=((DX-1,DY,260),(DX+1,DY,260),(IX,-7.,220),(IX,-4.9,220),(LX,LY-.4,300),(LX-1.9,LY-2.9,170),(LX+1.9,LY-2.9,170),(LX-3.4,-1.,240),(LX,-1.,200),(LX+3.4,-1.,240),(XW_+1.6,-6.1,200),(11.6,-7.6,150),(11.,-2.4,170),(19.6,-3.,130),(7.4,-2.,200),
    (3.3,-4.1,280),(3.3,-6.6,300),(3.3,-10.6,220),(2.4,-7.7,150),(-1.2,-3.9,170),(-4.6,-3.9,170),(-8.4,-3.9,170),(-7.8,-1.4,240),(-1.,-6.,220),(-6.9,-6.,220),(-1.,-10.2,240),(-2.6,-12.,150),(-6.9,-10.2,240),(-8.4,-12.,150),
    (-15.3,-5.2,240),(-17.,-7.1,150),(-17.,-3.3,150),(-19.8,-5.2,170),(-12.2,-1.7,260),(-12.9,-6.7,280),(-12.2,-9.7,300),(-11.1,-6.,180),(-12.4,-3.9,150),(-18.6,-1.3,170),(-17.6,-1.3,170),(3.3,-8.6,200),(4.1,-6.4,170),(-13.2,-5.9,170),(-13.2,-7.5,170))
for x,y,pw in SP: spot(x,y,pw,z=HP-.03 if ((x-TC[0])/4.7)**2+((y-TC[1])/4.1)**2>1 else HP+.45)
area(phalf,(TC[0],TC[1],HP+.42),5.,150,W); area(phalf,(-16.8,-5.2,HP-.5),4.,120,W); area(phalf,(-3.9,-10.4,HP-.2),4.,130,W); area(phalf,(8.4,-8.,HP-.2),4.,120,W); bm=bmesh.new()
for x,y,_ in SP: bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.045,matrix=T((x,y,HP+.497 if ((x-TC[0])/4.7)**2+((y-TC[1])/4.1)**2<1 else HP-.003))@Matrix.Rotation(math.pi,4,'X'))
obj('ph_downlights',bm,down,phalf)

# ---------- the terrace: each home has its own pool at the ocean end, sun beds, a fire bowl on the south side, day beds on the bay side ----------
wat,q=new('ph_water'); ge=q.n('ShaderNodeNewGeometry'); wn1=q.n('ShaderNodeTexNoise'); wn1.inputs['Scale'].default_value=1.3; wn1.inputs['Detail'].default_value=2; q.L.new(ge.outputs['Position'],wn1.inputs['Vector']); wn2=q.n('ShaderNodeTexNoise'); wn2.inputs['Scale'].default_value=7.; wn2.inputs['Detail'].default_value=3; q.L.new(ge.outputs['Position'],wn2.inputs['Vector'])
wp=q.n('ShaderNodeVectorMath',operation='ADD'); q.L.new(ge.outputs['Position'],wp.inputs[0]); q.L.new(wn1.outputs['Color'],wp.inputs[1]); vo=q.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=3.2; q.L.new(wp.outputs[0],vo.inputs['Vector']); net=q.m('EXPONENT',q.m('MULTIPLY',vo.outputs['Distance'],-5.))
em=q.n('ShaderNodeEmission'); q.L.new(q.mix(q.m('MULTIPLY_ADD',net,.35,q.m('MULTIPLY',wn1.outputs[0],.3)),(.02,.42,.50,1),(.30,.86,.84,1)),em.inputs[0]); em.inputs[1].default_value=.75
bu=q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.05; q.L.new(q.m('ADD',wn2.outputs[0],q.m('MULTIPLY',wn1.outputs[0],1.5)),bu.inputs['Height']); gl_=q.n('ShaderNodeBsdfGlossy'); gl_.inputs['Roughness'].default_value=.015; q.L.new(bu.outputs[0],gl_.inputs['Normal'])
dt=q.n('ShaderNodeVectorMath',operation='DOT_PRODUCT'); q.L.new(ge.outputs['Incoming'],dt.inputs[0]); q.L.new(bu.outputs[0],dt.inputs[1]); fr=q.m('MULTIPLY_ADD',q.m('POWER',q.m('SUBTRACT',1.,q.m('ABSOLUTE',dt.outputs['Value'])),4.),.94,.04)
mx=q.n('ShaderNodeMixShader'); q.L.new(fr,mx.inputs[0]); q.L.new(em.outputs[0],mx.inputs[1]); q.L.new(gl_.outputs[0],mx.inputs[2]); finish(wat,mx.outputs[0],0)
idx=[i%NP for i in range(-23,0)]; PI_,PO_=off(G,-1.2)[idx],off(E,-.5)[idx]; k=len(idx); zw=.42
def strip(n,Aq,Bq,za,zb_,m,uv=True):
    me=bpy.data.meshes.new(n); me.from_pydata([(*p,za) for p in Aq]+[(*p,zb_) for p in Bq],[],[(i,i+1,k+i+1,k+i) for i in range(k-1)]); me.materials.append(m); o=bpy.data.objects.new(n,me); phalf.objects.link(o); return uvbox(o) if uv else o
strip('tp_water',PI_,PO_,zw,zw,wat,False); cin=off(G,-1.6)[idx]
strip('tp_wall',cin,cin,0.,zw+.05,IM['trav']); strip('tp_cope',cin,PI_,zw+.05,zw+.05,IM['trav'])
bm=bmesh.new()
for e in (0,-1): wall(bm,cin[e],PO_[e],.35,0,zw+.05)
add('tp_end',bm,'trav','arch')
def sunbed():
    boxes('sb_frame',[((-1.02,-.37,.2),(1.02,-.31,.27)),((-1.02,.31,.2),(1.02,.37,.27))]+[((x,-.37,.2),(x+.07,.37,.25)) for x in np.arange(-1.,1.,.16)]+[((x,y,0),(x+.06,y+.06,.2)) for x in (-.96,.9) for y in (-.35,.29)],'teak','furn')
    boxes('sb_pad',[((-.98,-.33,.27),(.42,.33,.4))],'ivory','furn',bev=.045); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=T((.7,0,.52))@Matrix.Rotation(-.6,4,'Y')@Matrix.Diagonal((.66,.66,.13,1))); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.045,segments=3,affect='EDGES'); add('sb_back',bm,'ivory','furn',True)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=20,radius1=.07,radius2=.07,depth=.5,matrix=T((-.7,0,.47))@Matrix.Rotation(math.pi/2,4,'X')); add('sb_towel',bm,'sandf','furn',True)
    lathe('sb_table',rprof(.2,.42,.02),(-.2,.72,0),'trav',seg=40); lathe('sb_glass',[(.035,0),(.04,.11),(.036,.11),(.03,.01)],(-.2,.72,.42),'ivory',seg=20)
for x,y,yaw in ((20.8,-8.2,2.7),(19.2,-10.1,2.55),(-24.9,-3.4,-.1),(-24.6,-5.6,-.25)): place(made(sunbed),x,y,yaw)   # two beds by the pool, facing the water
lathe('fire_bowl',[(.25,0),(.55,.12),(.68,.36),(.66,.4),(.6,.38),(.5,.3),(.0005,.28)],(6.,-15.9,0),'ceil'); lathe('fire_top',[(.5,0),(.5,.02)],(6.,-15.9,.3),'flame')
l=bpy.data.lights.new('fire','POINT'); l.energy=120; l.color=(1,.45,.15); l.shadow_soft_size=.3; o=bpy.data.objects.new('fire',l); o.location=(6.,-15.9,.8); phalf.objects.link(o)
for x,y,rz in ((3.2,-15.,-1.57),(8.2,-16.9,1.57),(-9.,-15.4,0.),(-19.,-12.6,-.6)): inst(seat,T((x,y,.02))@Matrix.Rotation(rz,4,'Z'),phalf)
for x,y,s_ in ((10.2,-16.3,1.5),(13.3,-13.7,1.4),(-.5,-16.6,1.5),(-6.,-16.4,1.4),(-13.5,-14.9,1.4),(-22.6,-9.6,1.4)): place(made(olive),x,y,x,0,s_)
for v in GR.values():
    for o in v: S.collection.objects.unlink(o); phalf.objects.link(o)

# ---------- the north home: the same plan, its own materials ----------
oakp=tinted(RM['oak'],(1.,.93,.82)); SW={'walnut':oakp,'boucle':tinted(RM['boucle'],(.075,.17,.36)),'leather':simple('n_leather',(.30,.17,.055),.45,nscale=40,namt=.05),'sandf':tinted(RM['boucle'],(.60,.66,.68)),'rust':tinted(RM['boucle'],(.72,.47,.16)),'grey':tinted(RM['boucle'],(.72,.47,.16)),'rug':tinted(IM['rug'],(.82,.88,.92)),'canvas':IM['canvas']}
SWN={IM[k_].name:m_ for k_,m_ in SW.items()}
for o in list(phalf.objects):
    o2=o.copy(); phalf_n.objects.link(o2)
    if o.type=='MESH':
        o2.data=o.data.copy()
        for i_,m_ in enumerate(o2.data.materials):
            if m_ and m_.name in SWN: o2.data.materials[i_]=SWN[m_.name]
Q_=[p_ for p_ in off(P1,-.05) if p_[1]<-1e-3]; Q_=sorted(Q_,key=lambda p_:p_[0])+[(22.3,-.16),(-22.3,-.16)]; bm=bmesh.new(); f_=bm.faces.new([bm.verts.new((*p_,.0157)) for p_ in Q_]); f_.normal_update()
if f_.normal.z<0: f_.normal_flip()
uvbox(obj('n_floor',bm,tinted(RM['floor'],(1.,.90,.76)),phalf_n))
tick('penthouse')
