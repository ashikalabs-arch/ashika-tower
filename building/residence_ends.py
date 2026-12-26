# The two ends of the bridge residence. Loaded with exec() by build_tower.py right after residence.py; same local coordinates.
# South, beyond the library: the primary suite. The bed faces the ocean; behind its wall the bath stands at the sunset glass.
# North, toward the north tower: the front door, the entrance hall, and two guest suites, one to the ocean and one to the sunset.
H=CH; n0={g:len(v) for g,v in GR.items()}; rq=random.Random(44); YA,YE=-YR-.1,-YB+.25; BXW,BY=2.0,-11.7   # back of the library wall; the end wall; the bed wall; the bed's centre line
boxes('qs_end',[((X0,YE-.2,0),(X1,YE,CH))],'charcoal')
boxes('qs_bedwall',[((BXW-.1,BY-2.,0),(BXW+.1,BY+2.,CH-.04))],'dark'); boxes('qs_bedwall_slats',[((BXW+.1,y,0),(BXW+.136,y+.042,CH-.04)) for y in np.arange(BY-2.,BY+1.97,.058)],'walnut',rot90=True); boxes('qs_bedwall_marble',[((BXW-.15,BY-2.,0),(BXW-.1,BY+2.,CH-.04))],'marble')

# ---------- the bed, facing the ocean ----------
boxes('qs_headboard',[((BXW+.136,y+.01,.3),(BXW+.26,y+.5,1.45)) for y in np.arange(BY-1.75,BY+1.7,.5)],'forest','furn',bev=.035)
boxes('qs_bed_base',[((BXW+.26,BY-1.2,.1),(BXW+2.52,BY+1.2,.3))],'walnut','furn',bev=.01); boxes('qs_bed_kick',[((BXW+.4,BY-1.08,0),(BXW+2.38,BY+1.08,.1))],'dark','furn')
box('qs_mattress',(BXW+.28,BY-1.1,.3),(BXW+2.47,BY+1.1,.56),'ivory','furn',bev=.07,seg=5); box('qs_duvet',(BXW+1.05,BY-1.14,.5),(BXW+2.5,BY+1.14,.66),'sandf','furn',bev=.06,seg=5); box('qs_fold',(BXW+.95,BY-1.14,.6),(BXW+1.27,BY+1.14,.7),'ivory','furn',bev=.045,seg=4); box('qs_throw',(BXW+1.95,BY-.95,.655),(BXW+2.45,BY+.95,.7),'forest','furn',bev=.02,seg=3)
for y,s_,m_,z_ in ((-.62,.3,'ivory',.82),(.62,.3,'ivory',.82),(-.55,.25,'sandf',.78),(.55,.25,'sandf',.78),(0,.2,'leather',.74)): pillow('pillow',Vector((BXW+.44+(0 if s_>.27 else .2 if s_>.22 else .36),BY+y,z_)),0.,math.radians(66),s_,m_)
boxes('qs_night',[((BXW+.14,BY+s_*1.52-.3,.3),(BXW+.66,BY+s_*1.52+.3,.5)) for s_ in (-1,1)],'walnut','furn',bev=.008)
for s_ in (-1,1): ball('qs_pend',(BXW+.42,BY+s_*1.52,1.15),.07,'globe'); tube('qs_cord',[(BXW+.42,BY+s_*1.52,1.22),(BXW+.42,BY+s_*1.52,CH-.04)],.004,'dark','furn',6)
boxes('qs_bench',[((BXW+2.75,BY-.9,.2),(BXW+3.2,BY+.9,.44))],'leather','furn',bev=.045); boxes('qs_bench_legs',[((BXW+2.8,BY+y,0),(BXW+3.15,BY+y+.03,.2)) for y in (-.85,.82)],'bronze','furn'); boxes('qs_rug',[((BXW+.5,BY-2.5,.02),(BXW+4.9,BY+2.5,.034))],'rug','furn')
boxes('qs_slats',[((BXW+.14,y,CH-.16),(BXW+3.5,y+.04,CH-.1)) for y in np.arange(BY-1.9,BY+1.9,.072)],'walnut'); boxes('qs_slat_glow',[((BXW+.14,BY-1.9,CH-.05),(BXW+3.5,BY+1.9,CH-.045))],'slatglow')
place(made(tub,'leather'),8.3,BY-1.5,math.atan2(1.3,-2.6)); lathe('qs_ottoman',rprof(.3,.36,.1,6),(7.4,BY-.55,0),'leather',seg=48); lathe('qs_side',rprof(.2,.46,.02),(8.85,BY-.55,0),'trav',seg=40)
floorlamp(9.6,BY-2.); place(made(olive),9.8,YA-.9,2.57,0,1.2)

# ---------- wardrobe along the end wall; art and the door on the library side ----------
WX=np.arange(2.2,X1-.2,1.2); WZ=(.02,.5,1.0,2.2,2.7,CH-.14)
boxes('qw_back',[((WX[0],YE,0),(WX[-1],YE+.02,CH-.04))],'dark'); boxes('qw_frame',[((x-.02,YE,0),(x+.02,YE+.6,CH-.04)) for x in WX]+[((WX[0],YE,z),(WX[-1],YE+.6,z+.035)) for z in WZ],'walnut',rot90=True)
boxes('qw_led',[((WX[0]+.03,YE+.05,z-.012),(WX[-1]-.03,YE+.08,z-.004)) for z in WZ[2:]],'ledsoft'); boxes('qw_rail',[((WX[0]+.03,YE+.3,2.07),(WX[-1]-.03,YE+.32,2.09))],'bronze','furn'); CL={f'cloth{i}':[] for i in range(6)}
for x0,x1 in zip(WX,WX[1:]):
    x=x0+.08
    while x<x1-.1 and rq.random()<.94: w_=rq.uniform(.035,.07); CL[f'cloth{rq.randrange(6)}'].append(((x,YE+.08,2.07-rq.uniform(.75,1.02)),(x+w_,YE+.52,2.05))); x+=w_+.012
    for z in (.535,2.235): CL[f'cloth{rq.randrange(6)}']+=[((x0+.1+i*.36,YE+.1,z),(x0+.4+i*.36,YE+.5,z+rq.uniform(.08,.26))) for i in range(rq.randint(0,3))]
for m_,L_ in CL.items(): (L_ and boxes('qw_clothes',L_,m_,'furn',bev=.008))
boxes('qs_art',[((5.1,YA-.045,.95),(7.7,YA-.01,2.5))],'dark','furn'); boxes('qs_art_c',[((5.14,YA-.052,.99),(7.66,YA-.045,2.46))],'canvas','furn')
for cx_,cz_,r_,m_ in ((6.,1.7,.5,'forest'),(6.8,1.45,.34,'art')): lathe('qs_art_d',[(r_,0),(r_,.004)],(0,0,0),m_); GR['furn'][-1].data.transform(T((cx_,YA-.056,cz_))@Matrix.Rotation(math.pi/2,4,'X'))

# ---------- the bath, on the sunset side of the bed wall ----------
VXq=BXW-.15
boxes('qb_vanity',[((VXq-.62,BY-1.6,.52),(VXq,BY+1.6,.84))],'marble','furn',bev=.012); boxes('qb_shelf',[((VXq-.56,BY-1.5,.2),(VXq-.04,BY+1.5,.24))],'walnut','furn'); boxes('qb_towels',[((VXq-.5,BY-.3,.24),(VXq-.12,BY+.3,.24+.045*i)) for i in range(1,5)],'towel','furn',bev=.012)
for y in (BY-.8,BY+.8):
    lathe('qb_basin',[(.1,0),(.2,.02),(.24,.11),(.235,.13),(.215,.13),(.2,.06),(.0005,.04)],(VXq-.33,y,.84),'ivory',seg=48); tube('qb_tap',[(VXq-.08,y,.84),(VXq-.08,y,1.12),(VXq-.22,y,1.14)],.012,'bronze','furn',8)
    for r_,m_,d_ in ((.45,'halo',.02),(.41,'mirror',.035)): lathe('qb_mirror',[(r_,0),(r_,.012)],(0,0,0),m_,seg=64); GR['furn'][-1].data.transform(T((VXq-d_,y,1.6))@Matrix.Rotation(-math.pi/2,4,'Y'))
TBq=np.array([-4.6,BY]); tbq=lambda a_,b_: oval(a_,b_,2.4,56)+TBq
loft('qb_plinth',[(tbq(.85,1.4),.02),(tbq(.85,1.4),.07)],IM['nero'],resi,cap1=True,smooth=False); loft('qb_tub',[(tbq(.34,.78),.07),(tbq(.41,.9),.14),(tbq(.45,.95),.57),(tbq(.44,.94),.63),(tbq(.38,.87),.63),(tbq(.35,.84),.57),(tbq(.27,.74),.21)],IM['ivory'],resi,cap0=True,cap1=True)
tube('qb_tub_tap',[(-4.,BY+1.05,.07),(-4.,BY+1.05,1.0),(-4.3,BY+.95,1.03)],.016,'bronze','furn',8); lathe('qb_stool',rprof(.19,.44,.02),(-3.47,BY-1.2,0),'trav',seg=40); boxes('qb_stool_towel',[((-3.6,BY-1.32,.44),(-3.34,BY-1.08,.5))],'towel','furn',bev=.012); boxes('qb_rug',[((-3.2,BY-1.2,.02),(-1.2,BY+1.2,.034))],'rug','furn')
o=bxs('qb_shower_glass',[((-4.3,YE,0),(-4.26,YE+1.9,2.6)),((X0+.3,YE+1.9,0),(-4.3,YE+1.94,2.6))],skyglass,resi); o.visible_shadow=False; boxes('qb_shower_wall',[((X0+.3,YE,0),(-4.26,YE+.06,CH-.04))],'marble'); lathe('qb_rain',[(.2,0),(.2,.015)],(-5.3,YE+.95,2.5),'bronze',seg=40); tube('qb_rain_arm',[(-5.3,YE+.95,2.515),(-5.3,YE+.95,2.75),(-5.3,YE+.06,2.75)],.012,'bronze','furn',8)
for xl in (-2.2,-1.75): tube('qb_ladder',[(xl,YA-.5,0),(xl,YA-.12,2.)],.014,'teak','furn',8)
boxes('qb_ladder_r',[((-2.2,YA-.5+.19*(.5+i*.5),.5+i*.5),(-1.75,YA-.47+.19*(.5+i*.5),.52+i*.5)) for i in range(4)],'teak','furn'); boxes('qb_ladder_t',[((-2.16,YA-.52+.19,.62),(-1.79,YA-.43+.19,1.0)),((-2.16,YA-.25,1.1),(-1.79,YA-.16,1.53))],'towel','furn',bev=.01)
place(made(olive),-5.8,YA-1.,4.57,0,1.2)

# ---------- sheers at the corners, light ----------
for xg in (X1-.25,X0+.25):
    drape('drape',(xg,YA-.25,0),(xg,YA-.95,0),7); GR['furn'][-1].data.materials[0]=sheer; drape('drape',(xg,YE+.95,0),(xg,YE+.25,0),7); GR['furn'][-1].data.materials[0]=sheer
QSP=((BXW+1.4,BY-1.7,150),(BXW+1.4,BY+1.7,150),(BXW+3.4,BY,220),(8.1,BY-1.2,220),(6.4,YA-.9,260),(1.4,YA-.9,240),(VXq-.6,BY-.8,240),(VXq-.6,BY+.8,240),(-4.6,BY,300),(-5.3,YE+1.,180),(-5.,YA-.9,180),(-2.,YA-.9,180),(-2.2,BY,170))+tuple((x,YE+1.1,240) for x in np.arange(2.8,X1-.5,1.8))
# ---------- the north end: entrance hall, two guest suites ----------
YF=15.9; HX=1.75
boxes('nh_end',[((X0,YF,0),(-.75,YF+.2,CH)),((.75,YF,0),(X1,YF+.2,CH)),((-.75,YF,2.6),(.75,YF+.2,CH))],'charcoal'); boxes('nh_walls',[((s_*HX-.06,YR,0),(s_*HX+.06,10.45,CH)) for s_ in (-1,1)]+[((s_*HX-.06,11.45,0),(s_*HX+.06,YF,CH)) for s_ in (-1,1)]+[((s_*HX-.06,10.45,2.6),(s_*HX+.06,11.45,CH)) for s_ in (-1,1)],'wall')
boxes('nh_open',[((min(s_*.75,s_*.715),YF-.03,0),(max(s_*.75,s_*.715),YF+.23,2.6)) for s_ in (-1,1)]+[((-.75,YF-.03,2.565),(.75,YF+.23,2.6))],'bronze')   # an open way through to the gallery; the front door itself, locked, is at its far end, facing the lifts: lift_lobby.py
boxes('nh_rug',[((-.85,8.,.02),(.85,15.2,.034))],'rug','furn'); boxes('nh_console',[((HX-.5,12.2,.74),(HX-.06,14.2,.8))],'walnut','furn',bev=.006); boxes('nh_console_l',[((HX-.44,y,0),(HX-.4,y+.04,.74)) for y in (12.26,14.1)],'bronze','furn')
for y in (12.45,13.95): lathe('nh_lamp_b',[(.05,0),(.03,.04),(.012,.06),(.012,.3)],(HX-.28,y,.8),'bronze',seg=20); lathe('nh_lamp',[(.1,0),(.13,.22)],(HX-.28,y,1.08),'lampsh',seg=32)
for r_,m_,d_ in ((.5,'halo',.02),(.46,'mirror',.035)): lathe('nh_mirror',[(r_,0),(r_,.012)],(0,0,0),m_,seg=64); GR['furn'][-1].data.transform(T((HX-.06-d_,13.2,1.65))@Matrix.Rotation(-math.pi/2,4,'Y'))
boxes('nh_slats',[((-HX+.06,y,0),(-HX+.096,y+.042,CH-.04)) for y in np.arange(11.55,YF-.05,.058)],'walnut',rot90=True); boxes('nh_bench',[((-HX+.12,12.3,.2),(-HX+.56,14.,.44))],'leather','furn',bev=.045); boxes('nh_bench_l',[((-HX+.18,y,0),(-HX+.5,y+.03,.2)) for y in (12.36,13.91)],'bronze','furn')
for y in (9.2,11.4,13.6): ball('nh_pend',(0,y,2.35),.07,'globe'); tube('nh_cord',[(0,y,2.41),(0,y,CH-.04)],.004,'dark','furn',6)
boxes('ng_walls',[((X0,10.2,0),(-3.1,10.32,CH)),((-2.1,10.2,0),(-HX,10.32,CH)),((HX,10.2,0),(2.1,10.32,CH)),((3.1,10.2,0),(6.7,10.32,CH)),((6.6,YR,0),(6.72,10.2,CH))],'wall')
place(made(bed2,'forest'),-HX-.06,13.3,math.pi/2); place(made(bed2,'leather'),HX+.06,13.2,-math.pi/2)   # the west bed looks at the sunset, the east bed at the ocean
place(made(wardrobe,3,1.15),-2.2,YF-.01,math.pi); place(made(wardrobe,3,1.2),6.2,YF-.01,math.pi)
for s_ in (0,1): place(made(tub,'boucle'),8.9,12.1+2.2*s_,math.pi+(.35 if s_ else -.35))
lathe('ng_table',rprof(.26,.42,.02),(9.3,13.2,0),'trav',seg=48); place(made(olive),9.9,15.1,1.,0,1.1); place(made(olive),-6.,11.2,2.,0,1.05); place(made(tub,'boucle'),-5.7,14.4,-.5)
place(made(vanity,2.,1),-4.75,10.19,math.pi); place(made(vanity,2.8,2),4.85,10.19,math.pi); place(made(shower,1.5,1.35),-6.5,YR+.12,0.); place(made(shower,1.5,1.35),5.05,YR+.12,0.); place(made(wcp),-2.4,YR+.12,0.); place(made(wcp),2.5,YR+.12,0.)
o=bxs('ng_glass',[((-4.98,YR+.12,0),(-4.95,YR+1.5,2.3)),((5.,YR+.12,0),(5.03,YR+1.5,2.3))],skyglass,resi); o.visible_shadow=False
boxes('ng_art',[((4.4,10.32,1.1),(5.9,10.36,2.3))],'dark','furn'); boxes('ng_art_c',[((4.44,10.36,1.14),(5.86,10.366,2.26))],'canvas','furn')   # a picture on the back of the bathroom wall
for cx_,cz_,r_,m_ in ((4.95,1.62,.36,'art'),(5.4,1.86,.23,'walnut')): lathe('ng_art_d',[(r_,0),(r_,.004)],(0,0,0),m_); GR['furn'][-1].data.transform(T((cx_,10.368,cz_))@Matrix.Rotation(-math.pi/2,4,'X'))
boxes('ng_desk',[((7.4,8.2,.72),(9.6,8.95,.76))],'walnut','furn',bev=.006); boxes('ng_desk_l',[((x,8.25,0),(x+.03,8.9,.72)) for x in (7.5,9.47)],'bronze','furn'); place(made(dchair,'leather'),8.5,9.4,-math.pi/2); lathe('ng_dl',[(.07,0),(.09,.02),(.05,.12),(.03,.3)],(9.2,8.6,.76),'bronze'); lathe('ng_ds',[(.15,0),(.115,.2),(.113,.2),(.148,0)],(9.2,8.6,1.02),'lampsh')
for xg in (X1-.25,X0+.25):
    for a_,b_ in ((YR+.25,YR+.95) if xg>0 else (10.45,11.15),(YF-.95,YF-.25)): drape('drape',(xg,a_,0),(xg,b_,0),7); GR['furn'][-1].data.materials[0]=sheer
QSP+=((0,8.4,330),(0,10.95,360),(0,13.2,330),(0,15.,300),(-1.1,12.4,260),(-1.1,14.2,260),(1.,13.2,220),(-3.4,13.3,240),(-5.6,12.,170),(-4.7,8.8,220),(-2.6,8.8,170),(4.2,13.2,240),(8.4,13.2,220),(6.4,11.,170),(4.8,8.8,240),(2.7,8.8,170),(8.5,8.6,200),(-3.9,YF-1.2,220),(4.4,YF-1.2,220))
area(resi,(-4.2,13.2,CH-.3),3.,110,W); area(resi,(5.6,13.2,CH-.3),4.,140,W)
for x,y,pw in QSP: spot(x,y,pw*.62,98,CH-.06,(1,.74,.50),resi)   # wide cones, so the pools of light on the floor run into each other
area(resi,(5.2,BY,CH-.3),4.,170,W); area(resi,(-2.6,BY,CH-.3),3.,190,W); bm=bmesh.new()
for x,y,_ in QSP: bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.04,matrix=T((x,y,CH-.036))@Matrix.Rotation(math.pi,4,'X'))
obj('qs_downlights',bm,down,resi)
for g,v in GR.items():
    for o in v[n0[g]:]: S.collection.objects.unlink(o); resi.objects.link(o)
tick('residence ends')
