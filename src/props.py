"""Prop berulang: feri, kenderaan, pokok, bangku, eskalator, lampu."""
from kit import *
import kit, random, bpy
def loft(m,secs,mats,cap=True,smooth=False):
    """secs: senarai stesen [(y,z)...] sebelah +y pada x; dicermin. mats: bahan setiap jalur."""
    for side in(1,-1):
        v=[];n=len(secs[0][1])
        for x,p in secs: v+=[(x,y*side,z) for y,z in p]
        for k in range(n-1):
            f=[]
            for i in range(len(secs)-1):
                q=(i*n+k,(i+1)*n+k,(i+1)*n+k+1,i*n+k+1); f.append(q[::-1] if side<0 else q)
            f=[q[::-1] for q in f]; o=M(); o.add(v,f,mats[k],smooth); m.join(o)
    if cap:
        for (x,p),s in((secs[0],-1),(secs[-1],1)):
            q=[(x,y,z) for y,z in p]+[(x,-y,z) for y,z in reversed(p)]; f=list(range(len(q))); m.add(q,[f if s>0 else f[::-1]],mats[-1])
def hull(m,L,B,D,sheer,cols,stern=.92,entry=.38,n=14,draft=1.2):
    """badan kapal: haluan +x."""
    secs=[]
    for i in range(n+1):
        t=i/n; x=-L/2+L*t; k=max(0,(t-(1-entry))/entry); w=B/2*(stern+(1-stern)*min(1,t*4))*(1-k**2.2)+.05
        zd=D+sheer*k**2; ch=w*(1-.55*k); xx=x
        secs.append((xx,[(0.02,-draft*(1-k**3)),(ch*.93,-draft*.35+.5*k),(w*.99,zd*.48),(w,zd*.80),(w*1.0,zd)]))
    loft(m,secs,cols); 
    d=[(x,p[-1][0],p[-1][1]) for x,p in secs]
    m.add([(x,y,z-.02) for x,y,z in d]+[(x,-y,z-.02) for x,y,z in d],[(i,n+1+i,n+2+i,i+1) for i in range(n)],'Hijau_Dek' if cols[-1]!='Biru' else 'Kelabu')
    return d
def fast_ferry(stripe='Jingga',body='Biru'):
    m=M(); L=36; d=hull(m,L,6.2,1.7,1.1,[body,body,stripe,'Plaster_Putih'])
    # kabin utama
    def cab(x0,x1,w,z0,z1,rakeF,rakeB,mat='Plaster_Putih',win=(.42,.82),pitch=1.5,ww=1.05):
        t=.22; a=[(x0,w),(x1,w*.86)]
        b=[(x0,-w,z0),(x1,-w*.80,z0),(x1,w*.80,z0),(x0,w,z0),(x0+rakeB,-w+t,z1),(x1-rakeF,-w*.80+t,z1),(x1-rakeF,w*.80-t,z1),(x0+rakeB,w-t,z1)]
        m.add(b,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
        V=[Vector(p) for p in b]
        def quad(A,B_,C,D,u0,u1,v0,v1):  # tingkap mengikut satah dinding (bilinear)
            n=((B_-A).cross(D-A)).normalized()*.035; P=lambda s,t_:A.lerp(B_,s).lerp(D.lerp(C,s),t_)+n
            m.add([P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)],[(0,1,2,3)],'Hitam')
        for q in((0,1,5,4),(2,3,7,6)):
            A,B_,C,D=(V[i] for i in q); ln_=(B_-A).length; k=int((ln_-1.2)/pitch)
            for i in range(k):
                s=(.6+i*pitch)/ln_; s1=s+ww/ln_
                if q[0]==2: s,s1=1-s1,1-s
                quad(A,B_,C,D,s,s1,*win)
        A,B_,C,D=(V[i] for i in(1,2,6,5)); quad(A,B_,C,D,.08,.47,.30,.86); quad(A,B_,C,D,.53,.92,.30,.86)
    cab(-15.5,9.5,2.75,1.68,4.0,2.6,.3); cab(-1.5,6.4,2.1,4.0,6.0,1.7,.5,win=(.38,.80))
    m.box(-15,-2.35,4.0,-1.6,2.35,4.08,body)                      # dek atas
    m.rail([(-1.6,-2.3),(-15,-2.3),(-15,2.3),(-1.6,2.3)],4.05,.95)
    for i in range(5):                                             # unit penghawa dingin (foto UPDA)
        for y in(-1.1,1.1): m.box(-13.6+i*2.1,y-.45,4.08,-12.5+i*2.1,y+.45,4.85,'Siling'); m.box(-13.5+i*2.1,y-.46,4.18,-12.95+i*2.1,y+.46,4.75,'Kelabu')
    m.tube((1.2,0,6),(0.6,0,9.6),.07,'Keluli_Putih'); m.tube((.85,-1,8.2),(.85,1,8.2),.04,'Keluli_Putih'); m.box(.4,-.6,8.9,.75,.6,9.05,'Keluli_Putih'); m.cyl(2.2,0,6,6.5,.35,'Siling',10)
    m.rail([(9.8,-2.0),(14,-1.35),(17.6,-.12),(17.6,.12),(14,1.35),(9.8,2.0)],2.0,.95)
    m.cyl(-14.6,2.0,1.7,2.5,.3,'Jingga',10)
    return m
def roro():
    m=M(); hull(m,40,12,2.4,.5,['Merah','Biru','Biru','Plaster_Putih'],1,.16,12,1.6)
    for s in(1,-1):
        m.box(-17,s*5.6,2.4,14,s*5.95,4.0,'Plaster_Putih')
        for i in range(9): m.box(-16.4+i*3.4,s*5.55,4,-16+i*3.4,s*5.95,6.2,'Plaster_Putih')
    m.box(-17,-6,6.2,14,6,6.45,'Plaster_Putih'); m.rail([(-17,-5.9),(14,-5.9),(14,5.9),(-17,5.9),(-17,-5.9)],6.45,1)
    m.box(-9,-4.2,6.45,6,4.2,8.9,'Plaster_Putih'); m.box(-2,-3.2,8.9,5,3.2,11.2,'Plaster_Putih')
    for s in(1,-1):
        for i in range(7): m.box(-8.2+i*2,s*4.2,7.3,-6.9+i*2,s*4.23,8.3,'Hitam')
        m.box(-1.6,s*3.2,9.8,4.6,s*3.23,10.7,'Hitam')
    m.box(5,-3,9.8,5.03,3,10.7,'Hitam'); m.box(-2.6,-3.7,11.2,5.6,3.7,11.35,'Plaster_Putih')
    m.tube((0,0,11.3),(-.6,0,15.5),.09,'Keluli_Putih'); m.tube((-.3,-1.5,14),(-.3,1.5,14),.05,'Keluli_Putih'); m.cyl(-6,0,8.9,12.2,.8,'Biru',14); m.cyl(-6,0,11.4,11.9,.82,'Jingga',14)
    a=Vector((-20,0,2.2)); m.box(-20.3,-4,2.2,-19.9,4,6.8,'Kelabu')
    for i in range(3): m.join(car(['Plaster_Putih','Merah','Kelabu'][i]),Matrix.Translation((-12+i*7,-1.8+i*1.8,2.42)))
    return m
def fishing(c1='Biru',c2='Merah'):
    m=M(); hull(m,13,3.2,1.1,1.1,[c1,c1,c2,'Cat_Kuning'],.75,.5,10,.6)
    m.box(-4.6,-1.05,1.05,-1.6,1.05,3.2,c1); m.box(-5,-1.35,3.2,-1.2,1.35,3.32,c2)
    for s in(1,-1): m.box(-4.2,s*1.05,2.2,-2,s*1.07,2.9,'Hitam')
    m.box(-1.6,-.8,2.2,-1.58,.8,2.9,'Hitam'); m.tube((-3,0,3.3),(-3,0,6),.05,'Batang'); m.tube((4.6,0,1.6),(4.6,0,3.2),.07,'Batang'); return m
def extr(m,prof,w,mat,x0=0):
    n=len(prof); v=[(x,-w/2,z) for x,z in prof]+[(x,w/2,z) for x,z in prof]
    m.add(v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],mat)
def wheels(m,xs,w,r):
    for x in xs:
        for s in(1,-1):
            k=M(); k.cyl(0,0,-.11,.11,r,'Hitam',12); k.cyl(0,0,-.115,.115,r*.58,'Aluminium',8); m.join(k,Matrix.Translation((x,s*(w/2-.1),r))@Matrix.Rotation(math.pi/2,4,'X'))
def car(c):
    m=M(); extr(m,[(-2.1,.28),(2.05,.28),(2.1,.72),(1.15,.92),(-2.02,.96),(-2.12,.7)],1.72,c)
    extr(m,[(-1.9,.95),(1.15,.90),(.45,1.42),(-1.45,1.44)],1.48,'Hitam'); extr(m,[(-1.42,1.43),(.42,1.41),(.36,1.47),(-1.35,1.49)],1.44,c)
    for x in(-.5,.02): m.box(x,-.75,.95,x+.07,.75,1.44,c)
    for s in(1,-1): m.box(2.0,s*.55,.6,2.11,s*.8,.73,'Cat_Putih_Jalan'); m.box(-2.13,s*.55,.68,-2.04,s*.8,.82,'Merah')
    wheels(m,(-1.28,1.3),1.72,.31); return m
def bus(c):
    m=M(); extr(m,[(-5.6,.4),(5.55,.4),(5.65,1.3),(5.4,3.15),(-5.55,3.2),(-5.65,1.3)],2.5,c)
    for s in(1,-1):
        for i in range(7): m.box(-5+i*1.45,s*1.25,1.45,-3.72+i*1.45,s*1.262,2.65,'Hitam')
        m.box(-5.6,s*1.25,.75,5.5,s*1.26,1.0,'Biru')
    m.add([(5.655,-1.1,1.35),(5.655,1.1,1.35),(5.45,1.1,2.8),(5.45,-1.1,2.8)],[(0,1,2,3)],'Hitam'); wheels(m,(-3.4,3.6),2.5,.48); return m
def tree(seed,h,r,trunk=True,squash=.75,cards=46):
    """batang + teras gelap + kad daun alfa dengan normal sfera."""
    R=random.Random(seed); m=M(); kh=h-r*squash
    if trunk:
        m.sweep([(0,0,-.2),(R.uniform(-.2,.2),R.uniform(-.2,.2),kh*.5),(0,0,kh)],.05*h**.75,'Batang',6)
        for k in range(3): a=k*2.1+R.random(); m.tube((0,0,kh*.62),(math.cos(a)*r*.5,math.sin(a)*r*.5,kh+r*.15),.025*h**.75,'Batang',4)
    else:
        for k in range(7): a=k*.9; m.sweep([(math.cos(a)*r*.75,math.sin(a)*r*.75,-1.6),(math.cos(a)*r*.45,math.sin(a)*r*.45,.1),(0,0,kh*.7)],.05,'Batang',4)
    bl=[(0,0,kh,r*.80)]+[(math.cos(a)*r*.48,math.sin(a)*r*.48,kh+R.uniform(-.25,.15)*r,r*.52) for a in(R.random()*6+i*1.57 for i in range(4))]
    for x,y,z,q in bl:
        nu,nv=(8,5) if kit.HI else (6,3)
        m.grid(lambda u,v,x=x,y=y,z=z,q=q:(x+q*.86*math.cos(6.2832*u)*math.sin(math.pi*max(.02,min(.98,v))),y+q*.86*math.sin(6.2832*u)*math.sin(math.pi*max(.02,min(.98,v))),z-q*.80*squash*math.cos(math.pi*v)),nu,nv,'Daun_Teras',wrap=True)
    n=cards if kit.HI else cards//3; big=1 if kit.HI else 1.7
    for i in range(n):
        x,y,z,q=bl[i%5] if i%3 else bl[0]; a=R.random()*6.283; c=R.uniform(-.55,1); s=math.sqrt(1-c*c); d=Vector((math.cos(a)*s,math.sin(a)*s,c)); p=Vector((x,y,z))+Vector((d.x*q*.92,d.y*q*.92,d.z*q*.92*squash))
        w=R.uniform(.42,.62)*r*big; t=(d+Vector((R.uniform(-.6,.6),R.uniform(-.6,.6),R.uniform(-.4,.6)))).normalized(); u=t.cross(Vector((0,0,1))); u=(u if u.length>.1 else Vector((1,0,0))).normalized(); v=t.cross(u); b=R.random()*6.28; u,v=u*math.cos(b)+v*math.sin(b),v*math.cos(b)-u*math.sin(b)
        m.add([p-u*w-v*w,p+u*w-v*w,p+u*w+v*w,p-u*w+v*w],[(0,1,2,3)],'Daun',True,[[(0,0),(1,0),(1,1),(0,1)]])
    m.centre=Vector((0,0,kh-r*.25)); return m
def tree_mesh(name,m):
    me=m.mesh(name); N=[(Vector(v.co)-m.centre).normalized() for v in me.vertices]
    out=[]
    for p in me.polygons:
        leaf=me.materials[p.material_index].name.startswith('M_Daun')
        for vi in p.vertices: out.append(N[vi] if leaf else p.normal)
    me.normals_split_custom_set(out); return me
def bench():
    m=M()
    for i in range(4):
        x=i*.58; m.box(x,0,.40,x+.52,.46,.45,'Biru'); m.add([(x,.43,.47),(x+.52,.43,.47),(x+.52,.56,.90),(x,.56,.90),(x,.47,.46),(x+.52,.47,.46),(x+.52,.60,.89),(x,.60,.89)],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,3,7,4),(1,5,6,2)],'Biru')
    m.box(-.02,.2,.34,2.28,.27,.40,'Aluminium')
    for x in(.25,2.0): m.box(x,.18,0,x+.06,.28,.36,'Aluminium'); m.box(x,-.02,0,x+.06,.50,.04,'Aluminium')
    return m
def escalator(rise=6,w=1.1):
    """kaki bawah di y=0, naik ke arah -y."""
    m=M(); a=math.radians(30); run=rise/math.tan(a); f=1.4; W=w/2+.22
    P=[(f,0),(0,0),(-run,rise),(-run-f,rise)]
    for s in(1,-1):
        for (y0,z0),(y1,z1) in zip(P,P[1:]):
            x=s*W; m.beam((x,y0,z0-.14),(x,y1,z1-.14),.16,.62,'Keluli_Putih'); q=[(x,y0,z0+.12),(x,y1,z1+.12),(x,y1,z1+.92),(x,y0,z0+.92)]; m.add(q,[(0,1,2,3)],'Kaca')
        m.sweep([(s*W,y,z+.96) for y,z in P],.045,'Hitam',6)
    m.beam((0,f,-.35),(0,-.3,-.35),2*W,.25,'Kelabu'); m.beam((0,-.2,-.42),(0,-run,rise-.42),2*W,.22,'Kelabu'); m.box(-W,-run-f,rise-.45,W,-run,rise-.02,'Kelabu'); m.box(-w/2,0,-.05,w/2,f,.015,'Aluminium')
    n=30 if kit.HI else 10
    for i in range(n):
        y0,y1=-run*i/n,-run*(i+1)/n; z=rise*(i+1)/n; z0=rise*i/n
        m.add([(-w/2,y0,z0),(w/2,y0,z0),(w/2,y0,z),(-w/2,y0,z),(w/2,y1,z),(-w/2,y1,z)],[(0,1,2,3),(3,2,4,5)],'Aluminium')
    return m
def stair(rise=6,w=3,n=36,mat='Konkrit',tread=.3):
    m=M(); n=n if kit.HI else n//2; run=36*tread*rise/6
    for i in range(n):
        y0,y1=-run*i/n,-run*(i+1)/n; z0,z=rise*i/n,rise*(i+1)/n
        m.add([(-w/2,y0,z0),(w/2,y0,z0),(w/2,y0,z),(-w/2,y0,z),(w/2,y1,z),(-w/2,y1,z)],[(0,1,2,3),(3,2,4,5)],mat)
    v=[(x,y,z) for x in(-w/2,w/2) for y,z in((0,0),(-run,rise),(-run,rise-.4),(-.5,-.15))]
    m.add(v,[(0,1,2,3),(7,6,5,4),(3,2,6,7)],mat); m.run=run
    for s in(1,-1): m.rail([(s*w/2,0,0),(s*w/2,-run,rise)],0,1.05,step=1.5)
    return m
def lamp(h=7):
    m=M(); m.cyl(0,0,0,h,.09,'Aluminium',8,.055); m.cyl(0,0,0,.4,.16,'Aluminium',8)
    m.sweep([(0,0,h),(.5,0,h+.35),(1.5,0,h+.45)],.045,'Aluminium',5); m.box(1.1,-.14,h+.38,1.9,.14,h+.48,'Aluminium'); m.box(1.15,-.11,h+.365,1.85,.11,h+.385,'Lampu'); return m
def text(s,size,depth,mat):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=depth/2; c.resolution_u=4 if kit.HI else 2; c.space_character=1.08
    o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me=o.to_mesh(); m=M(); m.add([v.co[:] for v in me.vertices],[tuple(p.vertices) for p in me.polygons],mat); o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    xs=[v[0] for v in m.v]; m.w=max(xs); return m
