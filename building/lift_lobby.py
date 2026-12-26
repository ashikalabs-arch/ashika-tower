# Level 40 of the north tower: the lift lobby and, facing the lifts, the locked front door of the bridge residence. Nobody who comes up in the lift can walk in: behind the door is the home's own gallery
# across to the bridge (on the other bridge levels that corridor is public). From one point between the two you see the front door on one side and the lifts and the stair on the other. Loaded with exec() by build_tower.py right after residence_ends.py; same local coordinates:
# x and y of the building, z=0 on this floor. The corridor itself is in build_tower.py (`br_cor_*`).
H=CH; n0={g:len(v) for g,v in GR.items()}; YC,YW,XE=CY-3.2,CY-YLB,7.1   # the face of the core; the wall with the corridor's mouth; how far the lobby runs to each side
SX0,SX1=-1.25,-.25; LFT=((.2,1.3),(1.9,3.),(3.6,4.7))   # the stair door and the three lifts, as on the plan: stair to the west, lifts to the east
boxes('ll_core',[((-5.2,YC,0),(SX0-.05,CY+3.2,CH)),((SX1+.05,YC,0),(LFT[0][0],CY+3.2,CH)),((LFT[0][1],YC,0),(5.2,CY+3.2,CH)),((SX0-.05,YC+3.1,0),(SX1+.05,CY+3.2,CH)),((LFT[0][0],YC+1.75,0),(LFT[0][1],CY+3.2,CH)),((LFT[0][0],YC,DH),(LFT[0][1],YC+1.75,CH)),((SX0-.05,YC,DH),(SX1+.05,YC+.14,CH))],'dark')
X_=[-5.2,SX0-.06]+[q_ for a_,b_ in ((SX1+.06,LFT[0][0]-.06),(LFT[0][1]+.06,LFT[1][0]-.06),(LFT[1][1]+.06,LFT[2][0]-.06),(LFT[2][1]+.06,5.2)) for q_ in (a_,b_)]
boxes('ll_clad',[((a_,YC-.05,0),(b_,YC,CH)) for a_,b_ in zip(X_[::2],X_[1::2])]+[((a_-.06,YC-.05,DH+.06),(b_+.06,YC,CH)) for a_,b_ in ((SX0,SX1),*LFT)],'marble')
stairwell(SX0,SX1,YC,3.1,CH,resi)
for i,(a_,b_) in enumerate(LFT):
    boxes('ll_frame',[((a_-.06,YC-.09,0),(a_,YC,DH+.06)),((b_,YC-.09,0),(b_+.06,YC,DH+.06)),((a_-.06,YC-.09,DH),(b_+.06,YC,DH+.06))],'bronze'); boxes('ll_no',[(((a_+b_)/2-.13,YC-.065,DH+.12),((a_+b_)/2+.13,YC-.05,DH+.2))],'glow')
    if i: boxes('ll_doors',[((a_,YC-.04,0),((a_+b_)/2-.006,YC-.01,DH)),(((a_+b_)/2+.006,YC-.04,0),(b_,YC-.01,DH))],'bronze')
a_,b_=LFT[0]; boxes('ll_car_floor',[((a_,YC,0),(b_,YC+1.7,.03))],'marble'); boxes('ll_car_back',[((a_,YC+1.64,0),(b_,YC+1.7,1.02))],'walnut',rot90=True); boxes('ll_car_mir',[((a_,YC+1.64,1.02),(b_,YC+1.7,DH))],'mirror'); boxes('ll_car_sides',[((a_,YC+.06,0),(a_+.04,YC+1.7,DH)),((b_-.04,YC+.06,0),(b_,YC+1.7,DH))],'walnut',rot90=True); boxes('ll_car_light',[((a_+.1,YC+.2,DH-.02),(b_-.1,YC+1.5,DH))],'glow'); tube('ll_car_rail',[(a_+.12,YC+1.54,.95),(b_-.12,YC+1.54,.95)],.018,'bronze','furn',8)
boxes('ll_call',[((1.54,YC-.06,1.),(1.66,YC-.05,1.3))],'bronze'); boxes('ll_call_lit',[((1.58,YC-.065,1.2),(1.62,YC-.06,1.24))],'glow')
c_=bpy.data.curves.new('ll_level','FONT'); c_.body='40'; c_.size=.42; c_.extrude=.008; c_.align_x='CENTER'
try: c_.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Didot.ttc')
except Exception: pass
o=bpy.data.objects.new('ll_level',c_); o.location=(-.025,YC-.062,1.62); o.rotation_euler=(math.pi/2,0,0); c_.materials.append(IM['bronze']); o.scale=(.62,.62,1); resi.objects.link(o)
# ---------- the lobby: walls, the front doors of the two sky homes, floor, ceiling with a line of light, a bench under a picture at each end ----------
DO=((-4.1,-3.1),(3.1,4.1))
boxes('ll_wall',[((-XE,YW-.15,0),(DO[0][0],YW,CH)),((DO[0][1],YW-.15,0),(-CW-.24,YW,CH)),((CW+.24,YW-.15,0),(DO[1][0],YW,CH)),((DO[1][1],YW-.15,0),(XE,YW,CH))]+[((a_,YW-.15,2.5),(b_,YW,CH)) for a_,b_ in DO]+[((s_*XE-.08,YW-.15,0),(s_*XE+.08,CY+6.,CH)) for s_ in (-1,1)],'wall')
for a_,b_ in DO: boxes('ll_door',[((a_,YW-.1,0),(b_,YW-.05,2.5))],'walnut',rot90=True); boxes('ll_door_fr',[((a_-.05,YW-.02,0),(a_,YW+.02,2.55)),((b_,YW-.02,0),(b_+.05,YW+.02,2.55)),((a_-.05,YW-.02,2.5),(b_+.05,YW+.02,2.55))],'bronze'); boxes('ll_door_h',[((b_-.12,YW-.05,.95),(b_-.09,YW+.01,1.25))],'bronze'); boxes('ll_door_no',[(((a_+b_)/2-.13,YW,2.62),((a_+b_)/2+.13,YW+.012,2.69))],'glow')
boxes('ll_jamb',[((s_*(CW+.12)-.13,YW-.16,0),(s_*(CW+.12)+.13,YW+.02,CH)) for s_ in (-1,1)],'walnut',rot90=True)
boxes('ll_floor',[((-XE,YW-.15,0),(XE,CY+6.,.012))],'trav'); boxes('ll_ceil',[((-XE,YW-.15,CH-.03),(XE,CY+6.,CH-.02))],'ceil'); boxes('ll_run',[((-5.9,YC-1.75,.012),(5.9,YC-.6,.024))],'rug','furn')
boxes('ll_line',[((-5.,YC-.14,CH-.045),(5.,YC-.09,CH-.032))],'cove2')
for s_ in (-1,1):
    boxes('ll_art',[((s_*(XE-.08)-.03,YC-1.9,1.05),(s_*(XE-.08)+.03,YC-.5,2.35))],'dark','furn'); boxes('ll_art_c',[((s_*(XE-.115)-.006,YC-1.86,1.09),(s_*(XE-.115)+.006,YC-.54,2.31))],'canvas','furn')
    for cy_,cz_,r_,m_ in ((YC-1.35,1.62,.34,'art'),(YC-.92,1.86,.22,'walnut')): lathe('ll_art_d',[(r_,0),(r_,.004)],(0,0,0),m_); GR['furn'][-1].data.transform(T((s_*(XE-.123),cy_,cz_))@Matrix.Rotation(-s_*math.pi/2,4,'Y'))
    boxes('ll_bench',[((s_*(XE-.42)-.22,YC-1.9,.2),(s_*(XE-.42)+.22,YC-.5,.44))],'leather','furn',bev=.045); boxes('ll_bench_l',[((s_*(XE-.42)-.18,y,0),(s_*(XE-.42)+.18,y+.03,.2)) for y in (YC-1.84,YC-.59)],'bronze','furn')
# ---------- the front door of the bridge residence, set back from the lobby in its own porch ----------
YD=24.9; CWd=1.   # the face of the door
boxes('fd_floor',[((-CWd,YD-.14,0),(CWd,YW+.01,.0215))],'trav'); boxes('fd_mat',[((-.62,YD+.22,.0215),(.62,YD+1.02,.034))],'dark','furn',bev=.004)
boxes('fd_wall',[((min(s_*.95,s_*1.),YD-.02,0),(max(s_*.95,s_*1.),YW-.15,CH)) for s_ in (-1,1)],'marble')   # pale stone on both sides, so the door stands out
boxes('fd_side',[((s_*.83-.17,YD-.12,0),(s_*.83+.17,YD-.02,CH)) for s_ in (-1,1)],'nero'); boxes('fd_over',[((-.66,YD-.12,2.6),(.66,YD-.02,CH))],'walnut')
boxes('fd_frame',[((s_*.645-.02,YD-.13,0),(s_*.645+.02,YD+.02,2.6)) for s_ in (-1,1)]+[((-.665,YD-.13,2.56),(.665,YD+.02,2.6))],'bronze')
boxes('fd_leaf',[((-.623,YD-.09,.026),(-.003,YD-.03,2.557)),((.003,YD-.09,.026),(.623,YD-.03,2.557))],'walnut',rot90=True); boxes('fd_leaf_dark',[((-.003,YD-.07,.026),(.003,YD-.05,2.557))],'dark')
boxes('fd_inlay',[((a_,y0,z),(a_+.52,y0+.002,z+.008)) for a_ in (-.573,.053) for z in (.42,2.16) for y0 in (YD-.031,YD-.092)]+[((x,y0,.42),(x+.008,y0+.002,2.168)) for x in (-.573,-.061,.053,.565) for y0 in (YD-.031,YD-.092)],'bronze')
for s_ in (-1,1):
    for y0,k_ in ((YD-.03,1),(YD-.09,-1)): tube('fd_pull',[(s_*.105,y0+k_*.05,.72),(s_*.105,y0+k_*.05,1.92)],.017,'bronze','furn',16); [tube('fd_pull_s',[(s_*.105,y0,z),(s_*.105,y0+k_*.05,z)],.008,'bronze','furn',10) for z in (.82,1.82)]
boxes('fd_lock',[((.17,YD-.03,1.02),(.235,YD-.02,1.22))],'dark','furn',bev=.004); boxes('fd_lock_ring',[((.196,YD-.0199,1.045),(.209,YD-.0192,1.058))],'halo','furn')   # the lock opens to a card or a code
for x_,y0,k_ in ((.83,YD-.02,1),(.83,YD-.12,-1)):   # the video entry phone, outside and inside
    f_=lambda a_,b_: (min(y0+k_*a_,y0+k_*b_),max(y0+k_*a_,y0+k_*b_)); p_=f_(0,.014); q_=f_(.014,.0148)
    boxes('fd_phone',[((x_-.075,p_[0],1.3),(x_+.075,p_[1],1.56))],'dark','furn',bev=.004); boxes('fd_phone_lit',[((x_-.055,q_[0],1.45),(x_+.055,q_[1],1.535)),((x_-.012,q_[0],1.345),(x_+.012,q_[1],1.369))],'halo','furn')
boxes('fd_line',[((s_*.985-.012,YD-.019,.04),(s_*.985+.003,YD-.012,CH-.05)) for s_ in (-1,1)],'cove2')
c2_=bpy.data.curves.new('fd_name','FONT'); c2_.body='The Bridge Residence'; c2_.size=.135; c2_.extrude=.006; c2_.align_x='CENTER'; c2_.space_character=1.06; c2_.font=c_.font; o=bpy.data.objects.new('fd_name',c2_); o.location=(0,YD-.012,2.86); o.rotation_euler=(math.pi/2,0,math.pi); c2_.materials.append(emis('fd_sign',(1,.78,.54),.9))   # softly lit, so the thin strokes stay thin; resi.objects.link(o)
for x,y,pw,an in ((-.36,YD+.8,230,74),(.36,YD+.8,230,74),(0,YD+1.75,170,84),(0,YD-1.,150,80)): spot(x,y,pw*.62,an,CH-.06,(1,.74,.50),resi)
LLS=[(x,YC-.75,150) for x in (-4.4,-2.4,-.75,.75,2.45,4.15)]+[(s_*6.2,YC-1.2,170) for s_ in (-1,1)]+[(s_*3.6,YW+.6,120) for s_ in (-1,1)]
for x,y,pw in LLS: spot(x,y,pw*.62,84,CH-.06,(1,.74,.50),resi)
area(resi,(0,YC-1.2,CH-.12),2.4,70,W); area(resi,(-4.6,YC-1.2,CH-.12),1.8,45,W); area(resi,(4.6,YC-1.2,CH-.12),1.8,45,W); bm=bmesh.new()
for x,y,_ in LLS: bmesh.ops.create_circle(bm,cap_ends=True,segments=10,radius=.04,matrix=T((x,y,CH-.034))@Matrix.Rotation(math.pi,4,'X'))
obj('ll_downlights',bm,down,resi)
for g,v in GR.items():
    for o in v[n0[g]:]: S.collection.objects.unlink(o); resi.objects.link(o)
tick('lift lobby')
