# Your own furniture, for the homes in ../my-homes.json that say  "furniture": "mine".  Such a home is left empty by tower_homes.py: only its walls, glass, columns and terrace stay.
# A home without that line keeps the simple furniture it already has, and needs nothing here.
# Loaded with exec() by build_tower.py after all the other homes, so every piece and material made for them can be used again.
#
# You stand at a window and look out: x runs to the right along the glass (about -3.2 to 3.2, one window), y runs outwards (0 is the glass, minus is into the room), z is up from the floor. Metres.
# `back` is where the back wall stands, about -6.4. The side walls stand somewhere else in every home: `npm run render -- look <home>` measures them. The ceiling is at CH, 3.24. Window 1 is the leftmost window of the home when you look out.
#
# Pieces, each with the way it faces before you turn it and the room it takes, width x depth in metres. To stand one in the room: place(made(piece),x,y,turn).
# The turn is in radians and goes counterclockwise, seen from above: math.pi/2 is a quarter, math.pi is half a circle. The place is the middle of the piece, or, for what stands on a wall, the middle of the side at the wall.
#   sofa_s(length,seats,cloth)   a sofa with a chaise, faces -y. 3.9 x 1.1, and 2.3 at the chaise, which is at its +x end (at the -x end once the sofa is turned by math.pi). Seats: about one for every metre
#   tub(cloth)                   a round armchair, faces +x. 1 x 1.1                       dchair(cloth)       a dining chair, faces +x. .5 x .5
#   bed2(throw)                  a whole bedroom set, faces +y with its headboard at y=0: bed, headboard, two night tables, two hanging lamps, a bench and a rug. 3.7 x 3.25. It needs no other rug
#   wardrobe(units)              along the wall y=0, faces +y, from x=0 to the right: 1.2 for every unit, .6 deep      vanity(length,basins)   a basin counter with mirrors, faces +y. 3 x .6
#   stool()   .4 x .4            olive()   a tree in a pot, 1.1 x 1.2, 2.1 high             floorlamp(x,y)      placed directly, without place(). .4 x .4, 1.7 high
#   k_books k_bread k_wine k_fruitbowl k_vase k_coffee k_jars k_hob k_kettle                things for a counter or a table (kitchen_things.py): place(made(k_books),x,y,turn,height of the table)
# Shapes:   boxes(name,[(corner,corner),...],material,'furn',bev=.01)      lathe(name,rprof(radius,height,edge),(x,y,z),material)      ball(name,(x,y,z),radius,material)      tube(name,[points],radius,material,'furn')
# Materials: walnut  oakboard  trav (travertine)  marble  bronze  dark  ivory  clay  rug  canvas  wall  leather  boucle  grey  sandf  rust  forest  charcoal  linen  steel  mirror  glow (a strip of light)
# Light:    spot(x,y,power,angle,height,colour,c)      area(c,(x,y,z),size,power,colour)      c is what your function is given: the home itself
MYR=[]   # every furnished room, for the check: its home, its window, where it is, and the names of its pieces
def room(name,window):
    def run(f):
        if name not in OWNB or MYN[name].get('furniture')!='mine': return f
        F_,bays=OWNB[name]; k=bays[len(bays)-window]; c=new_col('my_home'); n={g:len(v) for g,v in GR.items()}; globals()['H']=CH; f(c,YB_[k])
        MYR.append((name,window,F_@BAY[k],{o.name for g,v in GR.items() for o in v[n[g]:]}))
        for g,v in GR.items():
            for o in v[n[g]:]: S.collection.objects.unlink(o); c.objects.link(o)
        inst(c,F_@BAY[k],home); print('FURNISHED',name,'window',window,flush=True); return f
    return run

# ---------- an example: N.30.03, a home with two windows, a bedroom and a living room. Copy it, give it your home's name, and change it ----------
# The side walls lean in towards the back, as they do in most homes, because the tower is an oval: `npm run render -- look N.30.03` prints where they stand. That is why the sofa and the bed are not at x=0.
@room('N.30.03',2)
def living(c,back):
    boxes('my_slats',[((x,back+.02,0),(x+.05,back+.06,CH)) for x in np.arange(-3.1,1.5,.075)],'walnut',rot90=True)   # thin upright slats on the back wall
    boxes('my_rug',[((-2.95,back+1.7,.002),(1.55,back+4.5,.014))],'rug','furn'); place(made(sofa_s),-.85,back+1.,math.pi)
    for x,y,r,h in ((-.75,back+2.75,.55,.31),(.2,back+3.25,.36,.4)): lathe('my_table',rprof(r,.07,.02),(x,y,h-.07),'trav',seg=80); lathe('my_table_leg',rprof(r*.5,h-.08,.02),(x,y,.01),'trav',seg=48)
    place(made(k_books),-.8,back+2.75,.4,.31); place(made(tub,'leather'),1.6,back+3.8,math.pi+.35); floorlamp(1.42,back+.75); place(made(olive),-2.4,-1.4,.6,0,1.1)
    for x,y,p in ((-2.1,back+.7,260),(-.8,back+.7,260),(.5,back+.7,260),(-.7,back+3.,320),(1.3,back+3.6,240),(-2.,-1.4,220)): spot(x,y,p,80,CH-.02,W,c)
    area(c,(-.6,back+2.6,CH-.05),3.,190,W)
@room('N.30.03',1)
def bedroom(c,back):
    boxes('my_bedwall',[((-1.45,back+.02,0),(3.2,back+.07,CH))],'charcoal'); place(made(bed2,'forest'),.85,back+.08); place(made(tub,'boucle'),2.4,-1.6,2.4); place(made(olive),-2.1,-1.3,2.,0,1.05)
    for x,y,p in ((-.65,back+.6,200),(2.35,back+.6,200),(.85,back+2.6,240),(2.2,-1.6,170)): spot(x,y,p,80,CH-.02,W,c)
    area(c,(.7,back+2.6,CH-.05),3.,140,W)
