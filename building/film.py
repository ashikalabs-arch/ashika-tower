# The film: every sequence of pictures the site plays. Loaded by build_tower.py when the camera name is one of these (a:b = first frame and one past the last):
#   arrive:a:b   how the site opens: the finished towers at dusk, the camera swinging round from the south-east and settling facing them from the ocean
#   ring:a:b     the turn round the building; picture 0 is where the arrival ends. ring:0:1 also writes public/film/meta.json, which the site needs to light the homes
#   fly:a:b      the flight to the top of the north tower. The site plays only pictures 0 to F0, so render fly:0:39: from there the camera rises over the roof
#   flyr:a:b     a flight into the bridge residence, not used
#   rise:a:b     leaves the penthouse flight at picture F0 and goes up to look down on the roof;  top:0:1  that last view with the roof left out and the walls cut, as in a model.
#                LIT=S or LIT=N is the home being looked at; the other one has its lights turned down to DIM of what they were
#   riser:a:b    from ring picture 0 straight up and over, like a crane, until the camera looks down on both towers from above; then down between them to the sky pool (NRB pictures).
#                riser:0:1 with ONLY=<NRB-1> at full size is the picture that fades away on the site;  topr:0:1  the apartment under the pool, same camera
#   door:a:b     from the road in through the lobby's front doors; the cameras come from a file, CAMLIST, worked out from the page's own path in src/into.js (door_cams.mjs)
#   pano:a:b     the all-round pictures inside: one fixed standing point a room, looked round from, not walked through. NAMES=ph_living,... picks them by name
# Each picture is saved as <output name><frame number>.jpg. `npm run render` (render.mjs) knows which of them to call, at what size, and where the pictures go.
NF,NR,NA,NRISE,F0,NRB=72,120,72,28,38,76; mode,fa,fb=CAMN.split(':')[0],int(CAMN.split(':')[1]),int(CAMN.split(':')[2]); asp=(2,1) if mode=='pano' else (16,10); env=__import__('os').environ.get
def ease(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
RD,REL,RTZ=float(env('RD','480')),math.radians(float(env('REL','8'))),float(env('RTZ','93'))   # how far, how high and at what height the ring looks
def ring_pose(i): a_=2*math.pi*i/NR; return Vector((RD*math.cos(REL)*math.cos(a_),RD*math.cos(REL)*math.sin(a_),RTZ+RD*math.sin(REL))),Vector((0,0,RTZ)),35.
PE,TE,_=ring_pose(0); TZ=ZP+NFN*PIT
def keys(o,L): return np.array([(p_[0]+o[0],p_[1]+o[1],p_[2]+o[2]) if p_ is not None else (0,0,0) for p_ in L],float)
FK=keys((0,CY,TZ),[None,(210,-58,14),(66,-17,12),(33,-7.2,4.2),(21.5,-5.6,2.1),(15.5,-6.6,1.75),(10.9,-8.3,1.6)]); FK[0]=PE   # up to the top of the north tower, over the pool, in through the open glass, past the sofa
FT=keys((0,CY,TZ),[None,(20,-3,2),(6,-4,2),(8,-5.5,1.6),(5,-6.2,1.5),(3,-7.2,1.4),(2.6,-8.9,1.35)]); FT[0]=TE
RK=keys((0,0,ZR),[None,(180,-9,10),(50,-3.6,3.),(16.5,-2.5,1.9),(12.,-2.2,1.65),(9.4,-2.15,1.55)]); RK[0]=PE   # to the upper bridge, through its ocean glass, down between the two leather chairs
RT=keys((0,0,ZR),[None,(10,0,1),(0,-1.4,1.2),(0,-1.6,1.3),(-2,-1.2,1.2),(-3.5,-1.,1.1)]); RT[0]=TE
def fly_pose(i,K=FK,TG=FT):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; d/=d[-1]; u=ease(i/(NF-1)); s=min(len(K)-2,int(np.searchsorted(d,u,'right'))-1); f=(u-d[s])/(d[s+1]-d[s])
    def cr(Q): p0,p1,p2,p3=Q[max(s-1,0)],Q[s],Q[s+1],Q[min(s+2,len(Q)-1)]; return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
    return Vector(cr(K)),Vector(cr(TG)),35.-13.*ease((u-.55)/.4)
def arrive_pose(i):   # starts already moving and slows to rest; a little further out and higher at the start
    e=1-(1-i/(NA-1))**3; a_=-math.radians(48)*(1-e); d=RD*(1+.10*(1-e)); el=REL+math.radians(3)*(1-e); return Vector((d*math.cos(el)*math.cos(a_),d*math.cos(el)*math.sin(a_),RTZ+d*math.sin(el))),Vector((0,0,RTZ)),35.
TOPX,TOPY,TOPD,TOPE,TOPL=[float(x) for x in env('TOPCAM','0,-1.6,74,63,35').split(',')]; TOPE=math.radians(TOPE)   # the penthouses from above: centre, distance, how steeply it looks down, lens
CTOP=Vector((TOPX,CY+TOPY,TZ+1.2)); WCUT=2.75   # what that view looks at, and the height at which walls are cut in it
def rise_pose(i):
    p0,t0,l0=fly_pose(F0); k=ease(i/(NRISE-1)); o=p0-CTOP; a0,r0,h0=math.atan2(o.y,o.x),math.hypot(o.x,o.y),o.z; a1,r1,h1=-math.pi/2,TOPD*math.cos(TOPE),TOPD*math.sin(TOPE)
    a_,r_,h_=a0+(a1-a0)*k,r0+(r1-r0)*k,h0+(h1-h0)*k; return CTOP+Vector((r_*math.cos(a_),r_*math.sin(a_),h_)),t0.lerp(CTOP,k),l0+(TOPL-l0)*k
RTD=float(env('RTOPD','33.6')); RTY=float(env('RTOPY','0')); RCUT=2.75   # the bridge residence from above: how high the camera hangs over it, where along the bridge it is centred, where the cut is made
def riser_pose(i):   # one move with no turn in it: the camera keeps looking at the bridge while it climbs, so the ocean stays at the bottom of the picture and north to the right
    k=i/(NRB-1); up=ease(k/.62); dn=ease((k-.44)/.56); el=REL+(math.pi/2-REL)*up; C=Vector((0,0,RTZ)).lerp(Vector((2.*dn,RTY*dn,ZR+1.)),up); d=RD+(262.-RD)*up; d=d+(RTD-d)*dn   # up over the towers, and before it has quite stopped, down to the pool
    p=C+Vector((d*math.cos(el),0,d*math.sin(el))); return p,__import__('mathutils').Euler((math.pi/2-el,0,math.pi/2),'XYZ').to_quaternion(),35.
# standing points inside: apartment, room, its title on the site, where you stand, what you face first, where its point sits on the view from above
PANOS=[('ph','living','Living',PH((10.9,-8.3,1.6)),PH((17.2,-3.2,1.25)),PH((15.2,-5.2,1.))),('ph','kitchen','Kitchen',PH((11.7,-6.9,1.6)),PH((5.4,-5.4,1.15)),PH((8.3,-6.,1.))),('ph','dining','Dining',PH((7.,-8.7,1.6)),PH((10.6,-11.25,.9)),PH((9.,-10.75,1.))),('ph','hall','Entrance hall',PH((3.5,-6.35,1.6)),PH((3.22,-3.2,1.44)),PH((3.3,-6.6,1.))),
       ('ph','terrace','Terrace and pool',PH((21.5,-10.9,1.7)),PH((26.2,-4.2,.7)),PH((21.9,-8.2,1.))),('ph','guest','Guest suite',PH((.1,-12.2,1.6)),PH((-1.05,-8.6,1.)),PH((-1.1,-9.6,.8))),('ph','bath','Bath',PH((-12.55,-5.7,1.6)),PH((-12.5,-9.75,.9)),PH((-12.2,-9.75,.8))),('ph','bedroom','Primary bedroom',PH((-15.5,-1.55,1.6)),PH((-16.95,-5.9,.85)),PH((-15.6,-5.2,.8))),
       ('rs','living','Living',RS((2.9,.3,1.6)),RS((7.1,-5.2,1.05)),RS((6.3,-3.5,.4))),('rs','library','Dining and library',RS((.2,-4.6,1.6)),RS((-4.,-.4,.95)),RS((-3.3,-1.2,1.))),('rs','kitchen','Kitchen',RS((2.1,2.6,1.6)),RS((7.4,5.6,1.05)),RS((6.2,4.75,1.))),
       ('rs','bedroom','Primary bedroom',RS((8.1,-9.7,1.6)),RS((3.4,-12.2,.85)),RS((3.6,-11.7,.7))),('rs','bath','Bath',RS((-1.5,-10.1,1.6)),RS((-4.9,-12.,.7)),RS((-4.6,-11.7,.8))),('rs','guest','Guest suite',RS((6.7,11.7,1.6)),RS((3.1,13.5,.9)),RS((4.6,13.2,.7))),('rs','hall','Entrance hall',RS((0.,10.95,1.6)),RS((0.,20.,1.4)),RS((0.,8.5,1.))),('rs','lifts','Front door and lifts',RS((0.,27.7,1.6)),RS((0.,24.9,1.45)),RS((0.,13.6,1.))),
       ('lb','lobby','The Lobby',(-41.,0.,1.66),(-31.,0.,2.9),(0,0,0))]
PANOS+=[('pn',k_,t_,*[(q_[0],2*CY-q_[1],q_[2]) for q_ in (p_,l_,n_)]) for a_,k_,t_,p_,l_,n_ in PANOS if a_=='ph']   # the north home, in a mirror (pictures 17 to 24)
for h_,H_ in MYN.items():   # your own homes, from my-homes.json. window: 1 is the leftmost when you look out; right: metres to the right of its middle; back: metres from the glass; look: degrees to the right of straight out
    if h_ not in OWNB: print('NO SUCH HOME',h_,flush=True); continue
    F_,B_=OWNB[h_]
    for r_ in H_.get('rooms',[]):
        if 'window' not in r_: continue   # a picture made somewhere else
        if not 1<=int(r_['window'])<=len(B_): print('NO SUCH WINDOW',h_,r_['window'],'of',len(B_),flush=True); continue
        M_=F_@BAY[B_[len(B_)-int(r_['window'])]]; d_=math.radians(float(r_.get('look',0))); s_=Vector((float(r_.get('right',0)),-float(r_.get('back',3)),1.6)); PANOS.append((h_,r_['key'],r_['title'],tuple(M_@s_),tuple(M_@(s_+Vector((math.sin(d_)*4,math.cos(d_)*4,-.3)))),None))
FOVH={'ph_dining':84,'ph_hall':92,'ph_guest':84,'ph_bath':88,'rs_hall':84,'rs_lifts':88,'rs_living':86,'lb_lobby':88}   # how wide the site looks at first, in degrees across, where it is not the 78.6 of the flights
def around(p,q): return dict(yaw=math.atan2(q[1]-p[1],q[0]-p[0]),pitch=math.atan2(q[2]-p[2],math.hypot(q[0]-p[0],q[1]-p[1])))
if mode=='pano':
    import json
    json.dump([dict(apt=a_,key=k_,title=t_,at=[round(float(v_),2) for v_ in p_],**around(p_,q_),fov=FOVH.get(a_.replace('pn','ph')+'_'+k_,78.6)) for a_,k_,t_,p_,q_,_ in PANOS],open(H0+'/../public/pano/panos.json','w'))
    if env('WINDOWS'): F_,B_=OWNB[env('WINDOWS')]; PANOS=[(env('WINDOWS'),f'window-{w_+1}','',tuple(F_@BAY[k_]@Vector((0,-3,1.6))),(lambda v_: math.atan2(v_.y,v_.x))((F_@BAY[k_]).to_3x3()@Vector((0,1,0))),None) for w_,k_ in enumerate(reversed(B_))]
    if env('WINDOWS'):   # how much room there is: from the middle of each window to the walls, 2.5 m up, above the furniture
        bpy.context.view_layer.update(); dg_=bpy.context.evaluated_depsgraph_get()
        def far(M_,x,y,dx,dy):
            o_=M_@Vector((x,y,2.5)); d_=(M_.to_3x3()@Vector((dx,dy,0))).normalized(); h_=S.ray_cast(dg_,o_,d_,distance=12.); return (h_[1]-o_).length if h_[0] else 12.
        for w_,k_ in enumerate(reversed(B_)):
            M_=F_@BAY[k_]; b_=far(M_,0,-1.,0,-1)+1.; print(f'SPACE window {w_+1}: back wall {b_:.1f} m from the glass. Side walls, metres left and right of the middle: '+', '.join(f'{-far(M_,0,-y,-1,0):.1f} and {far(M_,0,-y,1,0):.1f} at {y:g} m from the glass' for y in (1.,2.5,4.,5.5) if y<b_),flush=True)
if mode=='ring' and fa==0:   # what the site needs to know to light the homes under the mouse
    import json
    ar=lambda i0,i1: .5*abs(sum(G[i%NP][0]*G[(i+1)%NP][1]-G[(i+1)%NP][0]*G[i%NP][1] for i in range(i0,i1)))
    json.dump(dict(NF=NF,NR=NR,NA=NA,ringD=RD,ringEl=REL,ringTz=RTZ,lens=35.,sensor=36.,PIT=PIT,ZP=ZP,CY=CY,FG=FG,FB=FB,SKY0=SKY0,floors=[NFN,NFS],E=E.round(3).tolist(),G=G.round(3).tolist(),P2=P2.round(3).tolist(),homesT=[h[:3] for h in HOMES_T],homesS=[h[:3] for h in HOMES_S],XB=[XB0,XB1],YB=YB),open(env('META',H0+'/../public/film/meta.json'),'w'))
cp,ct,lens=PE,TE,35.
if mode in ('fly','rise','top','pano'): cp=fly_pose(NF-1)[0]
def sea_only():   # MASK=1: the same picture in black and white: white where the ocean, the bay or the last metres of sand are seen, also through glass. The site moves the water there (src/sea.js)
    S.compositing_node_group=None; S.render.use_compositing=False; cy.use_denoising=False; cy.max_bounces=0; cy.transparent_max_bounces=64; S.view_settings.view_transform='Raw'; S.view_settings.look='None'; S.view_settings.exposure=0
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='BW'; S.render.image_settings.color_depth='8'; S.render.image_settings.compression=90
    for n_ in S.world.node_tree.nodes:
        if n_.type=='BACKGROUND': n_.inputs[1].default_value=0; [S.world.node_tree.links.remove(l_) for l_ in list(n_.inputs[1].links)]
    clear=[]
    for m_ in bpy.data.materials:
        nt=m_.node_tree
        if not nt: continue
        see=any(n_.type in ('BSDF_GLASS','BSDF_REFRACTION') or (n_.type=='BSDF_TRANSPARENT') or (n_.type=='BSDF_PRINCIPLED' and n_.inputs['Transmission Weight'].default_value>.3) for n_ in nt.nodes); see and clear.append(m_.name)
        out_=next((n_ for n_ in nt.nodes if n_.type=='OUTPUT_MATERIAL' and n_.is_active_output),None)
        if not out_: continue
        if m_.name=='ground': f_=gq.n('ShaderNodeEmission'); gq.L.new(gq.m('GREATER_THAN',gs_,-14.),f_.inputs[1])
        elif see: f_=nt.nodes.new('ShaderNodeBsdfTransparent')
        else: f_=nt.nodes.new('ShaderNodeEmission'); f_.inputs[0].default_value=(1,1,1,1); f_.inputs[1].default_value=float(m_.name=='sea')
        nt.links.new(f_.outputs[0],out_.inputs[0])
    print('CLEAR',clear,flush=True)
DNEAR=float(env('NEAR','120'))   # DEPTH maps hold DNEAR divided by the distance in metres: 1 is 120 m from the camera, 0 is the sky. The flights come much closer: NEAR=12
def depth_only():   # DEPTH=1: the same picture as a map of distances, one exact ray a point, glass left out; DEPTH=2: glass as if it were solid. From the two together (maps.py) the site works out every angle between two pictures (src/between.js)
    S.compositing_node_group=None; S.render.use_compositing=False; cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.samples=1; cy.max_bounces=0; cy.transparent_max_bounces=64; cy.pixel_filter_type='BOX'; cy.filter_width=.01
    S.view_settings.view_transform='Raw'; S.view_settings.look='None'; S.view_settings.exposure=0; S.view_settings.gamma=1; S.render.dither_intensity=0
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='BW'; S.render.image_settings.color_depth='16'; S.render.image_settings.compression=30
    for n_ in S.world.node_tree.nodes:
        if n_.type=='BACKGROUND': n_.inputs[1].default_value=0; [S.world.node_tree.links.remove(l_) for l_ in list(n_.inputs[1].links)]
    clear=[]
    for m_ in bpy.data.materials:
        nt=m_.node_tree
        if not nt: continue
        see=any(n_.type in ('BSDF_GLASS','BSDF_REFRACTION','BSDF_TRANSPARENT') or (n_.type=='BSDF_PRINCIPLED' and n_.inputs['Transmission Weight'].default_value>.3) for n_ in nt.nodes); see and clear.append(m_.name)
        out_=next((n_ for n_ in nt.nodes if n_.type=='OUTPUT_MATERIAL' and n_.is_active_output),None)
        if not out_: continue
        if see and env('DEPTH')=='1': f_=nt.nodes.new('ShaderNodeBsdfTransparent')
        else:
            f_=nt.nodes.new('ShaderNodeEmission'); z_=nt.nodes.new('ShaderNodeCameraData'); d_=nt.nodes.new('ShaderNodeMath'); d_.operation='DIVIDE'; d_.inputs[0].default_value=DNEAR
            nt.links.new(z_.outputs['View Distance' if mode=='pano' else 'View Z Depth'],d_.inputs[1]); nt.links.new(d_.outputs[0],f_.inputs[1])
        nt.links.new(f_.outputs[0],out_.inputs[0])
    print('CLEAR',clear,flush=True)
CAMS_={}
def open_doors():   # the lobby's front doors stand open: the glass and the bars between the two door posts end above the doorway
    for n_ in ('lo_mull','lo_glass'):
        for o in [o for o in bpy.data.objects if o.name.split('.')[0]==n_]:
            me=o.data; idx=set()
            for f_ in me.polygons:
                c_=o.matrix_world@f_.center
                if abs(c_.x-LBX0)<.3 and abs(c_.y)<(2.7 if n_=='lo_mull' else 2.45): idx.update(f_.vertices)
            k=0
            for i_ in idx:
                if me.vertices[i_].co.z<3.3: me.vertices[i_].co.z=3.34; k+=1
            print('HID doors',n_,k,flush=True); me.update()
def film_render():
    if mode=='door': open_doors()
    r=S.render; t1=time.time(); r.use_persistent_data=True; ext='png' if env('MASK') or env('DEPTH') else 'jpg'
    if env('MASK'): sea_only()
    if env('DEPTH'): depth_only()
    if mode not in ('ring','arrive'): cam.data.clip_start=.05 if mode=='pano' else .3
    if mode=='pano' and env('WINDOWS'): todo=range(len(PANOS))
    elif mode=='pano' and env('NAMES'): todo=[i for i,P_ in enumerate(PANOS) if f'{P_[0]}_{P_[1]}' in env('NAMES').split(',')]   # NAMES=ph_living,N.36.01_living
    else: todo=[int(x) for x in env('ONLY').split(',')] if env('ONLY') else range(fa,fb)   # ONLY=3,9: just these pictures
    said=[time.time()]
    def stats(s_,*_):   # a big picture takes minutes: say how far it is, every few seconds
        if time.time()-said[0]>4: said[0]=time.time(); print('AT',s_ if isinstance(s_,str) else '',flush=True)
    bpy.app.handlers.render_stats.append(stats)
    for i in todo:
        if mode=='pano':   # looks along +x at the middle of the picture, z up
            a_,k_,_,p_,o_,_=PANOS[i]; p_=RS([float(x) for x in env('AT').split(',')]) if env('AT') else p_; cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'; cam.location=p_; cam.rotation_euler=(math.pi/2,0,(o_ if env('WINDOWS') else 0)-math.pi/2); r.filepath=f'{NAME}{a_}_{k_}.{ext}'; bpy.ops.render.render(write_still=True); continue
        if mode=='door': c_=__import__('json').load(open(env('CAMLIST')))[i]; p,l=Vector(c_[:3]),c_[7]; cam.rotation_euler=__import__('mathutils').Quaternion(c_[3:7]).to_euler()
        elif mode in ('riser','topr'): p,q_,l=riser_pose(NRB-1 if mode=='topr' else i); cam.rotation_euler=q_.to_euler()
        else: p,t_,l=rise_pose(NRISE-1 if mode=='top' else i) if mode in ('rise','top') else fly_pose(i) if mode=='fly' else fly_pose(i,RK,RT) if mode=='flyr' else ring_pose(i) if mode=='ring' else arrive_pose(i); cam.rotation_euler=(t_-p).to_track_quat('-Z','Y').to_euler()
        cam.location=p; cam.data.lens=l; r.filepath=f'{NAME}{i:03d}.{ext}'
        if mode in ('top','topr'): cutaway(p); env('DEPTH') and depth_only(); r.filepath=NAME+(('pn' if env('LIT')=='N' else 'ph') if mode=='top' else 'rs')+'.'+ext
        CAMS_[i]=[round(v_,4) for v_ in (*cam.location,*cam.rotation_euler.to_quaternion(),cam.data.lens)]
        if not env('CAMS'): bpy.ops.render.render(write_still=True)
    if env('CAMS'): import json; json.dump([CAMS_[i] for i in sorted(CAMS_)],open(NAME+'cam.json','w'))
    print('OK',mode,fa,fb,round((time.time()-t1)/max(1,fb-fa),1),'s a frame',flush=True)
def dimmed(m,k):   # a copy of a material with whatever glows in it turned down
    m=m.copy(); nt=m.node_tree
    for n_ in list(nt.nodes):
        so=n_.inputs.get('Emission Strength') if n_.type=='BSDF_PRINCIPLED' else n_.inputs.get('Strength') if n_.type=='EMISSION' else None
        if so is None: continue
        if so.is_linked: mu_=nt.nodes.new('ShaderNodeMath'); mu_.operation='MULTIPLY'; mu_.inputs[1].default_value=k; nt.links.new(so.links[0].from_socket,mu_.inputs[0]); nt.links.new(mu_.outputs[0],so)
        else: so.default_value*=k
    return m
def evening(col,k):   # one of the two penthouses with its lights turned down, because the other one is being looked at
    D_={}
    for o in col.objects:
        if o.type=='LIGHT': o.data=o.data.copy(); o.data.energy*=k
        elif o.type=='MESH':
            for i_,m_ in enumerate(o.data.materials):
                if m_: D_.setdefault(m_.name,dimmed(m_,k)); o.data.materials[i_]=D_[m_.name]
def cutaway(p):   # one apartment from above, open like a model; writes where its points and captions sit in the picture
    import json; from bpy_extras.object_utils import world_to_camera_view as w2c
    if mode=='topr': cam.data.clip_start=1.+RTD-RCUT; ap,labels='rs',[('To the front door',RS((-1.25,13.,.1)))]   # looking straight down, the camera's near limit is the cut: nothing above it is drawn, and the light is untouched
    if mode=='topr':   # the walls stop a hand below the cut, so that their tops are seen and not their insides
        for o in resi.objects:
            if o.name.split('.')[0] in ('rs_ends','mw_slab','qs_end','qs_bedwall','qs_bedwall_slats','qs_bedwall_marble','nh_end','nh_walls','ng_walls','rs_portal','lib_frame','lib_back','kt_units','kt_marble','nh_slats'):
                for v in o.data.vertices: v.co.z=min(v.co.z,RCUT-.05)
    if mode=='top':
        N_=env('LIT','S')=='N'; ap,labels='pn' if N_ else 'ph',[('Lifts',PH((3.3,0,2.8))),('Fire stair',PH((-1.6,0,2.8)))]; evening(phalf if N_ else phalf_n,float(env('DIM','.16')))   # LIT: which of the two homes is the one being looked at;
        for o in list(phalf.objects)+list(phalf_n.objects):   # the lamps inside the stair would light the lid that covers the core in this view
            if o.type=='LIGHT' and abs(o.location.x)<5.2 and abs(o.location.y)<3.15: o.hide_render=True
        plants={o.name for o in list(phalf.objects)+list(phalf_n.objects) if o.name.startswith(('pot','leaves','branch','soil'))}; hid=[]
        for o in list(phalf.objects)+list(phalf_n.objects)+list(pent.objects):
            if o.type!='MESH' or not len(o.data.vertices): continue
            zs=[(o.matrix_world@v.co).z for v in o.data.vertices] if o.name not in ('ph_floor',) else [0.]
            if min(zs)>=WCUT: o.visible_camera=False; hid.append(o.name)   # the roof, the ceiling, the canopy: they still shape the light, but the camera looks through them
            elif max(zs)>WCUT and o.name not in plants and not o.name.startswith(('pot','leaves','branch','ph_hedge','rf_')):
                for v in o.data.vertices: v.co.z=min(v.co.z,WCUT)   # walls, glass and tall units are cut at one height
        print('HID',len(hid),hid[:14],flush=True)
        def flat(n_,quads,z_,m_): bm=bmesh.new(); [bm.faces.new([bm.verts.new((x_,y_,z_)) for x_,y_ in q_]) for q_ in quads]; o_=obj(n_,bm,m_,phalf); phalf_n.objects.link(o_); return o_
        rect=lambda a_,b_,c_,d_: ((a_,c_),(b_,c_),(b_,d_),(a_,d_))
        flat('ph_cut',[rect(-5.2,5.2,-3.236,0)],WCUT+.01,emis('ph_cut',(.40,.36,.32),.10))   # the core is solid: a stone-coloured cap with the signs a plan uses, a crossed square for each lift and the treads of the stair
        def ln(x0,y0,x1,y1,w=.045): d_=Vector((x1-x0,y1-y0)).normalized(); n_=Vector((-d_.y,d_.x))*w/2; return tuple((px+sx*n_.x,py+sx*n_.y) for px,py,sx in ((x0,y0,-1),(x1,y1,-1),(x1,y1,1),(x0,y0,1)))
        L_=[]
        for a_,b_ in (LA,LB): L_+=[ln(a_,-3.,b_,-3.),ln(b_,-3.,b_,-1.3),ln(b_,-1.3,a_,-1.3),ln(a_,-1.3,a_,-3.),ln(a_,-3.,b_,-1.3),ln(a_,-1.3,b_,-3.)]
        L_+=[ln(-4.9,-2.9,1.6,-2.9),ln(-4.9,-2.9,-4.9,0),ln(1.6,-2.9,1.6,0)]+[ln(x_,-2.9,x_,0,.025) for x_ in np.arange(-4.6,1.5,.3)]
        flat('ph_cut_line',L_,WCUT+.02,emis('ph_cut_line',(.80,.66,.46),.42))
    bpy.context.view_layer.update(); xy=lambda q_: (lambda v: dict(x=round(v.x,4),y=round(1-v.y,4)))(w2c(S,cam,Vector(q_)))
    ex={}
    if mode=='top':   # the outline of the neighbour's half in the picture, so that it can be chosen, and where its name goes
        q_=1 if ap=='ph' else -1; arc=[E[i] for i in range(NP) if E[i][1]*q_>=0]; arc=sorted(arc,key=lambda p_:math.atan2(p_[1],p_[0])*q_); ring_=[PH((e_[0],e_[1],0.)) for e_ in arc]+[PH((x_,0,WCUT if abs(x_)<22.3 else 1.9)) for x_ in (-29.2,-22.4,-22.2,0,22.2,22.4,30.3)]
        ex=dict(other=[[v_['x'],v_['y']] for v_ in (xy(p_) for p_ in ring_)],at=xy(PH((15.5,q_*7.2,.5)) if q_>0 else PH((13.,-6.6,.5))))
    json.dump(dict(**ex,pins=[dict(key=k_,title=t2,**xy(pin)) for a_,k_,t2,_,_,pin in PANOS if a_==ap],labels=[dict(text=t2,**xy(q_)) for t2,q_ in labels],F0=F0,NRISE=NRISE if ap=='ph' else NRB),open(H0+f'/../public/plan/{ap}.json','w'))
