# Builders for detailed interior pieces, taken from the test room script: boxes that can be bent, turned shapes, tubes, pillows, drapes, the olive tree.
# Loaded with exec() after tower_lib.py. Needs S (the scene) and IM (materials by name). Every piece gets tiling UVs in metres and joins GR[group].
GR={'arch':[],'furn':[],'plant':[]}
def add(name,bm,m,grp,smooth=False,rot90=False):
    if name not in ('leaves','art_sun'):   # every solid must face outwards, or its light bakes black
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(IM[m])
    for p in me.polygons: p.use_smooth=smooth
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=p.normal; k=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co
            q=(c.y,c.z) if k==0 else (c.x,c.z) if k==1 else (c.x,c.y)
            uv.data[li].uv=(q[1]*.25,q[0]) if rot90 and k!=2 else q
    GR[grp].append(o); return o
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
def drape(name,p0,p1,folds):   # hangs to the height H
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
def leafs(bm,p,d,n):
    for _ in range(n):
        q=p+Vector([random.gauss(0,.055) for _ in range(3)]); a=(d+Vector([random.gauss(0,.8) for _ in range(3)])).normalized(); s=a.cross(Vector([random.gauss(0,1) for _ in range(3)])).normalized(); up=a.cross(s); L=random.uniform(.05,.085); w=L*.16
        v=[bm.verts.new(x) for x in (q,q+a*L*.5+s*w+up*.004,q+a*L,q+a*L*.5-s*w+up*.004)]; bm.faces.new(v)
def branch(p,d,L,r,lv):
    pts=[p]; q=p.copy(); dd=d.copy()
    for _ in range(6): dd=(dd+Vector([random.gauss(0,.11) for _ in range(3)])+Vector((0,0,.05))).normalized(); q=q+dd*L/6; pts.append(q.copy())
    tube('branch',pts,lambda t:r*(1-.45*t),'bark','plant',7)
    if lv==0:
        for q in pts[1:]: leafs(lb,q,dd,34)
        return
    for i in range(3 if lv>1 else 4):
        a=2*math.pi*i/3+random.random(); nd=(dd*.75+Vector((math.cos(a),math.sin(a),.35))*.75).normalized(); branch(pts[-1-(i%2)],nd,L*.62,r*.55,lv-1)
