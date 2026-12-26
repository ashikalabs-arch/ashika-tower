# What stands on the marble of the two kitchens: sink and tap, hob and pot, coffee machine, jars, boards, oil, fruit, bread, a vase of olive branches, wine.
# Loaded with exec() by penthouse.py just before its kitchen, and used again by residence.py. Every builder works round the origin with the counter at z=0 and the person looking at it on the +x side.
IM.update(steel=simple('k_steel',(.60,.58,.55),.26,1.),lemon=simple('k_lemon',(.80,.52,.04),.42,nscale=60,namt=.04),orange=simple('k_orange',(.78,.24,.02),.45,nscale=60,namt=.05),pear=simple('k_pear',(.34,.40,.08),.42,nscale=30,namt=.10),
    crust=simple('k_crust',(.40,.19,.065),.75,nscale=22,namt=.22),crumb=simple('k_crumb',(.76,.60,.40),.9,nscale=50,namt=.06),bottle=simple('k_bottle',(.012,.035,.018),.07),oil=simple('k_oil',(.34,.22,.02),.08),redwine=simple('k_wine',(.10,.004,.010),.05),hobglass=simple('k_hob',(.010,.010,.011),.05),hobring=simple('k_ring',(.20,.20,.20),.4),crystal=clearg,linen=simple('k_linen',(.70,.64,.55),.95),oakboard=tinted(RM['oak'],(.95,.84,.70)))
def turned(objs,M):
    for o in objs: o.data.transform(M)
def carve(o,p,q_):   # takes a box out of a finished piece: the hole for a sink
    c=box('k_cut',p,q_,'dark'); GR['arch'].remove(c); m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; bpy.data.objects.remove(c)
def k_sink(w=.62,d=.42,h=.2):   # the basin that hangs in that hole, its tap behind it on the -x side, soap beside the tap
    t=.008; boxes('k_basin',[((-d/2,-w/2,-h),(d/2,w/2,-h+t)),((-d/2,-w/2,-h),(-d/2+t,w/2,-.004)),((d/2-t,-w/2,-h),(d/2,w/2,-.004)),((-d/2,-w/2,-h),(d/2,-w/2+t,-.004)),((-d/2,w/2-t,-h),(d/2,w/2,-.004))],'bronze'); lathe('k_drain',[(.035,0),(.035,.004)],(0,0,-h+t),'steel',seg=24)
def k_tap():
    lathe('k_tap_b',[(.028,0),(.028,.012),(.017,.018),(.017,.09),(.012,.095)],(0,0,0),'bronze',seg=24); tube('k_tap',[(0,0,.08),(0,0,.33)]+[(.095-.095*math.cos(t_),0,.33+.095*math.sin(t_)) for t_ in np.linspace(.25,math.pi,11)]+[(.19,0,.25)],.0105,'bronze','furn',14); tube('k_tap_h',[(0,.015,.06),(0,.05,.065),(.0,.10,.085)],.006,'bronze','furn',10)
def k_soap(m='bottle'):
    lathe('k_soap',[(.030,0),(.033,.004),(.033,.115),(.026,.13),(.013,.135),(.013,.15)],(0,0,0),m,seg=28); tube('k_pump',[(0,0,.15),(0,0,.178),(.045,0,.176)],.0045,'bronze','furn',8)
def k_fruit(x,y,z,r,m,tip=0.,yaw=0.,tilt=0.):
    ball('k_fruit',(0,0,0),r,m); o=GR['furn'][-1]
    for v in o.data.vertices: v.co.x*=1.12+tip*abs(v.co.x/r)**7 if tip else 1.; v.co.z*=.95
    turned([o],T((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt,4,'Y'))
def k_fruitbowl(m='trav'):
    lathe('k_bowl',[(.075,0),(.085,.012),(.16,.05),(.205,.105),(.198,.108),(.15,.058),(.08,.022),(.0005,.02)],(0,0,0),m,seg=72); R_=random.Random(3)
    for i in range(6): a_=i*math.pi/3+.2; k_fruit(.098*math.cos(a_),.098*math.sin(a_),.092,.037,('lemon','orange','lemon','pear','lemon','orange')[i],.30 if i in (0,2,4) else 0,R_.uniform(0,3),R_.uniform(-.4,.4))
    k_fruit(0,.012,.083,.039,'orange')
    for i in range(3): a_=i*2.1+.7; k_fruit(.045*math.cos(a_),.045*math.sin(a_),.145,.036,('lemon','orange','lemon')[i],.30 if i!=1 else 0,R_.uniform(0,3),.3)
def k_bread():   # an oak board with a loaf, two slices and a knife
    box('k_board',(-.15,-.27,0),(.15,.27,.022),'oakboard','furn',bev=.007,seg=3); ball('k_loaf',(0,0,0),.1,'crust'); o=GR['furn'][-1]
    for v in o.data.vertices: x,y,z=v.co; v.co=Vector((x*.72,y*1.35,max(z*.72,-.035)*(1+.05*math.sin(y*70))))
    turned([o],T((-.02,-.08,.057))@Matrix.Rotation(.12,4,'Z'))
    for i,(y,tl) in enumerate(((.095,.18),(.155,1.35))):
        for m_,r_,t_ in (('crust',.062,.013),('crumb',.056,.0145)): lathe('k_slice',[(r_,-t_/2),(r_,t_/2)],(0,0,0),m_,seg=30); turned([GR['furn'][-1]],T((-.015,y,.024+(.052 if i==0 else .012)))@Matrix.Rotation(math.pi/2-tl if i==0 else 0,4,'X')@Matrix.Diagonal((1,.85,1,1)))
    boxes('k_blade',[((.085,-.10,.0225),(.112,.11,.0245))],'steel','furn'); boxes('k_grip',[((.087,.11,.0225),(.110,.23,.038))],'dark','furn',bev=.005)
def k_wine():   # a bottle and two glasses, one of them poured
    lathe('k_bottle',[(.034,0),(.037,.004),(.037,.19),(.030,.215),(.0145,.24),(.0135,.30),(.0155,.302),(.0155,.312)],(0,0,0),'bottle',seg=36); lathe('k_label',[(.0374,.07),(.0374,.155)],(0,0,0),'canvas',seg=36); lathe('k_cork',[(.0142,.27),(.0157,.314)],(0,0,0),'redwine',seg=24)
    for x,y,full in ((.10,.09,1),(.03,.19,0)):
        lathe('k_glass',[(.034,0),(.034,.0025),(.004,.006),(.0035,.085),(.020,.098),(.040,.135),(.041,.165),(.034,.215),(.0328,.215),(.0398,.165),(.0388,.136),(.018,.101),(.0005,.098)],(x,y,0),'crystal',seg=40); GR['furn'][-1].visible_shadow=False
        if full: lathe('k_pour',[(.004,.0995),(.0185,.104),(.0375,.136),(.0385,.147)],(x,y,0),'redwine',seg=40)
def k_vase(m='clay',h=.27,n=6):   # olive branches in a jug
    k=h/.27; lathe('k_jug',[(.055,0),(.09,.02*k),(.115,.09*k),(.10,.17*k),(.05,.225*k),(.045,.25*k),(.056,.27*k),(.048,.268*k),(.036,.245*k),(.0005,.2*k)],(0,0,0),m,seg=56); bm=bmesh.new(); R_=random.Random(8); st=random.getstate(); random.seed(5)
    for i in range(n):
        a_=2*math.pi*i/n+R_.uniform(-.3,.3); sp=R_.uniform(.16,.30); L_=R_.uniform(.34,.52); P_s=[Vector((sp*math.cos(a_)*t_**1.5+.01*math.cos(a_),sp*math.sin(a_)*t_**1.5+.01*math.sin(a_),h*.8+(L_+h*.2)*t_)) for t_ in np.linspace(0,1,8)]; tube('k_twig',P_s,lambda t:.0042*(1-.6*t),'bark','plant',6)
        for p_,r_ in zip(P_s[3:],P_s[4:]+[P_s[-1]+(P_s[-1]-P_s[-2])]):
            d_=(r_-p_).normalized()
            for s_ in range(9):
                q_=p_.lerp(r_,s_/9); an=random.uniform(0,6.28); sd_=d_.cross(Vector((math.cos(an),math.sin(an),.2))).normalized(); a2=(d_*.7+sd_).normalized(); u_=a2.cross(d_).normalized(); l_=random.uniform(.045,.075); w_=l_*.15; bm.faces.new([bm.verts.new(v_) for v_ in (q_,q_+a2*l_*.5+u_*w_,q_+a2*l_,q_+a2*l_*.5-u_*w_)])
    random.setstate(st); add('leaves',bm,'leaf','plant',False)
def k_books():
    for i,(m_,a_,b_,h_,y_) in enumerate((('dark',.15,.115,.034,0.),('clay',.14,.105,.028,.09),('ivory',.125,.095,.022,-.12))):
        z_=(0,.0345,.063)[i]; o=made(boxes,'k_book',[((-b_,-a_,z_),(b_,a_,z_+h_))],m_,'furn',bev=.003); o+=made(boxes,'k_pages',[((-b_+.004,-a_-.0006,z_+.004),(b_+.0006,a_+.0006,z_+h_-.004))],'crumb','furn'); turned(o,Matrix.Rotation(y_,4,'Z'))
def k_towel(m='linen'):   # folded over the edge of the stone: the edge is at x=0
    boxes('k_towel',[((-.22,-.13,.0005),(.004,.13,.010)),((.001,-.13,-.30),(.011,.13,.009))],m,'furn',bev=.004); boxes('k_towel_s',[((.0112,-.13,-.27+i*.02),(.0118,.13,-.262+i*.02)) for i in (0,1)],'clay','furn')
def k_coffee():   # an espresso machine with cups warming on top
    boxes('k_cm_base',[((-.19,-.16,.012),(.19,.16,.07))],'steel','furn',bev=.012); boxes('k_cm_tray',[((-.0,-.14,.07),(.175,.14,.075))]+[((.01+i*.022,-.135,.075),(.018+i*.022,.135,.079)) for i in range(7)],'dark','furn'); boxes('k_cm_back',[((-.19,-.16,.07),(-.02,.16,.36))],'steel','furn',bev=.012); boxes('k_cm_head',[((-.19,-.16,.25),(.13,.16,.365))],'steel','furn',bev=.016)
    boxes('k_cm_face',[((.1305,-.145,.268),(.1325,.145,.35))],'dark','furn'); lathe('k_cm_group',[(.036,0),(.036,.03),(.030,.05)],(.055,0,.205),'steel',seg=30); lathe('k_cm_pf',[(.033,0),(.034,.022)],(.055,0,.188),'steel',seg=30); tube('k_cm_grip',[(.085,0,.198),(.13,0,.196),(.235,0,.186)],lambda t:.008+.006*t,'walnut','furn',12); tube('k_cm_spout',[(.055,0,.19),(.055,0,.165)],.006,'steel','furn',8)
    tube('k_cm_wand',[(.07,.125,.25),(.10,.13,.20),(.115,.135,.10)],.0045,'steel','furn',8)
    for y in (-.105,.105): lathe('k_cm_knob',[(.017,0),(.016,.018)],(0,0,0),'walnut',seg=24); turned([GR['furn'][-1]],T((.1325,y,.309))@Matrix.Rotation(math.pi/2,4,'Y'))
    lathe('k_cm_dial',[(.022,0),(.022,.004)],(0,0,0),'ivory',seg=28); turned([GR['furn'][-1]],T((.1325,0,.309))@Matrix.Rotation(math.pi/2,4,'Y')); boxes('k_cm_lamp',[((.1326,-.052,.306),(.134,-.046,.312))],'glow','furn')
    for x,y in ((-.13,-.10),(-.13,-.01),(-.13,.08),(-.045,-.055),(-.045,.04)): lathe('k_cup',[(.020,0),(.030,.018),(.035,.05),(.032,.05),(.026,.018),(.0005,.012)],(x,y,.366),'ivory',seg=28)
    lathe('k_cup',[(.020,0),(.030,.018),(.035,.05),(.032,.05),(.026,.018),(.0005,.012)],(.055,0,.079),'ivory',seg=28)
    for x in (-.15,.15):
        for y in (-.12,.12): lathe('k_cm_foot',[(.018,0),(.018,.013)],(x,y,0),'dark',seg=16)
def k_jars(m='ivory'):
    for y,r_,h_ in ((-.17,.062,.20),(-.02,.056,.155),(.115,.05,.115)): lathe('k_jar',[(r_-.006,0),(r_,.006),(r_,h_-.004),(r_-.004,h_)],(0,y,0),m,seg=48); lathe('k_lid',[(r_+.002,0),(r_+.002,.016),(r_-.002,.019)],(0,y,h_),'walnut',seg=48); lathe('k_lidk',[(.008,0),(.012,.018)],(0,y,h_+.019),'walnut',seg=20)
def k_boards():   # three boards leaning on the wall at x=0
    boxes('k_b1',[((0,-.16,0),(.022,.14,.46))],'oakboard','furn',bev=.006,rot90=True); turned([GR['furn'][-1]],T((.105,0,0))@Matrix.Rotation(-.20,4,'Y'))
    lathe('k_b2',[(.165,0),(.17,.004),(.17,.018),(.165,.022)],(0,0,0),'walnut',seg=72); turned([GR['furn'][-1]],T((.150,.16,.168))@Matrix.Rotation(-.20,4,'Y')@Matrix.Rotation(math.pi/2,4,'Y'))
def k_crock(m='trav'):
    lathe('k_crock',[(.055,0),(.062,.006),(.062,.15),(.054,.15),(.052,.02),(.0005,.018)],(0,0,0),m,seg=48)
    for i,(a_,l_,m_) in enumerate(((.3,.33,'oakboard'),(1.6,.30,'walnut'),(2.9,.35,'oakboard'),(4.1,.31,'walnut'),(5.2,.34,'steel'))):
        d_=Vector((.16*math.cos(a_),.16*math.sin(a_),1)).normalized(); b_=Vector((-.02*math.cos(a_),-.02*math.sin(a_),.02)); tube('k_spoon',[b_,b_+d_*l_*.5,b_+d_*l_],.0045,m_,'furn',8); ball('k_spoon_h',(0,0,0),.03,m_); turned([GR['furn'][-1]],T(b_+d_*(l_+.02))@Matrix.Rotation(a_,4,'Z')@Matrix.Diagonal((.25,.85,1.35,1)))
def k_oil():
    lathe('k_oil1',[(.030,0),(.034,.005),(.034,.16),(.012,.20),(.011,.25)],(0,-.05,0),'oil',seg=32); lathe('k_oil1c',[(.012,0),(.010,.03)],(0,-.05,.25),'bronze',seg=20); lathe('k_oil2',[(.036,0),(.04,.005),(.04,.11),(.014,.15),(.013,.19)],(.02,.05,0),'bottle',seg=32); lathe('k_oil2c',[(.014,0),(.012,.025)],(.02,.05,.19),'walnut',seg=20); lathe('k_salt',[(.036,0),(.04,.004),(.04,.045),(.034,.045),(.03,.012),(.0005,.01)],(.10,-.01,0),'ivory',seg=36)
def k_hob(m='clay'):   # an induction hob, 80 by 50, with a lidded pot on one ring and a small pan on another
    boxes('k_hob',[((-.25,-.40,.0005),(.25,.40,.006))],'hobglass','furn',bev=.002)
    for x,y,r_ in ((-.11,-.21,.09),(.12,-.21,.105),(-.11,.20,.105),(.12,.20,.08)): tube('k_ring',[(x+r_*math.cos(t_),y+r_*math.sin(t_),.0062) for t_ in np.linspace(0,2*math.pi,49)],.0011,'hobring','furn',4)
    x,y=-.09,-.20; lathe('k_pot',[(.105,0),(.125,.012),(.132,.11),(.136,.114),(.136,.12),(.128,.128),(.07,.15),(.0005,.156)],(x,y,.0065),m,seg=72); lathe('k_potk',[(.010,0),(.010,.014),(.022,.02),(.022,.032),(.016,.036)],(x,y,.16),'bronze',seg=28)
    for s_ in (-1,1): tube('k_poth',[(x-.035,y+s_*.13,.10),(x-.03,y+s_*.165,.103),(x+.03,y+s_*.165,.103),(x+.035,y+s_*.13,.10)],.008,m,'furn',10)
def k_kettle(m='dark'):
    lathe('k_ket',[(.075,0),(.082,.006),(.078,.05),(.060,.12),(.048,.135),(.046,.14),(.02,.148),(.0005,.15)],(0,0,0),m,seg=48); ball('k_ket_k',(0,0,.16),.012,'walnut'); tube('k_ket_s',[(.0,.066,.035),(.0,.115,.05),(.0,.125,.10),(.0,.135,.145),(.0,.165,.155)],lambda t:.009-.004*t,m,'furn',10); tube('k_ket_h',[(0,-.052,.128),(0,-.10,.145),(0,-.125,.12),(0,-.12,.05)],.0075,'walnut','furn',10)
def k_herbs():
    lathe('k_pot2',[(.045,0),(.058,.09),(.062,.095),(.055,.095),(.05,.08)],(0,0,0),'clay',seg=40); bm=bmesh.new(); R_=random.Random(11)
    for i in range(260):
        a_=R_.uniform(0,6.28); r_=R_.uniform(0,.075)*R_.uniform(.4,1); q_=Vector((r_*math.cos(a_),r_*math.sin(a_),.09+R_.uniform(0,.12)*(1-r_/.11))); d_=Vector((math.cos(a_),math.sin(a_),R_.uniform(-.1,.9))).normalized(); u_=d_.cross(Vector((0,0,1))).normalized(); l_=R_.uniform(.018,.032); bm.faces.new([bm.verts.new(v_) for v_ in (q_,q_+d_*l_*.5+u_*l_*.32,q_+d_*l_,q_+d_*l_*.5-u_*l_*.32)])
    add('leaves',bm,'leaf','plant',False)
def seams(name,face,along,z0,z1,axis,sgn,handles=()):   # the thin shadow lines between cupboard doors on a flat front, and bar handles: `face` is where the front is, `along` the places of the lines, axis the way the counter runs
    e=.0008*sgn; P_=lambda u0,u1,d0,d1,a_,b_: ((min(d0,d1),u0,a_),(max(d0,d1),u1,b_)) if axis=='y' else ((u0,min(d0,d1),a_),(u1,max(d0,d1),b_))
    boxes(name,[P_(u_-.0022,u_+.0022,face,face+e,z0,z1) for u_ in along],'dark'); 
    if handles: boxes(name+'_h',[P_(u0,u1,face+.018*sgn,face+.032*sgn,a_,b_) for u0,u1,a_,b_ in handles]+[P_(u_,u_+.012,face,face+.02*sgn,(a_+b_)/2-.006,(a_+b_)/2+.006) for u0,u1,a_,b_ in handles for u_ in (u0+.03,u1-.042)],'bronze')
