# clash_check.py: builds the whole scene as the renders do, then finds every piece of furniture or tree that cuts into a wall, glass, a pool edge or another piece, in the rooms you furnished yourself (my_homes.py), or, with CHECK=all, in both penthouses, the bridge residence and the lobby. About 25 seconds.
# For your own rooms the places are given as you write them in my_homes.py: metres to the right of the middle of the window, metres from the glass, metres above the floor.
#   npm run render -- check        (or: check all. By hand, from this folder:  CHECK=all blender -b room.blend -P clash_check.py -- pano:0:0 64 1 none .75  and read the lines that begin with CL)
# In the ready homes these are meant to be there, not faults: bedside shelves through the headboard, hanging cords through the ceiling, pictures let into walls, doors slid into walls.
# "CL TREE" lines give the smallest turn or shift that frees a tree.
import os,sys,re,builtins
__file__=os.path.join(os.getcwd(),'build_tower.py'); FNAME=['build']; PC=[0]; TAG={}
def exec(t,*a):   # the scripts load one another with exec(): tag every piece with the line that made it, and every placed piece with its own number
    if isinstance(t,str):
        m=re.search(r'def place\(objs.*\n.*\n    for o in objs: o\.data\.transform\(Mx\)',t)
        if m: t=t.replace(m.group(0),m.group(0)+'\n    PC[0]+=1\n    for o in objs: TAG[o.name]=PC[0]')
        t=t.replace("    GR[grp].append(o); return o","    GR[grp].append(o); LN[o.name]=(grp,)+top_line(); return o")
    builtins.exec(t if not isinstance(t,str) else compile(t,'S%d'%len(SRC),'exec') if not SRC.append(t) else t,globals())
SRC=[]; LN={}
def top_line():
    f=sys._getframe(); L=[]
    while f: 
        if f.f_code.co_name=='<module>' and f.f_code.co_filename.startswith('S'): L.append((f.f_code.co_filename,f.f_lineno))
        f=f.f_back
    return L[0] if L else ('?',0)
builtins.exec(compile(open(__file__).read(),__file__,'exec'),globals())
import numpy as np, time
from mathutils.bvhtree import BVHTree
tt=time.time(); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
REG=dict(ph=((-31,CY-21,ZT-.3),(31.5,CY+.3,ZT+HP+.1)),rs=((XB0-2.2,-YB-1.,ZR-.05),(XB1+2.2,CY+7,ZR+CH+.1)),lb=((-60,-40,-1.),(-10,40,9.)))
OFF=dict(ph=(0,CY,ZT),rs=(0,0,ZR),lb=(0,0,0)); OWN_={}
if os.environ.get('CHECK')!='all':
    REG={}
    for n_,w_,M_,O_ in MYR: q_=np.array([(M_@Vector((x,y,z)))[:] for x in (-3.6,3.6) for y in (-6.4,.2) for z in (-.05,CH+.1)]); r_=f'{n_}, window {w_}'; REG[r_]=(q_.min(0),q_.max(0)); OFF[r_]=tuple(M_.translation); OWN_[r_]=(M_.inverted(),O_)
def loc(c): return np.array((OWN_[rg][0]@Vector(c))[:]) if rg in OWN_ else c-np.array(OFF[rg])
SKIP=('glass_x','ph_water','tp_water','ph_floor','n_floor','rs_floor','leaves','soil','ph_hedge','rs_grass','ph_ceiling','rf_','lights','ph_tray','ph_lip','ph_cove','ph_roof')
def parts(me,M):   # a mesh in world space, split into its separate solids
    n=len(me.vertices); 
    if not n or not len(me.polygons): return []
    v=np.empty(n*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); A=np.array(M); v=v@A[:3,:3].T+A[:3,3]; e=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); lab=np.arange(n)
    while True:
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]); l2=lab.copy(); np.minimum.at(l2,e[:,0],m); np.minimum.at(l2,e[:,1],m); l2=l2[l2]
        if (l2==lab).all(): break
        lab=l2
    out={}
    for p in me.polygons: out.setdefault(lab[p.vertices[0]],[]).append(tuple(p.vertices))
    return [(v,F,v[np.unique(np.concatenate([np.array(f) for f in F]))]) for F in out.values()]
for rg,(lo,hi) in REG.items():
    lo=np.array(lo); hi=np.array(hi); P=[]
    for oi in dg.object_instances:
        o=oi.object
        if o.type!='MESH': continue
        nm=o.name.split('.')[0]
        if nm.startswith(SKIP): continue
        M=oi.matrix_world; bb=np.array([(M@Vector(c))[:] for c in o.bound_box]); a_,b_=bb.min(0),bb.max(0)
        if (b_<lo).any() or (a_>hi).any() or (b_-a_).max()>400: continue
        if rg=='ph' and oi.is_instance and oi.parent and oi.parent.name.startswith('zz'): continue
        nn=o.name; g=LN.get(nn,('x','',0)); src=('p%d'%TAG[nn]) if nn in TAG else ('i'+str(oi.persistent_id[0])+oi.parent.name if oi.is_instance and nm in ('fr','cu','tb') else '%s:%s'%g[1:]); fur=g[0] in ('furn','plant') or nm in ('fr','cu','tb')
        if rg in OWN_: fur=nn in OWN_[rg][1]
        if len(o.data.vertices)>120000: continue
        for v,F,q in parts(o.data,M):
            a_,b_=q.min(0),q.max(0)
            if (b_<lo).any() or (a_>hi).any(): continue
            P.append((nm,src,fur,a_,b_,v,F))
    A_=np.array([p[3] for p in P]); B_=np.array([p[4] for p in P]); FU=np.array([p[2] for p in P]); tree={}; rep={}
    def bv(i):
        if i not in tree:
            v,F=P[i][5],P[i][6]; ix=np.unique(np.concatenate([np.array(f) for f in F])); mp=dict(zip(ix.tolist(),range(len(ix)))); tree[i]=BVHTree.FromPolygons(v[ix].tolist(),[tuple(mp[k] for k in f) for f in F])
        return tree[i]
    for i in np.nonzero(FU)[0]:
        ov=np.minimum(B_,B_[i])-np.maximum(A_,A_[i]); th=(B_-A_).min(1)<.004; ok=(ov.min(1)>.02)|(th&(ov>0).all(1)&(np.sort(ov,1)[:,1]>.03))
        for j in np.nonzero(ok)[0]:
            if j==i or P[i][1]==P[j][1] or (FU[j] and j<i): continue
            x=bv(i).overlap(bv(j)); inside=not x and (A_[i]>=A_[j]-1e-4).all() and (B_[i]<=B_[j]+1e-4).all() and not FU[j] and len(P[j][6])<=6 and all(bv(j).ray_cast(Vector((A_[i]+B_[i])/2),Vector(d_))[0] for d_ in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)))   # wholly inside a solid: its surface is met in every direction
            if x or inside: k=(P[i][0],P[i][1],P[j][0],P[j][1]); d=float(np.sort(ov[j])[0]); c=(np.maximum(A_[j],A_[i])+np.minimum(B_[j],B_[i]))/2; r=rep.get(k); rep[k]=(max(d,r[0]) if r else d,(r[1] if r else 0)+1,c if not r or d>r[0] else r[2],inside)
    off_=OFF[rg]
    print('CL ====',rg,len(P),'parts,',int(FU.sum()),'furniture',round(time.time()-tt,1),'s')
    for k,(d,n,c,ins) in sorted(rep.items(),key=lambda t:-t[1][0]): c=loc(c); print('CL %.2f x%d  %s [%s]  in  %s [%s]  at (%.2f, %.2f, %.2f)%s'%(d,n,k[0],k[1],k[2],k[3],*c,' INSIDE' if ins else ''))
# second pass: leaves that go through glass, walls or ceilings; third: things made on one line of the script that cut into each other
    LV=[]; AR=[i for i in range(len(P)) if not FU[i] and (B_[i]-A_[i]).max()>.8]
    for oi in dg.object_instances:
        o=oi.object
        if o.type!='MESH' or not o.name.startswith('leaves') or len(o.data.vertices)>60000: continue
        n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(oi.matrix_world); v=v@M[:3,:3].T+M[:3,3]; a_,b_=v.min(0),v.max(0)
        if (b_<lo).any() or (a_>hi).any(): continue
        t_=None
        for j in AR:
            if (np.minimum(B_[j],b_)-np.maximum(A_[j],a_)).min()<=0: continue
            t_=t_ or BVHTree.FromPolygons(v.tolist(),[tuple(p.vertices) for p in o.data.polygons]); c=len({x for x,_ in t_.overlap(bv(j))})
            if c>3: q=loc((a_+b_)/2); print('CL leaves %d of %d  %s [p%s]  in  %s  tree at (%.2f, %.2f)'%(c,len(o.data.polygons),o.name,TAG.get(o.name,'-'),P[j][0],q[0],q[1]))
    for i in np.nonzero(FU)[0]:
        ov=np.minimum(B_,B_[i])-np.maximum(A_,A_[i])
        for j in np.nonzero((ov.min(1)>.03)&FU)[0]:
            if j<=i or P[i][1]!=P[j][1] or P[i][1].startswith(('p','i')) or P[i][0]==P[j][0] or P[i][0].split('_')[:2]==P[j][0].split('_')[:2]: continue
            if bv(i).overlap(bv(j)): c=loc((np.maximum(A_[j],A_[i])+np.minimum(B_[j],B_[i]))/2); print('CL same line %.2f  %s  in  %s [%s]  at (%.2f, %.2f, %.2f)'%(ov[j].min(),P[i][0],P[j][0],P[i][1],*c))
    if rg=='ph':
        print('CL GEO cin',[tuple(np.round(p,2)) for p in cin[::2]]); print('CL GEO glass',[tuple(np.round(p,2)) for p in P1[-30:]]); print('CL GEO PI',[tuple(np.round(p,2)) for p in PI_[::4]]); print('CL GEO E',[tuple(np.round(p,2)) for p in E[-34:][::2]])

    import itertools
    TR={}
    for oi in dg.object_instances:
        o=oi.object
        if o.type!='MESH' or not o.name.startswith(('leaves','branch','pot')) or o.name not in TAG or len(o.data.vertices)>60000: continue
        n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(oi.matrix_world); v=v@M[:3,:3].T+M[:3,3]
        if (v.max(0)<lo).any() or (v.min(0)>hi).any(): continue
        e=TR.setdefault(TAG[o.name],[[],[],None]); b=sum(len(q) for q in e[0]); e[0].append(v); e[1]+=[tuple(i+b for i in p.vertices) for p in o.data.polygons]
        if o.name.startswith('pot'): e[2]=(v.min(0)+v.max(0))/2
    for g,(V,F,c) in TR.items():
        if c is None: continue
        V=np.concatenate(V); a_,b_=V.min(0)-.9,V.max(0)+.9; ov=np.minimum(B_,b_)-np.maximum(A_,a_); J=[j for j in np.nonzero(ov.min(1)>0)[0] if P[j][1]!='p%d'%g and B_[j][2]-off_[2]>.12 and P[j][0] not in ('ph_soffit_lights',)]
        if not J: continue
        VV=[];FF=[];b=0
        for j in J:
            v,Fj=P[j][5],P[j][6]; ix=np.unique(np.concatenate([np.array(f) for f in Fj])); mp=dict(zip(ix.tolist(),range(b,b+len(ix)))); VV.append(v[ix]); FF+=[tuple(mp[k] for k in f) for f in Fj]; b+=len(ix)
        ob=BVHTree.FromPolygons(np.concatenate(VV).tolist(),FF)
        def hits(yw,dx,dy):
            R=np.array([[math.cos(yw),-math.sin(yw),0],[math.sin(yw),math.cos(yw),0],[0,0,1]]); W=(V-c)@R.T+c+np.array([dx,dy,0]); return len({x for x,_ in BVHTree.FromPolygons(W.tolist(),F).overlap(ob)})
        h0=hits(0,0,0)
        if not h0: continue
        best=None
        for r_ in (0,.12,.25,.4,.55,.7):
            for an in (np.arange(8)*math.pi/4 if r_ else (0,)):
                for yw in np.arange(8)*math.pi/4:
                    h=hits(yw,r_*math.cos(an),r_*math.sin(an))
                    if best is None or h<best[0]: best=(h,yw,r_*math.cos(an),r_*math.sin(an))
                    if h==0: break
                if best[0]==0: break
            if best[0]==0: break
        q=loc(c); print('CL TREE p%d at (%.2f, %.2f) touches %d faces; best %d with turn %.2f and shift (%.2f, %.2f)'%(g,q[0],q[1],h0,best[0],best[1],best[2],best[3]))

    for i in np.nonzero(FU)[0]:
        if not P[i][1].startswith('p'): continue
        ov=np.minimum(B_,B_[i])-np.maximum(A_,A_[i])
        for j in np.nonzero(ov.min(1)>-.05)[0]:
            nj=P[j][0]
            if j==i or P[j][1]==P[i][1] or not (nj in ('ph_mullions','ph_glass','br_mull','br_glass','lo_glass','tp_wall','tp_cope') or (P[j][1].startswith('p') and j>i)): continue
            if bv(i).overlap(bv(j)): print('CL TOUCH',P[i][0],P[i][1],nj,P[j][1]); continue
            v,F=P[i][5],P[i][6]; ix=np.unique(np.concatenate([np.array(f) for f in F])); d=min((bv(j).find_nearest(Vector(v[k]),.06)[3] or 9) for k in ix[::max(1,len(ix)//400)])
            if d<.05: q=loc((np.maximum(A_[j],A_[i])+np.minimum(B_[j],B_[i]))/2); print('CL TIGHT %.3f %s [%s] near %s [%s] at (%.2f, %.2f, %.2f)'%(d,P[i][0],P[i][1],nj,P[j][1],*q))
    if rg=='ph':
        for g in sorted({p[1] for p in P if p[0]=='sb_frame'}):
            I=[i for i in range(len(P)) if P[i][1]==g]; dd={}
            for nj in ('ph_mullions','ph_glass','tp_wall'):
                for j in [j for j in range(len(P)) if P[j][0]==nj]:
                    if (np.minimum(B_[j],B_[I].max(0))-np.maximum(A_[j],A_[I].min(0))).min()<-1.5: continue
                    for i in I:
                        v,F=P[i][5],P[i][6]; ix=np.unique(np.concatenate([np.array(f) for f in F]))
                        for k in ix[::max(1,len(ix)//60)]:
                            r=bv(j).find_nearest(Vector(v[k]),2.5)[3]
                            if r is not None: dd[nj]=min(dd.get(nj,9),r)
            q=(A_[I].min(0)+B_[I].max(0))/2-np.array(off_); print('CL BED %s at (%.2f, %.2f)'%(g,q[0],q[1]),{k:round(float(v),2) for k,v in dd.items()})
