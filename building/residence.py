# The bridge residence: the top floor of the upper bridge (level 40), right under the sky pool. This file: the main room. The bedrooms and the entrance hall at its two ends: residence_ends.py. The ocean on one side, the bay and the sunset on the other.
# Loaded with exec() by build_tower.py after penthouse.py. Local coordinates are the building's own x and y; z=0 is this floor.
resi=new_col('residence'); ZR=ZP+(FB+2)*PIT; inst(resi,T((0,0,ZR)),home); H=CH; n0={g:len(v) for g,v in GR.items()}; rr=random.Random(12)
X0,X1=XB0+1.3,XB1-1.3; YR=7.2   # the two glass walls; the end walls of the main room
ner,q=new('nero'); ge=q.n('ShaderNodeNewGeometry'); wv=q.n('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='DIAGONAL'; wv.inputs['Scale'].default_value=.2; wv.inputs['Distortion'].default_value=12; wv.inputs['Detail'].default_value=5; wv.inputs['Detail Scale'].default_value=1.4; q.L.new(ge.outputs['Position'],wv.inputs['Vector'])
nz=q.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.7; nz.inputs['Detail'].default_value=5; q.L.new(ge.outputs['Position'],nz.inputs['Vector'])
nc=q.mix(nz.outputs[0],(.012,.012,.014,1),(.035,.034,.036,1)); nc=q.mix(q.m('MULTIPLY',q.ramp(wv.outputs[0],[(0,(0,0,0)),(.475,(0,0,0)),(.5,(1,1,1)),(.525,(0,0,0)),(1,(0,0,0))]),.55),nc,(.60,.58,.54,1)); finish(ner,pbr(q,nc,.1),0)
IM.update(nero=ner,smoked=tinted(RM['floor'],(.50,.41,.35)),charcoal=tinted(RM['wall'],(.34,.33,.32)),forest=tinted(RM['boucle'],(.17,.27,.20)),ledsoft=emis('rs_led',(1,.66,.36),3.2),slatglow=emis('rs_slatglow',(1,.64,.34),4.),ringm=emis('rs_ring',(1,.74,.5),2.4))

# ---------- shell ----------
boxes('rs_floor',[((X0,-YB,0),(X1,YB,.02))],'smoked'); boxes('rs_ceil',[((X0,-YB,CH-.035),(X1,YB,CH-.03))],'ceil')
boxes('rs_ends',[((X0,-YR-.1,0),(.5,-YR+.1,CH)),((2.3,-YR-.1,0),(X1,-YR+.1,CH)),((.5,-YR-.1,2.75),(2.3,-YR+.1,CH)),((X0,YR-.1,0),(-1.1,YR+.1,CH)),((1.1,YR-.1,0),(X1,YR+.1,CH)),((-1.1,YR-.1,2.75),(1.1,YR+.1,CH))],'charcoal')   # an opening to the primary suite in the library, and one to the entrance hall
boxes('rs_portal',[((x-.04,s_*YR-.14,0),(x+.04,s_*YR+.14,2.75)) for s_,xs in ((-1,(.5,2.3)),(1,(-1.1,1.1))) for x in xs]+[((a_,s_*YR-.14,2.71),(b_,s_*YR+.14,2.79)) for s_,a_,b_ in ((-1,.46,2.34),(1,-1.14,1.14))],'walnut')
boxes('rs_slats',[((X0+.05,y,CH-.16),(X1-.05,y+.04,CH-.1)) for y in np.arange(-2.2,2.2,.072)],'walnut'); boxes('rs_slat_glow',[((X0+.05,-2.2,CH-.05),(X1-.05,2.2,CH-.045))],'slatglow'); boxes('rs_slat_trim',[((X0+.05,s_*2.24-.02,CH-.17),(X1-.05,s_*2.24+.02,CH-.035)) for s_ in (-1,1)],'bronze')

# ---------- the south wall: a library ----------
SXS=(np.arange(6)*1.3-6.4,np.array([2.7,3.98]),np.array([9.1,10.38]))   # shelves on both sides of the way to the primary suite, and on both sides of the television
YS=-YR+.1; SZ=(.02,.47,.92,1.37,1.82,2.27,2.72,CH-.14)
boxes('lib_frame',[((x-.02,YS,0),(x+.02,YS+.38,CH-.04)) for SX in SXS for x in SX]+[((SX[0],YS,z),(SX[-1],YS+.38,z+.035)) for SX in SXS for z in SZ],'walnut',rot90=True)
boxes('lib_back',[((SX[0],YS,0),(SX[-1],YS+.02,CH-.04)) for SX in SXS],'dark'); boxes('lib_led',[((SX[0]+.03,YS+.03,z-.012),(SX[-1]-.03,YS+.06,z-.004)) for SX in SXS for z in SZ[1:]],'ledsoft'); BOOKS={'ivory':[],'clay':[],'dark':[],'canvas':[],'walnut':[]}
for x0,x1 in [p_ for SX in SXS for p_ in zip(SX,SX[1:])]:
    for z in SZ[:-1]:
        k=rr.random()
        if k<.55:   # a run of books, sometimes leaning
            x=x0+.06+rr.uniform(0,.25)
            while x<x1-.12 and rr.random()<.93: w_=rr.uniform(.025,.06); BOOKS[rr.choice(list(BOOKS))].append(((x,YS+.08,z+.035),(x+w_,YS+.08+rr.uniform(.17,.23),z+.035+rr.uniform(.2,.3)))); x+=w_+.003
        elif k<.75: lathe('lib_vase',[(.05,0),(.085,.03),(.105,.10),(.09,.18),(.045,.235),(.035,.27),(.047,.30),(.04,.30),(.03,.27),(.0005,.25)] if rr.random()<.5 else [(.04,0),(.06,.03),(.065,.12),(.03,.17),(.03,.20),(.024,.20),(.0005,.18)],((x0+x1)/2+rr.uniform(-.3,.3),YS+.2,z+.035),rr.choice(['clay','ivory','dark']))
        elif k<.87: s_=rr.uniform(.12,.3); BOOKS[rr.choice(['ivory','canvas'])]+=[(((x0+x1)/2-s_,YS+.07,z+.035+i*.032),((x0+x1)/2+s_*.6,YS+.3,z+.063+i*.032)) for i in range(rr.randint(2,4))]
for m_,L_ in BOOKS.items(): (L_ and boxes('lib_books',L_,m_,'furn',bev=.002))

# ---------- the middle of that wall, in front of the sofa: a slab of black marble with a large television and a long low cabinet ----------
MX=6.54; boxes('mw_slab',[((4.,YS,0),(9.08,YS+.06,CH-.04))],'nero'); boxes('mw_head',[((4.,YS,CH-.14),(9.08,YS+.38,CH-.04))],'walnut'); boxes('mw_led',[((4.05,YS+.09,CH-.152),(9.03,YS+.12,CH-.142))],'ledsoft')
boxes('mw_tv_glow',[((MX-1.05,YS+.062,z),(MX+1.05,YS+.07,z+.02)) for z in (1.08,2.19)]+[((x,YS+.062,1.08),(x+.02,YS+.07,2.21)) for x in (MX-1.07,MX+1.05)],'ledsoft','furn'); boxes('mw_tv',[((MX-1.12,YS+.085,1.02),(MX+1.12,YS+.125,2.28))],'dark','furn',bev=.004); boxes('mw_tv_screen',[((MX-1.105,YS+.1251,1.035),(MX+1.105,YS+.1262,2.265))],'tvon','furn')
boxes('mw_cab',[((4.3,YS+.06,.26),(8.78,YS+.5,.56))],'walnut','furn',bev=.004); seams('mw_cab_s',YS+.5,(5.42,6.54,7.66),.262,.558,'x',1); boxes('mw_cab_led',[((4.4,YS+.12,.246),(8.68,YS+.15,.258))],'ledsoft','furn'); boxes('mw_bar',[((MX-.55,YS+.2,.56),(MX+.55,YS+.29,.63))],'dark','furn',bev=.02)
lathe('mw_vase',[(.05,0),(.085,.03),(.105,.10),(.09,.18),(.045,.235),(.035,.27),(.047,.30),(.04,.30),(.03,.27),(.0005,.25)],(4.75,YS+.28,.56),'clay'); lathe('mw_vase2',[(.04,0),(.06,.03),(.065,.12),(.03,.17),(.03,.20),(.024,.20),(.0005,.18)],(4.98,YS+.31,.56),'ivory'); boxes('mw_books',[((8.05,YS+.16,.56),(8.42,YS+.42,.59)),((8.08,YS+.18,.59),(8.38,YS+.40,.615))],'canvas','furn',bev=.003); lathe('mw_bowl',[(.05,0),(.09,.012),(.13,.05),(.145,.085),(.138,.085),(.12,.052),(.08,.022),(.0005,.02)],(8.23,YS+.29,.615),'trav')

# ---------- the north wall: the kitchen, in black marble and walnut ----------
YN=YR-.1
boxes('kt_marble',[((4.4,YN-.02,.94),(10.4,YN,CH-.04)),((4.4,YN-.67,.9),(10.4,YN,.94))],'nero'); boxes('kt_units',[((2.,YN-.65,0),(4.4,YN,CH-.04)),((4.4,YN-.65,.1),(10.4,YN,.9)),((4.4,YN-.36,2.3),(10.4,YN,CH-.04))],'walnut',rot90=True)
boxes('kt_glow',[((4.45,YN-.34,2.27),(10.35,YN-.04,2.295))],'glow'); boxes('kt_ovens',[((2.5,YN-.66,.9),(3.2,YN-.65,2.1)),((3.3,YN-.66,.9),(4.,YN-.65,2.1))],'dark')
boxes('kt_island',[((3.4,4.15,.1),(9.2,5.35,.93))],'nero',bev=.012); boxes('kt_kick',[((3.5,4.25,0),(9.1,5.25,.1))],'dark')
for x in np.arange(4.,8.9,1.12): place(made(stool),x,3.6)
for x in (4.5,6.3,8.1): lathe('kt_pend',[(.05,0),(.05,.32),(.045,.32),(.045,.005)],(x,4.75,1.95),'bronze',seg=24); ball('kt_bulb',(x,4.75,1.97),.04,'globe'); tube('kt_cord',[(x,4.75,2.27),(x,4.75,CH-.04)],.004,'dark','furn',6)
IM.update(enamel=simple('k_enamel',(.03,.085,.055),.2)); W_=-math.pi/2   # what stands on it: kitchen_things.py
carve([o for o in GR['arch'] if o.name.startswith('kt_island')][-1],(6.69,4.80,.73),(7.31,5.16,.95)); place(made(k_sink,.62,.36,.2),7.,4.98,W_,.93); place(made(k_tap),7.,4.7,-W_,.93); place(made(k_soap),7.22,4.7,-W_,.93)
for f_,x,y,yw in ((k_books,3.82,4.98,W_+.2),(k_bread,4.42,4.7,W_+.15),(k_wine,5.0,5.02,W_),(k_fruitbowl,5.62,4.68,W_),(k_vase,8.45,4.86,0),(k_towel,6.8,4.15,W_)): place(made(f_,'ivory') if f_ is k_vase else made(f_),x,y,yw,.93)
for f_,x,d_ in ((k_coffee,4.98,.31),(k_jars,5.55,.2),(k_hob,6.5,.37),(k_kettle,6.7,.26),(k_crock,7.12,.16),(k_boards,7.45,.02),(k_oil,8.05,.17),(k_herbs,8.5,.2)): place(made(f_,'enamel') if f_ is k_hob else made(f_),x,YN-d_,W_,.947 if f_ is k_kettle else .94)
seams('kt_seam',YN-.65,(5.2,6.,6.8,7.6,8.4,9.2),.1,.9,'x',-1); seams('kt_seam',YN-.36,(5.2,6.,6.8,7.6,8.4,9.2),2.3,CH-.04,'x',-1); seams('kt_seam',YN-.65,(2.45,3.25,4.05),0,CH-.04,'x',-1); seams('kt_oven',YN-.66,(),0,0,'x',-1,tuple((a_,a_+.6,z,z+.015) for a_ in (2.55,3.35) for z in (1.36,1.9)))
boxes('kt_oven_gap',[((a_,YN-.6615,1.478),(a_+.7,YN-.66,1.486)) for a_ in (2.5,3.3)],'steel'); boxes('kt_oven_clock',[((a_+.3,YN-.6612,2.02),(a_+.4,YN-.66,2.045)) for a_ in (2.5,3.3)],'glow')
boxes('rs_art',[((-6.,YN-.045,1.0),(-3.8,YN-.01,2.5))],'dark','furn'); boxes('rs_art_c',[((-5.96,YN-.052,1.04),(-3.84,YN-.045,2.46))],'canvas','furn')
for cx_,cz_,r_,m_ in ((-5.3,1.6,.42,'art'),(-4.55,1.95,.3,'walnut')): lathe('rs_art_d',[(r_,0),(r_,.004)],(0,0,0),m_); GR['furn'][-1].data.transform(T((cx_,YN-.054,cz_))@Matrix.Rotation(math.pi/2,4,'X'))

# ---------- living, on the ocean side: a deep green sofa with a chaise, facing the television, the sea on its left hand and the kitchen behind it ----------
def sofa_s(L=3.9,n=4,fab='forest'):
    h=L/2; k=L/n
    box('sf_plinth',(-h+.06,-.42,.02),(h-.06,.48,.1),'dark','furn'); box('sf_base',(-h,-.5,.08),(h,.55,.26),fab,'furn',bev=.07,seg=5)
    for i in range(n):
        a_=-h+i*k+.008; b_=a_+k-.016
        def f(co,a_=a_,b_=b_):
            u=(co.x-a_)/(b_-a_)*2-1; v=(co.y+.11)/.41*2-1; co=co.copy()
            if co.z>.34: co.z+=.04*max(0,1-u**4)*max(0,1-v**4)
            return co
        box('sf_seat',(a_,-.52,.24),(b_,.3,.44),fab,'furn',bev=.07,cuts=14,seg=5,warp=f); box('sf_backc',(a_,.2,.4),(b_,.5,.84),fab,'furn',bev=.1,seg=6)
    box('sf_arm',(-h-.03,-.5,.2),(-h+.2,.55,.6),fab,'furn',bev=.08,seg=5); box('sf_chaise_b',(h-1.1,-1.75,.08),(h,-.45,.26),fab,'furn',bev=.07,seg=5); box('sf_chaise',(h-1.08,-1.77,.24),(h-.02,-.5,.44),fab,'furn',bev=.07,seg=5)
    for x,s_,m_ in ((-1.6,.24,'sandf'),(-1.25,.2,'rust'),(.2,.22,'ivory'),(1.3,.24,'sandf'),(1.62,.19,'leather')): pillow('pillow',Vector((x if abs(x)<1 else x+math.copysign(1,x)*(h-1.95),.1,.68 if s_>.21 else .64)),-math.pi/2,math.radians(72),s_,m_)
SX_,SY_=MX,-1.7; place(made(sofa_s),SX_,SY_,0)
boxes('rs_rug',[((SX_-2.9,SY_-4.4,.02),(SX_+2.9,SY_-.2,.034))],'rug','furn')
for (x,y,r,h) in ((SX_-.5,SY_-1.9,.55,.31),(SX_+.4,SY_-2.55,.36,.4),(SX_+.72,SY_-2.05,.24,.47)): lathe('rs_table',rprof(r,.07,.02),(x,y,h-.07),'trav',seg=80); lathe('rs_table_leg',rprof(r*.5,h-.08,.02),(x,y,.034),'trav',seg=48)
lathe('rs_bowl',[(.05,0),(.09,.012),(.13,.05),(.145,.085),(.138,.085),(.12,.052),(.08,.022),(.0005,.02)],(SX_-.42,SY_-1.95,.31),'dark'); boxes('rs_book',[((SX_-.85,SY_-1.9,.31),(SX_-.62,SY_-1.58,.34))],'clay','furn',bev=.003)
for y,yw in ((SY_-1.5,-.12),(SY_-3.05,.12)): place(made(tub,'leather'),SX_-2.7,y,yw)   # the two chairs look across the rug to the sea
boxes('rs_console',[((SX_-1.6,SY_+.66,.72),(SX_+1.6,SY_+1.,.77))],'walnut','furn',bev=.006); boxes('rs_console_legs',[((x,SY_+.69,0),(x+.03,SY_+.97,.72)) for x in (SX_-1.45,SX_+1.42)],'bronze','furn')
lathe('rs_tl_base',[(.07,0),(.09,.02),(.05,.12),(.03,.3)],(SX_+1.15,SY_+.83,.77),'bronze'); lathe('rs_tl_shade',[(.17,0),(.13,.24),(.128,.24),(.168,0)],(SX_+1.15,SY_+.83,1.05),'lampsh'); lathe('rs_vase',[(.05,0),(.085,.03),(.105,.10),(.09,.18),(.045,.235),(.035,.27),(.047,.30),(.04,.30),(.03,.27),(.0005,.25)],(SX_-1.0,SY_+.83,.77),'ivory')
floorlamp(9.7,-5.4)
def daybed():
    boxes('rs_db_frame',[((6.12,2.42,.16),(7.88,5.3,.24)),((6.12,5.18,.24),(7.88,5.3,.78))]+[((x,y,0),(x+.05,y+.05,.16)) for x in (6.2,7.75) for y in (2.5,5.2)],'walnut','furn',bev=.008)   # a daybed by the glass: walnut frame, deep cushion, bolsters, a throw
    box('rs_db_pad',(6.17,2.47,.24),(7.83,5.16,.43),'sandf','furn',bev=.075,seg=5)
    for y in (2.72,4.98): bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=.115,radius2=.115,depth=1.5,matrix=T((7.,y,.545))@Matrix.Rotation(math.pi/2,4,'Y')); add('rs_db_bolster',bm,'forest','furn',True)
    for x,s_,m_,yw in ((6.55,.24,'ivory',1.45),(7.05,.21,'rust',1.7),(7.5,.23,'forest',1.5)): pillow('pillow',Vector((x,5.02,.62)),yw,math.radians(70),s_,m_)
    boxes('rs_db_throw',[((6.35,3.3,.43),(7.83,4.05,.445)),((7.83,3.3,.2),(7.845,4.05,.445))],'leather','furn',bev=.004); lathe('rs_db_table',rprof(.2,.45,.02),(8.3,3.2,0),'trav',seg=40); boxes('rs_db_book',[((8.18,3.1,.45),(8.42,3.3,.475))],'clay','furn',bev=.003)
DB=made(daybed); shift(DB,-12.35)   # on the sunset side, under the picture
place(made(olive),9.98,-6.32,3.36,0,1.2); place(made(olive),-5.7,1.2,3.57,0,1.3); place(made(olive),9.9,1.9,3.,0,1.2)

# ---------- dining, on the sunset side: a round travertine table under a ring of light ----------
DX2,DY2=-3.3,-1.2; lathe('rs_dt_top',rprof(1.05,.055,.018),(DX2,DY2,.705),'trav',seg=96); lathe('rs_dt_base',[(.46,0),(.5,.03),(.3,.4),(.26,.705)],(DX2,DY2,0),'trav',seg=64)
for i in range(8): a_=2*math.pi*i/8+.39; place(made(dchair,'leather'),DX2+1.36*math.cos(a_),DY2+1.36*math.sin(a_),a_+math.pi)
ci=lambda r_: oval(r_,r_,2.,64)+np.array([DX2,DY2]); loft('rs_ring',[(ci(.84),1.93),(ci(.9),1.93),(ci(.9),1.965),(ci(.84),1.965),(ci(.84),1.93)],IM['ringm'],resi,smooth=False); loft('rs_ring_top',[(ci(.835),1.966),(ci(.905),1.966),(ci(.905),1.985),(ci(.835),1.985),(ci(.835),1.966)],phb,resi,smooth=False)
for a_ in (0,2.09,4.19): tube('rs_ring_cord',[(DX2+.86*math.cos(a_),DY2+.86*math.sin(a_),1.97),(DX2+.1*math.cos(a_),DY2+.1*math.sin(a_),CH-.04)],.003,'dark','furn',5)
lathe('rs_dt_bowl',[(.06,0),(.12,.015),(.2,.06),(.23,.1),(.22,.1),(.18,.06),(.1,.028),(.0005,.025)],(DX2,DY2,.76),'clay')

# ---------- sheers, the rooms beyond the end walls, the balconies, light ----------
for xg in (X1-.25,X0+.25):
    for s_ in (-1,1): drape('drape',(xg,s_*(YR-.95) if s_>0 else -5.95,0),(xg,s_*(YR-.25) if s_>0 else -6.65,0),7); GR['furn'][-1].data.materials[0]=sheer
for y in (-1.,.2): place(made(dchair,'sandf'),X1+.62,y+3.4,math.pi*.5 if y<0 else -math.pi*.5)
lathe('rs_bal_table',rprof(.22,.5,.02),(X1+.62,3.,0),'trav',seg=32); boxes('rs_planters',[((X0-1.05,y,0),(X0-.6,y+2.4,.45)) for y in (-6.,-1.2,3.6)],'dark','furn')
for i,y in enumerate((-6.,-1.2,3.6)): leaves(f'rs_grass{i}',lambda r,n,y=y:np.c_[X0-.83+r.normal(0,.1,n),r.uniform(y+.1,y+2.3,n),.42+np.abs(r.normal(0,.22,n))],2600,.09,leaf,resi)
RSP=((DX2,DY2,420),(4.5,4.75,280),(6.3,4.75,280),(8.1,4.75,280),(SX_,SY_-2.,380),(SX_-1.2,SY_-.6,220),(SX_+1.2,SY_-.6,220),(-4.9,YN-.9,300),(-5.4,3.8,240),(-5.6,-4.5,200),(0.,5.6,260),(1.4,2.2,200),(7.4,.6,200),(1.,-5.,220),(.2,1.4,220),(-.6,-2.6,200),(1.6,-1.2,170),(-2.6,3.,200),(1.8,5.,170),(3.4,2.2,170),(5.,3.,190),(8.,3.,190))+tuple((x,YS+1.,240) for x in (-5.6,-3.4,-1.2,3.6,5.9,8.2,10.))
for x,y,pw in RSP: spot(x,y,pw*.62,98,CH-.06,(1,.74,.50),resi)   # wide cones, so the pools of light on the floor run into each other
[area(resi,(x_,YN-.2,2.26),.45,26,W) for x_ in (5.,6.5,8.,9.5)]   # light on the counter, from under the cupboards
area(resi,(-2.5,0,CH-.3),6.,190,W); area(resi,(6.3,0,CH-.3),6.,190,W); bm=bmesh.new()
for x,y,_ in RSP: bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.04,matrix=T((x,y,CH-.036 if abs(y)>2.3 else CH-.17))@Matrix.Rotation(math.pi,4,'X'))
obj('rs_downlights',bm,down,resi)
for g,v in GR.items():
    for o in v[n0[g]:]: S.collection.objects.unlink(o); resi.objects.link(o)
tick('residence')
