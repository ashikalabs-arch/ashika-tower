# What is seen through the windows of the ordinary homes, and how it is spread over the two towers.
# Floors must not look like copies of one another, even from far away. So: three room layouts that change from floor to floor, back walls of ten designs,
# more kinds of rooms, mirrored rooms, blinds and curtains at different heights, and a rule that keeps a thing away from the same window on the floors just below it.
# Loaded with exec() by build_tower.py after the first furniture sets are made. Bay coordinates: x along the glass (-3.5 to 3.5), y pointing out of the window (0 at the glass, about -6 at the back wall), z up.
import json as js_
MYN={h['home']:h for h in js_.load(open(H0+'/../my-homes.json',encoding='utf-8'))['homes']}; OWNB={}   # the homes you added yourself (my-homes.json), and where each one is: its floor and its windows
if os.environ.get('WINDOWS'): MYN.setdefault(os.environ['WINDOWS'],{})   # npm run render -- look
RF=random.Random(41)   # its own dice, so that nothing else in the scene moves
def paint(n,c,r=.85): return simple(n,c,r,nscale=1.2,namt=.06)
def cyl(n,x,y,z0,z1,r_,m,c,seg=28,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r_,radius2=r_ if r2 is None else r2,depth=z1-z0,matrix=T((x,y,(z0+z1)/2))); return obj(n,bm,m,c)
def ball(n,x,y,z,r_,m,c): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=18,v_segments=12,radius=r_,matrix=T((x,y,z))); return obj(n,bm,m,c,True)
brass=simple('brass_h',(.55,.38,.18),.3,.8); sage=paint('sage_w',(.30,.36,.28)); clay=paint('clay_w',(.50,.25,.15)); navy=paint('navy_w',(.07,.11,.18)); coal=paint('coal_w',(.075,.07,.068)); sand2=paint('sand_w',(.58,.47,.34)); plum=paint('plum_w',(.26,.12,.13)); marb=simple('marb_w',(.80,.78,.75),.2,nscale=.9,namt=.22)
def seen(n,c,s_):   # glows to the eye only; the light in the room comes from its lamp. Thousands of small glowing strips would make every picture slow
    m=emis(n,c,s_); q=NT(m.node_tree); b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; lp=q.n('ShaderNodeLightPath'); q.L.new(q.m('MULTIPLY',q.m('MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray']),s_),b.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
led=seen('led_h',(1,.56,.24),4.5); nich=seen('niche_h',(1,.52,.22),1.1); tvm=seen('tv_h',(.30,.50,.85),1.5); tvw=seen('tv_w',(.95,.55,.35),1.4); scr=seen('screen_h',(.65,.80,1.),1.6)

# ---------- back walls: y=0 is the wall itself ----------
def back(n,f): c=new_col('bk_'+n); f(c); return c
X0,X1=-2.45,2.45
def b_slats(c): bxs('p',[((X0,0,0),(X1,.03,CH-.02))],coal,c); bxs('s',[((x,.03,0),(x+.075,.08,CH-.12)) for x in np.arange(X0,X1-.05,.125)],walnut,c); bxs('l',[((X0,.10,CH-.09),(X1,.13,CH-.06))],led,c)
def b_books(c):
    r_=random.Random(7); zs=[.08+.52*i for i in range(6)]; xs=[X0+.98*i for i in range(6)]
    bxs('p',[((X0,0,0),(X1,.02,3.0))],coal,c); bxs('h',[((X0,0,z_),(X1,.34,z_+.035)) for z_ in zs]+[((x-.018,0,0),(x+.018,.34,2.9)) for x in xs],walnut,c); bxs('l',[((X0,.03,z_-.02),(X1,.05,z_-.004)) for z_ in zs[1:]],led,c)
    for j,m in enumerate((linw,terra,bluef,stonei,darkm)):
        L=[]
        for z_ in zs[:-1]:
            for x in xs[:-1]:
                q_=x+.05+.17*j
                if r_.random()<.68: L.append(((q_,.06,z_+.035),(q_+r_.uniform(.07,.16),.27,z_+.035+r_.uniform(.18,.38))))
        bxs('b%d'%j,L,m,c)
def b_art(wall_,a_,b_):
    def f(c): bxs('p',[((X0,0,0),(X1,.03,CH-.02))],wall_,c); bxs('f',[((-1.25,.03,.95),(1.25,.07,2.45))],darkm,c); bxs('a',[((-1.2,.07,1.0),(1.2,.08,2.4))],a_,c); bxs('b',[((-.9,.08,1.15),(.1,.085,1.95)),((.3,.08,1.5),(.95,.085,2.25))],b_,c); bxs('l',[((-.4,.16,2.56),(.4,.2,2.6))],led,c)
    return f
def b_mirror(c): bxs('p',[((X0,0,0),(X1,.03,CH-.02))],clay,c); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=.72,radius2=.72,depth=.04,matrix=T((.5,.06,1.7))@Matrix.Rotation(math.pi/2,4,'X')); obj('m',bm,brass,c); bxs('t',[((-2.2,.03,.72),(-.6,.42,.78)),((-2.1,.05,0),(-2.04,.4,.72)),((-.76,.05,0),(-.7,.4,.72))],walnut,c); ball('g',-1.4,.22,1.02,.17,lampm,c)
def b_frames(c): bxs('p',[((X0,0,0),(X1,.03,CH-.02))],navy,c); bxs('f',[((x,.03,z_),(x+w_,.06,z_+h_)) for x,z_,w_,h_ in ((-2.1,1.2,.8,1.1),(-1.1,1.55,.6,.75),(-.3,1.1,1.,1.35),(.95,1.4,.55,.7),(1.65,1.15,.6,1.05))],linw,c); bxs('l',[((X0,.05,2.92),(X1,.08,2.95))],led,c)
def b_tv(screen):
    def f(c): bxs('p',[((X0,0,0),(X1,.05,CH-.02))],marb,c); bxs('v',[((-1.05,.05,1.0),(1.05,.09,2.2))],darkm,c); bxs('s',[((-1.0,.09,1.05),(1.0,.095,2.15))],screen,c); bxs('c',[((-2.2,.05,.25),(2.2,.5,.62))],walnut,c); bxs('l',[((-2.2,.08,.20),(2.2,.12,.23))],led,c)
    return f
def b_niche(c): bxs('p',[((X0,0,0),(X1,.03,CH-.02))],coal,c); bxs('n',[((x,.03,.85),(x+.62,.045,2.55)) for x in (-2.05,-.95,.35,1.45)],nich,c); bxs('s',[((x,.03,z_),(x+.62,.26,z_+.03)) for x in (-2.05,-.95,.35,1.45) for z_ in (.85,1.4,1.95,2.52)],walnut,c); bxs('v',[((x,.08,1.43),(x+.16,.22,1.43+h_)) for x,h_ in ((-1.9,.3),(-.75,.22),(.6,.36),(1.65,.25))],stonei,c)
def b_kitchen(c): bxs('t',[((X0,0,0),(-1.05,.6,2.7))],walnut,c); bxs('b',[((-1.0,0,0),(X1,.6,.88))],linw,c); bxs('w',[((-1.0,0,.88),(X1,.62,.92))],marb,c); bxs('s',[((-1.0,0,.92),(X1,.02,1.6))],nich,c); bxs('u',[((-1.0,0,1.6),(X1,.36,2.7))],linw,c)
def b_panels(m):
    def f(c): bxs('p',[((X0,0,0),(X1,.02,CH-.02))],m,c); bxs('q',[((x,.02,.12),(x+.72,.07,2.75)) for x in np.arange(X0+.03,X1-.6,.81)],m,c,.012); bxs('l',[((x,.07,1.55),(x+.09,.15,1.85)) for x in (-1.75,1.66)],lampm,c)
    return f
BKL=[(None,3.6)]+[(back(*b_),w_) for *b_,w_ in (('slats',b_slats,1.5),('books',b_books,1.5),('sage',b_art(sage,linw,terra),1.2),('plum',b_art(plum,sand2,bluef),.5),('mirror',b_mirror,1.),('frames',b_frames,.6),('tv',b_tv(tvm),1.1),('tvw',b_tv(tvw),.7),('niche',b_niche,.5),('kitchen',b_kitchen,1.2),('pan_s',b_panels(sand2),1.8),('pan_g',b_panels(sage),.7))]
YB_=[max((BAY[k].inverted()@Vector((*p,0))).y for p in BK if abs((BAY[k].inverted()@Vector((*p,0))).x)<2.4 and (BAY[k].inverted()@Vector((*p,0))).y>-9) for k in range(NB)]   # where the back wall is in each bay

# ---------- more rooms ----------
def room_(n,f): return {on:(lambda c:(f(c,lampm if on else unlit,on),c)[1])(new_col(n+('_on' if on else '_off'))) for on in (True,False)}
def r_study(c,lm,on):
    bxs('d',[((-1.6,-3.6,.70),(.6,-2.8,.75)),((-1.55,-3.55,0),(-1.5,-2.85,.7)),((.5,-3.55,0),(.55,-2.85,.7))],walnut,c); bxs('m',[((-.9,-3.45,.95),(-.1,-3.42,1.45)),((-.55,-3.5,.75),(-.45,-3.4,.95))],darkm,c); bxs('s',[((-.88,-3.42,.97),(-.12,-3.415,1.43))],scr if on else darkm,c)
    bxs('c',[((-.85,-2.6,.42),(-.25,-2.0,.5)),((-.85,-2.05,.5),(-.25,-1.98,1.05)),((-.6,-2.35,0),(-.5,-2.25,.42))],terra,c,.03); bxs('k',[((2.2,-5.6,0),(3.0,-2.2,.8))],walnut,c); ball('g',2.6,-3.0,1.08,.18,lm,c); bxs('r',[((-2.2,-4.2,0),(1.2,-1.5,.012))],rugm,c); bxs('a',[((1.0,-1.9,.0),(1.8,-1.1,.42)),((1.0,-1.95,.42),(1.8,-1.75,.86))],green,c,.07)
def r_round(c,lm,on):
    cyl('t',0,-2.7,.71,.75,.85,walnut,c,40); cyl('b',0,-2.7,0,.71,.16,stonei,c,20,.09); bm=bmesh.new()
    for i in range(6): a_=i*math.pi/3+.3; M_=T((1.12*math.cos(a_),-2.7+1.12*math.sin(a_),0))@Matrix.Rotation(a_,4,'Z'); bmesh.ops.create_cube(bm,size=1,matrix=M_@T((0,0,.44))@Matrix.Diagonal((.46,.46,.08,1))); bmesh.ops.create_cube(bm,size=1,matrix=M_@T((.21,0,.68))@Matrix.Diagonal((.05,.46,.44,1))); bmesh.ops.create_cube(bm,size=1,matrix=M_@T((0,0,.2))@Matrix.Diagonal((.07,.07,.4,1)))
    obj('c',bm,bluef,c); bm=bmesh.new(); R_=[[bm.verts.new((r1*math.cos(t_),-2.7+r1*math.sin(t_),z_)) for t_ in np.linspace(0,2*math.pi,40,endpoint=False)] for r1,z_ in ((.62,2.1),(.70,2.1),(.70,2.17),(.62,2.17))]
    for i in range(4):
        for j in range(40): bm.faces.new((R_[i][j],R_[i][(j+1)%40],R_[(i+1)%4][(j+1)%40],R_[(i+1)%4][j]))
    obj('ring',bm,pendm if on else unlit,c); bxs('w',[((-.008+x,-2.7+y,2.17),(.008+x,-2.69+y,CH)) for x,y in ((.62,0),(-.33,.55),(-.33,-.57))],darkm,c); cyl('r',0,-2.7,0,.012,1.75,rugm,c,44); bxs('s',[((2.4,-4.6,.1),(2.95,-2.2,.78))],walnut,c)
def r_lsofa(fab):
    def f(c,lm,on):
        bxs('s',[((-2.4,-2.0,.12),(1.2,-1.1,.44)),((-2.4,-1.28,.44),(1.2,-1.06,.82)),((-2.4,-3.7,.12),(-1.5,-2.0,.44)),((-2.42,-3.7,.44),(-2.2,-1.1,.82))],fab,c,.06); cyl('t',.1,-3.0,.28,.34,.55,stonei,c,36); cyl('u',.9,-2.6,.38,.42,.32,walnut,c,30); bxs('r',[((-2.7,-4.2,0),(1.8,-1.0,.012))],rugm,c)
        bxs('l',[((2.0,-1.5,0),(2.3,-1.2,.04)),((2.13,-1.37,0),(2.16,-1.34,2.1)),((1.1,-2.35,2.08),(2.16,-1.34,2.10))][:2],brass,c); ball('g',2.14,-1.36,2.12,.2,lm,c); bxs('p',[((-2.0,-1.5,.44),(-1.5,-1.3,.8)),((.4,-1.5,.44),(.9,-1.3,.8))],terra,c,.05)
    return f
def r_piano(c,lm,on):
    bxs('k',[((-2.2,-3.4,.62),(-.7,-2.0,.95))],darkm,c,.02); cyl('q',-1.45,-3.5,.62,.95,.74,darkm,c,36); bxs('g',[((x,y,0),(x+.08,y+.08,.62)) for x,y in ((-2.1,-2.2),(-.9,-2.2),(-1.5,-4.0))],darkm,c); bxs('b',[((-1.9,-1.6,.42),(-1.0,-1.25,.5)),((-1.85,-1.55,0),(-1.8,-1.3,.42)),((-1.1,-1.55,0),(-1.05,-1.3,.42))],walnut,c)
    for x,y in ((1.0,-1.5),(1.9,-3.4)): bxs('a',[((x,y,.1),(x+.9,y+.85,.42)),((x,y-.12,.42),(x+.9,y+.1,.9)),((x-.1,y,.42),(x+.08,y+.85,.62)),((x+.82,y,.42),(x+1.,y+.85,.62))],sand_,c,.06)
    cyl('t',1.3,-2.3,.4,.44,.35,stonei,c,30); cyl('f',2.75,-2.3,0,1.5,.018,brass,c,10); cyl('h',2.75,-2.3,1.5,1.82,.24,lm,c,28,.17); cyl('r',1.2,-2.4,0,.012,1.7,rugm,c,44)
def r_canopy(c,lm,on):
    bxs('b',[((-1.1,-4.9,0),(1.1,-2.7,.32))],walnut,c); bxs('m',[((-1.05,-4.85,.32),(1.05,-2.75,.58))],linw,c,.06); bxs('d',[((-1.08,-3.9,.5),(1.08,-2.68,.66))],sand_,c,.05); bxs('p',[((-.9,-4.8,.58),(-.1,-4.4,.8)),((.1,-4.8,.58),(.9,-4.4,.8))],linw,c,.07); bxs('f',[((x,y,0),(x+.06,y+.06,2.3)) for x in (-1.2,1.14) for y in (-5.0,-2.66)]+[((-1.2,y,2.24),(1.2,y+.06,2.3)) for y in (-5.0,-2.66)]+[((x,-5.0,2.24),(x+.06,-2.6,2.3)) for x in (-1.2,1.14)],darkm,c)
    for x in (-1.75,1.75): cyl('n',x,-4.7,0,.5,.24,walnut,c,24); ball('g',x,-4.7,.72,.15,lm,c)
    bxs('q',[((-.9,-2.4,.0),(.9,-1.95,.44))],terra,c,.05); bxs('r',[((-2.2,-4.6,0),(2.2,-1.6,.012))],rugm,c); bxs('w',[((2.7,-5.8,0),(3.2,-2.4,2.6))],linw,c)
def r_read(c,lm,on):
    for x,m_ in ((-1.7,bluef),(.7,bluef)): bxs('a',[((x,-2.6,.12),(x+.95,-1.7,.42)),((x,-2.75,.42),(x+.95,-2.5,.95)),((x-.12,-2.6,.42),(x+.08,-1.7,.62)),((x+.87,-2.6,.42),(x+1.07,-1.7,.62))],m_,c,.06)
    cyl('t',0,-2.1,.45,.49,.38,walnut,c,30); cyl('b',0,-2.1,0,.45,.05,brass,c,12); cyl('f',-2.35,-3.0,0,1.6,.018,brass,c,10); cyl('h',-2.35,-3.0,1.6,1.9,.25,lm,c,28,.18); cyl('r',-.0,-2.3,0,.012,1.9,rugm,c,44); bxs('s',[((1.6,-5.4,0),(2.9,-4.9,.75))],walnut,c)
def pair(n,sw,plant): return {True:furnset(n+'_on',dict(shade=lampm,**sw),plant),False:furnset(n+'_off',dict(shade=unlit,**sw),plant)}
RL=[(pair('l_iv',{},True),1.6),(pair('l_gr',dict(boucle=grey),False),1.3),(pair('l_gn',dict(boucle=green),True),1.2),(pair('l_sa',dict(boucle=sand_),False),1.2),(room_('ls_g',r_lsofa(grey)),1.7),(room_('ls_b',r_lsofa(bluef)),1.5),(room_('ls_t',r_lsofa(terra)),1.1),(room_('piano',r_piano),1.),(room_('read',r_read),1.1)]
RD_=[({True:furnset('d_on',{},base=False,extra=dining(True)),False:furnset('d_off',{},True,False,dining(False))},1.2),(room_('round',r_round),1.8),(room_('read2',r_read),.6),(room_('ls_i',r_lsofa(linen)),.9)]
RB_=[({o_:bedset('b_a%d'%o_,linen,o_) for o_ in (True,False)},1.4),({o_:bedset('b_b%d'%o_,bluef,o_) for o_ in (True,False)},1.2),({o_:bedset('b_c%d'%o_,terra,o_) for o_ in (True,False)},1.),(room_('canopy',r_canopy),1.7),(room_('study',r_study),1.5)]

# ---------- light: collection, how bright it looks from outside (0 dark to 3), its warmth ----------
def lt(n,*L): k=new_col('lt_'+n); [area(k,p_,s_,w_,c_,sp) for p_,s_,w_,c_,sp in L]; return k
AM=(1,.50,.22); SW=(1,.86,.68); TVB=(.40,.58,1.); top=CH-.06
LT=[(lt('b%d%d'%(i,j),((x,-3.1,top),2.4,pw,c_,180)),3,i) for i,(c_,pw) in enumerate(((W,390),(AM,360),(N3,320),(SW,280))) for j,x in enumerate((-1.3,0.,1.3))]
LT+=[(lt('m%d%d'%(i,j),((x,-3.6,top),1.6,pw,c_,140)),2,i) for i,(c_,pw) in enumerate(((W,215),(AM,205),(N3,180),(SW,155))) for j,x in enumerate((-1.7,1.7))]
LT+=[(lt('d%d%d'%(i,j),((x,-3.4,1.7),.5,pw,c_,180)),1,i) for i,(c_,pw) in enumerate(((W,66),(AM,70),(N3,55),(SW,46))) for j,x in enumerate((-1.8,1.6))]
LT+=[(lt('tv',((0,-4.9,1.5),1.2,46,TVB,180,)),1,4)]
def shademat(n,c1,c2,mixf=.55): m,q=new(n); a_=q.n('ShaderNodeBsdfDiffuse'); a_.inputs[0].default_value=(*c1,1); b_=q.n('ShaderNodeBsdfTranslucent'); b_.inputs[0].default_value=(*c2,1); x_=q.n('ShaderNodeMixShader'); x_.inputs[0].default_value=mixf; q.L.new(a_.outputs[0],x_.inputs[1]); q.L.new(b_.outputs[0],x_.inputs[2]); finish(m,x_.outputs[0],0); return m
shd=shademat('shade_l',(.74,.69,.60),(.80,.70,.56),.6); shg=shademat('shade_g',(.40,.38,.36),(.42,.36,.30),.4); drt=shademat('drape_t',(.42,.34,.27),(.40,.28,.18),.35); drb=shademat('drape_b',(.20,.25,.31),(.18,.20,.24),.3)
def blind(n,L,m):   # roller blinds: how far down each of the four panes' blinds are, 0 up to 1 at the floor
    k=new_col('bl_'+n); bxs('b',[((-3.44+1.75*i,-.20,2.98-2.9*d_),(-1.81+1.75*i,-.19,2.98)) for i,d_ in enumerate(L) if d_],m,k); return k
def drape(n,L,m): k=new_col('dr_'+n); [curtain(k,(a_,-.3,0),(b_,-.3,0),m) for a_,b_ in L]; return k
CN=[(None,4.2),(blind('a',(.45,.45,.45,.45),shd),.8),(blind('b',(1,0,.5,0),shd),.7),(blind('c',(.3,.3,1,1),shd),.7),(blind('d',(1,1,1,1),shd),.8),(blind('e',(.6,.6,0,0),shg),.5),(blind('f',(1,1,.35,.35),shg),.4),
    (drape('a',((-3.35,-2.3),(2.3,3.35)),drt),1.2),(drape('b',((-3.35,-.2),),sheer),.8),(drape('c',((-3.3,3.3),),sheer),.9),(drape('d',((-3.35,-1.9),(2.6,3.35)),drb),.8),(drape('e',((.4,3.35),),drt),.5)]
CL=[c_ for c_ in CN if c_[0] is None or c_[0].name.split('.')[0] in ('dr_a','dr_d','bl_a','dr_b')]   # living rooms keep most of their view

# ---------- which windows a home lives behind, three ways ----------
def lay(HL,L): return [tuple((h[0],h[1],h[2],l_) for h,l_ in zip(HL,v_)) for v_ in L]
PLAN={'T':lay(HOMES_T,([h[3] for h in HOMES_T],((1,2),(5,),(7,8),(11,12),(14,),(17,18)),((0,1,2),(4,5),(7,8,9),(10,11,12),(14,15),(17,18,19)))),
      'S':lay(HOMES_S,([h[3] for h in HOMES_S],((1,2),(7,8),(11,12),(17,18)),((0,1,2),(7,8,9),(10,11,12),(17,18,19))))}
for kind,PL_ in PLAN.items():
    for v_,HL in enumerate(PL_):
        c=new_col(f'walls_{kind}{v_}'); bm=bmesh.new(); party={h[1] for h in HL}; open_={8*k for h in HL for k in h[3][1:]}
        for i in range(0,NP,8):
            if i in party: wall(bm,GI[i],BK[i],.30,0,CH); wall(bm,GF[i],EF[i],.18,0,CH)
            elif i not in open_: wall(bm,GI[i],BK[i],.12,0,CH)
        obj('walls',bm,white,c); WV[f'{kind}{v_}']=c

# ---------- stack the towers ----------
def pk(L): return RF.choices([x for x,_ in L],[w for _,w in L])[0]
def lamp(lev,tone):
    if lev==0: return None
    if lev==1 and RF.random()<.12: return LT[-1]
    return RF.choice([l_ for l_ in LT[:-1] if l_[1]==lev and l_[2]==tone])
def cell(kind,lev,tone):   # one window: room, light, what hangs in the window, back wall, mirrored or not, a little to the side
    F_=pk({'l':RL,'d':RD_,'b':RB_}[kind]); l_=lamp(lev,tone); return dict(f=id(F_),r=F_[lev>0 or RF.random()<.12],lev=lev,l=l_ and l_[0],c=pk(CL if kind!='b' else CN),b=pk(BKL),m=RF.choice((-1,1)),dx=RF.uniform(-.45,.45))
def alike(c,H_,left):   # how much this window looks like the three below it and the one beside it
    s=0.
    for d_,w_ in ((1,3.),(2,1.7),(3,.9),(4,.4)):
        if len(H_)<d_: break
        o_=H_[-d_]; s+=w_*(2.6*(c['f']==o_['f'])+.8*(c['f']==o_['f'] and c['m']==o_['m'])+2.2*(c['b'] is o_['b'])+1.3*(c['lev']==o_['lev'])+(.9 if c['lev']==0==o_['lev'] else 0)+.7*(c['l'] is o_['l'] and c['l'] is not None)+(1. if c['c'] is o_['c'] and c['c'] else 0))
    if left: s+=1.6*(c['f']==left['f'])+1.4*(c['b'] is left['b'])+1.*(c['lev']==left['lev'])+.6*(c['c'] is left['c'] and c['c'] is not None)
    return s
LEVELS=[0,0,0]
def tower(cx,cy,nf,sd,top_):
    side=-1 if cy>0 else 1; mid=14 if cy>0 else 4; RF.seed(100+sd); H=[[] for _ in range(NB)]; ov=-1   # which side the bridge is on; the first of the two bays its corridor runs between
    for f in range(nf):
        F=T((cx,cy,ZP+f*PIT)); am=f in (0,FG,FG+1,FB+3); kind='S' if f>=SKY0 else 'T'
        lk=LV[-1 if cy>0 else 1] if f in (FG,FG+1,FG+2,FB,FB+1,FB+2,FB+3) else (slabc,railc,())
        cor=f in (FB,FB+1) or (f==FB+2 and cy>0)   # the club's two levels in both towers; the bridge residence's level only in the north tower
        v_=0 if cor or am else RF.choice([i for i in range(3) if i!=ov]); ov=v_; HL=() if am else PLAN[kind][v_]
        for c in (*lk[:2],BODYB[side] if cor else body,WV['A' if am else 'S%+d'%side if cor else f'{kind}{v_}']): inst(c,F,home)
        row=[None]*NB; out=[.3]*NB; own={}   # what each bay holds; how much is left on its terrace
        if am:   # the pool floor, the gym floors and the floor of the sky pool are shared lounges, all lit
            for k in range(NB): row[k]=min((cell(RF.choice('lld'),RF.choice((3,3,2)),RF.choice((0,0,2))) for _ in range(14)),key=lambda c_:alike(c_,H[k],row[k-1])+(3 if c_['c'] else 0))
        for hn_,i0,i1,lv in HL:   # one home at a time, lit as one household: several ways are tried, the one least like the floors below is kept
            bays=[(i//8)%NB for i in range(i0,i1,8)]; best=None
            for _ in range(36):
                who=RF.random(); tone=RF.choices((0,1,2,3),(.60,.15,.18,.07))[0]; R_=[]; s=0.   # who: nobody home, a quiet evening, everybody home
                for k in bays:
                    lev=(1 if RF.random()<.14 else 0) if who<.08 else RF.choices((0,1,2,3),(.04,.12,.32,.52) if k in lv else (.20,.18,.30,.32))[0]
                    c=min((cell('l' if k==lv[0] else 'd' if k in lv else 'b',lev,tone) for _ in range(5)),key=lambda c_:alike(c_,H[k],R_[-1] if R_ else None)); R_.append(c); s+=alike(c,H[k],R_[-2] if len(R_)>1 else row[bays[0]-1])
                s/=len(bays)
                if best is None or s<best[0]: best=(s,who,R_)
            nm_=f"{'N' if cy>0 else 'S'}.{f:02d}.{hn_}"
            if nm_ in MYN:   # one of yours: its lights are always on; with "furniture": "mine" it is left empty for my_homes.py. Nothing else in the towers changes by it
                st_=RF.getstate(); OWNB[nm_]=(F.copy(),bays)
                for k,c in zip(bays,best[2]):
                    if MYN[nm_].get('furniture')=='mine': own[k]=dict(c,r=None,b=None,l=None,c=None)
                    elif c['lev']<2 or not c['l']: own[k]=dict(c,l=lamp(2,0)[0],r=next(x for L_ in (RL,RD_,RB_) for x,_ in L_ if id(x)==c['f'])[1])
                RF.setstate(st_)
            for k,c in zip(bays,best[2]): row[k]=c; out[k]=(.85 if k in lv else .22)*(1 if best[1]>.08 else .5)
        for k in range(NB):
            M=F@BAY[k]; c=row[k]; H[k].append(c); LEVELS[min(c['lev'],2)]+=1; c=own.get(k,c)
            q_=F@Matrix.Translation(((BAY[k].translation.x>0)*1.2-.6,0,0))@BAY[k]@Matrix.Diagonal((.84,1,1,1)) if cor and k in (mid,mid+1) else M   # the two homes beside the corridor give up a metre each
            X_=Matrix.Diagonal((c['m'],1,1,1))
            if c['r']: inst(c['r'],q_@T((c['dx'],0,0))@X_,home)
            if c['b']: inst(c['b'],q_@T((0,YB_[k]+.02,0))@X_,home)
            if c['l']: inst(c['l'],q_,home)
            if c['c']: inst(c['c'],q_@X_,home)
            if k in lk[2]: continue   # no terrace furniture where a link passes
            if RF.random()<out[k]: inst(seat,M@T((RF.uniform(-2.6,.6),.35,-.02)),home)
            if RF.random()<.1+.35*out[k]: inst(planter,M@T((RF.uniform(-3.,.8),1.5,-.02)),home)
            if RF.random()<.12+.35*out[k]: inst(RF.choice([ptree,pbush,pbush,ppalm]),M@T((RF.choice([-2.8,2.8]),.9,-.02))@Matrix.Rotation(RF.random()*6,4,'Z'),home)
    F=T((cx,cy,ZP+nf*PIT)); inst(slabc,F,home); inst(railc,F,home); inst(top_,F,home)
