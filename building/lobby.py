# Where you come in from the road: a double-height glass lobby between the towers, and from it a gallery on each side to that tower's lifts.
# Loaded with exec() by build_tower.py after the interiors, whose furniture and materials it uses.
# Building coordinates: x toward the ocean, y north, z=0 on the ground. The deck above is at ZD; the lobby rises through a notch in it.
n0={g:len(v) for g,v in GR.items()}; rl_=random.Random(8); LT=9.2; H=LT; LGY=38.; LGX=-36.   # LT: the lobby's ceiling. LGY: how far along the road the galleries run; LGX: their back wall
LX0,LX1,LY1=LBX0,LBX1,LBY; LTY=33.75   # LTY: the line of the passage to each tower's lifts
SL_=ZD-.5
# ---------- floor, back wall with the reception, side walls ----------
boxes('lo_floor',[((LX0,-LY1,0),(LX1,LY1,.06))]+[((LX0,min(s_*LY1,s_*LGY),0),(LGX,max(s_*LY1,s_*LGY),.06)) for s_ in (-1,1)]+[((LGX,s_*LTY-3.25,0),(-20.,s_*LTY+3.25,.06)) for s_ in (-1,1)],'trav')
boxes('lo_floor_in',[((LX0+1.2,-LY1+1.2,.06),(LX1-1.2,LY1-1.2,.065))],'marble')
boxes('lo_back',[((LX1-.1,-LY1,0),(LX1+.3,LY1,LT))],'marble'); boxes('lo_back_slats',[((LX1-.16,y,0),(LX1-.1,y+.07,LT)) for y in np.arange(-6.,5.95,.11)],'walnut',rot90=True)
# The name on the wood behind the reception. The same letters as in the site's src/name.js: change both when you change the name, 100 units tall; the H is the two towers and their bridge
def nm_line(P,w):   # a drawn line of the letter as flat pieces w wide; slanted lines are cut level at the top and the foot
    R=[]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        L_=math.hypot(x1-x0,y1-y0)
        if L_<.01: continue
        if abs(x1-x0)>.5 and abs(y1-y0)>L_*.6 and L_>30:
            h_=w/2*L_/abs(y1-y0); at=lambda v:x0+(x1-x0)*(v-y0)/(y1-y0); a_,b_=max(0,min(y0,y1)),min(100,max(y0,y1)); R.append([(at(a_)-h_,a_),(at(a_)+h_,a_),(at(b_)+h_,b_),(at(b_)-h_,b_)])
        else: nx,ny=-(y1-y0)/L_*w/2,(x1-x0)/L_*w/2; ex,ey=(x1-x0)/L_*.35,(y1-y0)/L_*.35; R.append([(x0+nx-ex,y0+ny-ey),(x0-nx-ex,y0-ny-ey),(x1-nx+ex,y1-ny+ey),(x1+nx+ex,y1+ny+ey)])
    return R
def nm_arc(cx,cy,r,a0,a1,n=26): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def nm_letter(c,w):
    h=w/2; a_,b_=(48-h)/2,(52-h)/2; r_=(54-w)/2
    return {'A':(90,[[(5.5,104),(45,-3)],[(45,-3),(84.5,104)],[(17.5,74-h),(72.5,74-h)]]),'S':(60,[[(59.75,h)]+nm_arc(27.25,h+a_,a_,270,90)+[(33.75,48)]+nm_arc(33.75,48+b_,b_,-90,90)+[(3.25,100-h)]]),
            'H':(74,[[(h,6),(h,100)],[(74-h,-14),(74-h,100)],[(h,31),(74-h,31)]]),'I':(w,[[(h,0),(h,100)]]),'K':(76,[[(h,0),(h,100)],[(71,-4.6),(h,59.5)],[(28.5,41),(70.7,104)]]),'T':(70,[[(0,h),(70,h)],[(35,0),(35,100)]]),
            'O':(100,[nm_arc(50,50,50-h,0,360,60)]),'W':(130,[[(5,-4),(36.5,104)],[(36.5,104),(65,-4)],[(65,-4),(93.5,104)],[(93.5,104),(125,-4)]]),'E':(54,[[(h,0),(h,100)],[(0,h),(54,h)],[(0,48),(50,48)],[(0,100-h),(54,100-h)]]),'R':(66,[[(h,0),(h,100)],[(0,h),(36,h)]+nm_arc(36,h+r_,r_,-90,90)+[(0,54-h)],[(33,50),(60,104)]])}[c]
def nm_sign(text,x,z,cap,w,front,back,m,name):   # letters standing off a wall that faces the road; read from the west, so they run from north to south
    u=0; Q=[]
    for i,c in enumerate(text):
        if c==' ': u+=34; continue
        wd,LS_=nm_letter(c,w); Q+=[[(u+px,py) for px,py in q] for P in LS_ for q in nm_line(P,w)]; u+=wd+22+{'KA':-12,'TO':-8,'OW':-6}.get(text[i:i+2],0)
    u-=22; k=cap/100; bm=bmesh.new()
    for i,q in enumerate(Q):
        d_=(i%5)*.0004; F_=[bm.verts.new((x-front-d_,(u/2-px)*k,z+(100-py)*k)) for px,py in q]; B_=[bm.verts.new((x-back,v.co.y,v.co.z)) for v in F_]; bm.faces.new(F_); bm.faces.new(B_[::-1])
        for j in range(4): bm.faces.new((F_[j],B_[j],B_[(j+1)%4],F_[(j+1)%4]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return obj(name,bm,m,home)
nm_sign('ASHIKA TOWER',LX1-.16,3.55,.74,13,.075,.045,emis('nm_face',(1,.88,.70),3.2),'lo_name'); nm_sign('ASHIKA TOWER',LX1-.16,3.55,.74,15,.044,.02,simple('nm_brass',(.30,.20,.11),.35,1.),'lo_name_back')   # lit faces on a dark bronze back, so every letter reads from the door
boxes('lo_back_glow',[((LX1-.13,s_*6.12-.03,0),(LX1-.1,s_*6.12+.03,LT)) for s_ in (-1,1)],'glow')
boxes('lo_desk',[((LX1-3.6,-3.4,.06),(LX1-2.8,3.4,1.14))],'trav',bev=.02); boxes('lo_desk_top',[((LX1-3.7,-3.5,1.14),(LX1-2.7,3.5,1.2))],'walnut','furn',bev=.006); boxes('lo_desk_glow',[((LX1-3.64,-3.3,.1),(LX1-3.6,3.3,.14))],'glow')
for y in (-2.4,2.4): lathe('lo_dl_b',[(.09,0),(.05,.06),(.018,.1),(.018,.42)],(LX1-3.2,y,1.2),'bronze',seg=24); lathe('lo_dl',[(.16,0),(.2,.32)],(LX1-3.2,y,1.58),'lampsh',seg=40)
boxes('lo_side',[((LGX,s_*LY1-.15,0),(LX1,s_*LY1+.15,ZD+.02)) for s_ in (-1,1)],'wall'); boxes('lo_portal',[((LX0+.1,s_*LY1-.2,SL_-.1),(LGX+.1,s_*LY1+.2,SL_+.5)) for s_ in (-1,1)],'bronze')

# ---------- the glass: the tall front on the road, the two sides above the deck, the galleries' fronts ----------
bm=bmesh.new(); mu=bmesh.new()
def pane(x0,y0,x1,y1,z0,z1):
    t1=random.gauss(0,.004); nx,ny=y1-y0,-(x1-x0); l=math.hypot(nx,ny); nx/=l; ny/=l; bm.faces.new([bm.verts.new(v) for v in ((x0-nx*t1,y0-ny*t1,z0),(x1+nx*t1,y1+ny*t1,z0),(x1+nx*t1,y1+ny*t1,z1),(x0-nx*t1,y0-ny*t1,z1))])
    bmesh.ops.create_cube(mu,size=1,matrix=T((x0,y0,(z0+z1)/2))@Matrix.Diagonal((.09,.09,z1-z0,1)))
for y in np.arange(-LY1,LY1-.1,2.5): pane(LX0,y,LX0,y+2.5,.06,LT)
for s_ in (-1,1):
    for x in np.arange(LX0,LX1-.5,2.3): pane(x,s_*LY1,min(x+2.3,LX1),s_*LY1,ZD+.02,LT)
    for y in np.arange(LY1,LGY-.1,2.3): pane(LX0,s_*y,LX0,s_*(y+2.3),.06,SL_)
o=obj('lo_glass',bm,wglass,home); o.visible_shadow=False; obj('lo_mull',mu,bronze,home)
boxes('lo_beam',[((LX0-.06,-LY1,3.3),(LX0+.06,LY1,3.42))],'bronze'); boxes('lo_doorway',[((LX0-.5,s_*2.6-.08,0),(LX0+.5,s_*2.6+.08,3.3)) for s_ in (-1,1)]+[((LX0-.5,-2.68,3.2),(LX0+.5,2.68,3.36))],'bronze')
bxs('lo_gal_end',[((LX0,min(s_*LGY,s_*(LGY+.3)),0),(LGX,max(s_*LGY,s_*(LGY+.3)),SL_)) for s_ in (-1,1)],trav,home)

# ---------- the roof: a thin white plate that runs out over the drop-off ----------
RF=rrect(-53.5,LX1+2.2,-17.6,17.6,3.4); loft('lo_roof',[(off(RF,-.14),LT),(off(RF,-.03),LT+.04),(RF,LT+.12),(RF,LT+.42),(off(RF,-.04),LT+.52),(off(RF,-.16),LT+.55)],white,home,True,True)
loft('lo_roof_in',[(rrect(-51.9,LX1+.6,-16.,16.,2.2),LT+.57)],rfs,home,cap1=True); bxs('lo_roof_sky',[((LX0+2.,s_*6.-3.6,LT+.55),(LX1-3.,s_*6.+3.6,LT+.8)) for s_ in (-1,1)],white,home,.03); bxs('lo_roof_glow',[((LX0+2.4,s_*6.-3.2,LT+.8),(LX1-3.4,s_*6.+3.2,LT+.82)) for s_ in (-1,1)],emis('lo_sky',(1,.72,.46),.9),home)   # two rooflights over the lobby
bm=bmesh.new()
for y in (-15.6,-5.2,5.2,15.6): bmesh.ops.create_cone(bm,cap_ends=False,segments=20,radius1=.17,radius2=.17,depth=LT,matrix=T((-52.4,y,LT/2)))
obj('lo_cols',bm,white,home,True); bm=bmesh.new()
for x in np.arange(-51.5,-44.,2.4):
    for y in np.arange(-15,15.1,3.): bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.09,matrix=T((x,y,LT-.004))@Matrix.Rotation(math.pi,4,'X'))
for s_ in (-1,1):
    for y in np.arange(LY1+1.5,LGY,2.3): bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.07,matrix=T(((LX0+LGX)/2,s_*y,SL_-.004))@Matrix.Rotation(math.pi,4,'X'))
    for x in np.arange(LGX+1.,-20.5,2.3): bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.07,matrix=T((x,s_*LTY,SL_-.004))@Matrix.Rotation(math.pi,4,'X'))
obj('lo_down',bm,down,home)
for y in (-12,-4,4,12): plight(-48.5,y,LT-.6,260)

# ---------- the galleries and the lifts at the end of each passage ----------
for s_ in (-1,1):
    y0,y1=sorted((s_*LY1,s_*(LTY-3.25))); boxes('lo_gal_back',[((LGX,y0,0),(LGX+.2,y1,SL_))],'marble'); boxes('lo_gal_slats',[((LGX-.05,y,0),(LGX,y+.07,SL_)) for y in np.arange(y0+2.,y1-2.,.11)],'walnut',rot90=True)
    boxes('lo_pas_wall',[((LGX,s_*LTY+q_*3.25-.08,0),(-20.,s_*LTY+q_*3.25+.08,SL_)) for q_ in (-1,1)],'walnut',rot90=True); boxes('lo_lift_wall',[((-20.,s_*LTY-3.25,0),(-19.7,s_*LTY+3.25,SL_))],'marble')
    for y in (-2.05,0,2.05): boxes('lo_lift',[((-20.05,s_*LTY+y-.62,.06),(-20.,s_*LTY+y-.01,2.6)),((-20.05,s_*LTY+y+.01,.06),(-20.,s_*LTY+y+.62,2.6))],'bronze'); boxes('lo_lift_no',[((-20.05,s_*LTY+y-.2,2.75),(-20.,s_*LTY+y+.2,2.87))],'glow')
    boxes('lo_run',[((LX0+2.6,min(s_*(LY1+1),s_*(LGY-1.5)),.06),(LGX-2.4,max(s_*(LY1+1),s_*(LGY-1.5)),.075)),((LGX-1.5,s_*LTY-1.1,.061),(-21.5,s_*LTY+1.1,.076))],'rug','furn')
    for y in (21.,26.): boxes('lo_g_bench',[((LGX-1.1,s_*y-.9,.26),(LGX-.5,s_*y+.9,.5))],'leather','furn',bev=.045); boxes('lo_g_bl',[((LGX-1.04,s_*y+q_,.06),(LGX-.56,s_*y+q_+.03,.26)) for q_ in (-.85,.82)],'bronze','furn')
    for x in (-32.,-26.): spot(x,s_*LTY,500,70,SL_-.05,col=home)
    for y in (18.,24.,30.,35.5): spot((LX0+LGX)/2,s_*y,520,80,SL_-.05,col=home)
    spot(-21.2,s_*LTY,600,70,SL_-.05,col=home)

# ---------- the lounge: two rings of light over two curved sofas; tall olives by the glass; people ----------
CXL=-37.2
for r_,z_ in ((3.3,6.),(2.3,7.)): ci_=lambda q_: oval(q_,q_,2.,96)+np.array([CXL,0.]); loft('lo_ring',[(ci_(r_-.09),z_),(ci_(r_),z_),(ci_(r_),z_+.07),(ci_(r_-.09),z_+.07),(ci_(r_-.09),z_)],IM['ringm'],home,smooth=False); [tube('lo_ring_c',[(CXL+(r_-.05)*math.cos(a_),(r_-.05)*math.sin(a_),z_+.07),(CXL,0,LT)],.006,'dark','furn',5) for a_ in (0,2.09,4.19)]
for s_ in (-1,1):
    g=made(sofa); place(g,CXL,s_*8.4,-s_*math.pi/2,.06); lathe('lo_rug',rprof(3.8,.022,.01,3),(CXL,s_*8.4,.066),'rug','furn',128)
    for x,y,rr_,h in ((.4,-.2,.7,.33),(-.5,.45,.42,.42)): lathe('lo_tb',rprof(rr_,.075,.02),(CXL+x,s_*(8.4+y),h-.02),'trav',seg=80); lathe('lo_tl',rprof(rr_*.5,h-.09,.02),(CXL+x,s_*(8.4+y),.07),'trav',seg=48)
    for x in (-2.7,2.7): place(made(tub,'leather'),CXL+x,s_*5.4,math.atan2(s_*2.6,-x),.06)
    for x,y,tn in ((LX0+1.6,s_*13.2,2.36 if s_<0 else 0),(LX1-1.6,s_*13.2,1.57 if s_>0 else 0),(LX1-1.6,s_*7.8,2.36 if s_>0 else 0)): place(made(olive),x,y,x+tn,.06,2.5)   # tn: turned so that no branch goes through the glass or the walls
for x,y in ((-41.6,1.),(-40.8,1.6),(LX1-4.3,.6),(LX1-2.2,-1.),(LX1-2.2,1.2),(-39.5,21.),(-39.,-26.),(-29.,34.3),(-47.,-3.)): put(random.choice(PEO),x,y,.07,rl_.random()*6,rl_.uniform(.95,1.03),home)
for y in (-9.,3.5): put(cars[1 if y<0 else 2],-49.6,y,.03,0,1,home)
area(home,(CXL,-7.5,LT-.1),7.,1000,W); area(home,(CXL,7.5,LT-.1),7.,1000,W); area(home,(CXL+4,0,LT-.1),5.,550,W)
for y in (-9.,-4.5,0,4.5,9.): spot(LX1-1.,y,950,46,LT-.1,col=home)
for y in (-2.4,2.4): spot(LX1-3.4,y,520,44,LT-.1,col=home)
for g_,v in GR.items():
    for o in v[n0[g_]:]: S.collection.objects.unlink(o); home.objects.link(o)
tick('lobby')
