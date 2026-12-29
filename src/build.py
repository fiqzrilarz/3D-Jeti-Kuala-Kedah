"""Terminal Feri Kuala Kedah (reka bentuk baharu 2024-2027) -> .blend/.glb/.fbx
   python3 build.py [hi|lo]"""
import sys, bpy, math, random, os, json
import kit; from kit import *; MODE=sys.argv[1] if len(sys.argv)>1 else 'hi'; kit.HI=HI=MODE!='lo'
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','export')); R=random.Random(11)
sc=bpy.context.scene; sc.unit_settings.system='METRIC'
def chaikin(p,n=2):
    for _ in range(n):
        q=[p[0]]
        for a,b in zip(p,p[1:]): q+=[tuple(.75*x+.25*y for x,y in zip(a,b)),tuple(.25*x+.75*y for x,y in zip(a,b))]
        p=q+[p[-1]]
    return p
def lines(g): return [l for l in (g.geoms if hasattr(g,'geoms') else [g]) if l.geom_type in('LineString','LinearRing') and l.length>.05]
def ring_pts(P,step,off=0):
    e=P.exterior; n=round(e.length/step); return [e.interpolate((i+off)/n,normalized=True).coords[0] for i in range(n)]
MIR=Matrix.Rotation(-math.pi/2,4,'Z')   # x melintang,y memanjang -> memanjang ke +x, melintang ke -y... digunakan untuk kepala T
# ───────────── garis tapak (dari satelit + pelan rasmi) ─────────────
el=lambda cx,cy,a,b,t0,t1,n:[(cx+a*math.cos(math.radians(t0+(t1-t0)*i/n)),cy+b*math.sin(math.radians(t0+(t1-t0)*i/n))) for i in range(n+1)]
NS=1 if HI else .5
OUTER=Polygon(el(25,-16,87,40,-110.2,0,int(60*NS))+el(78,-16,34,20,0,90,int(18*NS))[1:]+[(-5,4)])
CC=(50,-20)
def rad(P,phi):
    q=LineString([CC,(CC[0]+200*math.cos(phi),CC[1]+200*math.sin(phi))]).intersection(P.exterior); q=q if q.geom_type=='Point' else list(q.geoms)[0]; return math.hypot(q.x-CC[0],q.y-CC[1])
def sup(cx,cy,a,b,n,N): return Polygon([(cx+a*math.copysign(abs(math.cos(t))**(2/n),math.cos(t)),cy+b*math.copysign(abs(math.sin(t))**(2/n),math.sin(t))) for t in (2*math.pi*i/N for i in range(N))])
UP=sup(52,-17,57.5,24.5,2.25,240)
CANAL=LineString(chaikin([(91,34),(88,8),(87,-10),(87,-32),(84,-48),(74,-70),(61,-94),(45,-120),(33,-141)])).buffer(5.2,cap_style=2)
ALL=Polygon(chaikin([(-33,1),(36,1.5),(45,8.6),(56,10.8),(66,10.4),(76,6),(96,2),(97,9),(103,17),(113,22.5),(122,23.5),(150,23),(200,25)],2)+[(200,-165),(-33,-165)])
COVER=sbox(60,-86,110,-55.5)
LAND=ALL.difference(CANAL.difference(COVER)).buffer(0)
# ───────────── DEK JETI ─────────────
BERTH=(-5,30,66); slots=[sbox(b-5.5,71.4,b+5.5,74.1) for b in BERTH]
HEAD=sbox(-25,55,85,74)
DECK=HEAD.union(sbox(-3.4,.5,3.4,56)).union(sbox(18.5,.5,34.5,56))
for s in slots: DECK=DECK.difference(s)
m=M(); m.prism(DECK,-.5,0,'Konkrit')
for g in geoms(DECK.buffer(-.02)): m.walls(g,-1.0,-.5,'Konkrit')
obj('Jeti_Dek',m,'Jeti',"Dek jeti: kepala T 110 m x 19 m, jejambat lebar 16 m dan jejambat sempit 6.8 m",'lukisan')
m=M(); piles=[]
for i in range(19):
    u=-24+i*6; m.box(u-.55,55.2,-1.75,u+.55,73.8 if not any(s.buffer(.8).intersects(Point(u,73)) for s in slots) else 71.2,-.9,'Konkrit'); piles+=[(u,56.5),(u,61),(u,65.5),(u,70)]
    if not any(s.buffer(.8).intersects(Point(u,73)) for s in slots): piles.append((u,73))
for i in range(9):
    v=6+i*6
    if v<54: m.box(18,v-.55,-1.75,35,v+.55,-.9,'Konkrit'); piles+=[(19.6,v),(24.3,v),(28.7,v),(33.4,v)]; m.box(-3.8,v-.5,-1.6,3.8,v+.5,-.9,'Konkrit'); piles+=[(-2.4,v),(2.4,v)]
obj('Jeti_Rasuk_Kepala_Cerucuk',m,'Jeti',"Rasuk kepala cerucuk setiap 6 m",'foto')
m=M(); [m.cyl(x,y,-9,-1.5,.36,'Konkrit_Lusuh',12,caps=False) for x,y in piles]; obj('Jeti_Cerucuk',m,'Jeti',f"{len(piles)} cerucuk konkrit bulat",'foto')
# tangga pendaratan + fender
m=M(); WL=-2.0
for b in BERTH:
    m.box(b-5.5,71.4,WL-.35,b+5.5,74,WL,'Konkrit'); m.box(b-5.5,71.3,WL,b+5.5,71.42,-.5,'Konkrit')
    for s in(1,-1):
        st=props.stair(2.0,2.2,12,'Konkrit',.3); m.join(st,Matrix.Translation((b+s*(5.5-st.run),72.6,WL))@Matrix.Rotation(s*math.pi/2,4,'Z'))
    for x in(b-5.4,b+5.4): m.box(x-.3,73.3,-9,x+.3,73.9,WL-.3,'Konkrit_Lusuh')
    m.rail([(b-5.5,71.4),(b+5.5,71.4)],0,1.1)
for i in range(37):
    u=-24+i*3; m.box(u-.2,74,-3.4,u+.2,74.42,.25,'Hitam'); 
for u in(-22,-14,4,13,20,40,48,56,76,83): m.cyl(u,73.3,0,.32,.17,'Cat_Kuning',10); m.cyl(u,73.3,.32,.46,.27,'Cat_Kuning',10)
obj('Jeti_Tangga_Pendaratan_Fender',m,'Jeti',"3 tempat berlabuh serentak: tangga pendaratan, fender getah, bolard",'anggaran')
m=M(); b=DECK.buffer(-.18).exterior.difference(sbox(-30,71,90,75)).difference(sbox(-10,-2,50,1.2)); 
for l in lines(b): m.rail([p for p in l.simplify(.05).coords],0,1.1)
for a,bb in((-25,-10.6),(-.4,24.4),(35.6,60.4),(71.6,85)): m.rail([(a+.3,73.6),(bb-.3,73.6)],0,1.1)
obj('Jeti_Susur_Tangan',m,'Jeti',"Susur tangan keluli 1.1 m",'anggaran')
# ───────────── KANOPI ─────────────
def vault(w,L,zs,rise,col=6.,arch=3.,depth=.75,r=.075,colr=.3,truss=True,seg=16,inset=.9,name=''):
    """bumbung kubah tong; x: 0..w melintang, y: 0..L."""
    S,T=M(),M(); seg=seg if HI else 8; o=arc(-.7,w+.7,zs-.12,rise+.25,seg); ln=[0]
    for (a,b),(c,d) in zip(o,o[1:]): ln.append(ln[-1]+math.hypot(c-a,d-b))
    f=lambda dz:(lambda i,j:(o[round(i*seg)][0],-.8+(L+1.6)*j,o[round(i*seg)][1]+dz)); ny=max(1,int(L/12))
    S.grid(f(.16),seg,ny,'Bumbung_Emas',True,lambda i,j:((-.8+(L+1.6)*j)/3.2,ln[round(i*seg)]/3.2)); S.grid(f(.02),seg,ny,'Dek_Putih',True,lambda i,j:((-.8+(L+1.6)*j)/1.6,ln[round(i*seg)]/1.6),flip=True)
    for y in(-.8,L+.8): S.sweep([(x,y,z+.07) for x,z in o],.11,'Bumbung_Emas',4,smooth=False)
    for k in(0,-1): S.tube((o[k][0],-.8,o[k][1]+.05),(o[k][0],L+.8,o[k][1]+.05),.13,'Keluli_Putih',6)
    n=round(L/arch); U=arc(0,w,zs,rise,seg); D=arc(inset,w-inset,zs-.05,rise-depth+.12,seg)
    for i in range(n+1):
        y=L*i/n; T.sweep([(x,y,z-.02) for x,z in U],r,'Keluli_Putih',6)
        if truss:
            T.sweep([(x,y,z) for x,z in D],r,'Keluli_Putih',6)
            if HI:
                for k in range(seg): T.tube((*U[k][:1],y,U[k][1]),(D[k][0],y,D[k][1]),r*.5,'Keluli_Putih',4); T.tube((D[k][0],y,D[k][1]),(U[k+1][0],y,U[k+1][1]),r*.5,'Keluli_Putih',4)
    for k in range(1,seg,2 if HI else 4): T.tube((U[k][0],0,U[k][1]+.03),(U[k][0],L,U[k][1]+.03),r*.62,'Keluli_Putih',4)
    for k in(0,-1): T.tube((U[k][0],-.6,zs),(U[k][0],L+.6,zs),r*1.5,'Keluli_Putih',8)
    nc=round(L/col)
    for i in range(nc+1):
        y=L*i/nc
        for x,s in((inset,1),(w-inset,-1)):
            T.cyl(x,y,0,zs-.15,colr,'Keluli_Putih',16); T.cyl(x,y,0,.35,colr*1.18,'Keluli_Putih',16)
            T.tube((x,y,zs-1.5),(x-s*inset,y,zs),r*1.1,'Keluli_Putih',6)
            if truss:
                for t in(-1,1):
                    if 0<=y+t*1.6<=L: T.tube((x,y,zs-1.5),(x-s*inset,y+t*1.6,zs),r*.9,'Keluli_Putih',6)
            if truss and HI: k=3; T.tube((x,y,zs-1.0),(D[k][0] if s>0 else D[-1-k][0],y,D[k][1]),r*.9,'Keluli_Putih',6)
    for i in range(n):
        if i%2==0: S.box(w/2-.08,L*(i+.5)/n-.75,zs+rise-depth-.32,w/2+.08,L*(i+.5)/n+.75,zs+rise-depth-.24,'Lampu')
    return S,T
def put(name,ST,mx,col,label,bukti):
    a,b=M(),M(); a.join(ST[0],mx); b.join(ST[1],mx); obj(name+'_Bumbung',a,'Bumbung_'+col,label+' (bumbung)','lukisan'); obj(name+'_Struktur',b,col,label+' (kekuda & tiang)',bukti)
ROT=lambda x,y:Matrix.Translation((x,y,0))@Matrix.Rotation(-math.pi/2,4,'Z')
put('Kanopi_KepalaT',vault(12.6,108,5.0,3.1),ROT(-24,72.6+.0),'Jeti',"Kanopi kubah tong kepala jeti, bentang 12.6 m, 108 m panjang",'foto')
put('Kanopi_JejambatUtama',vault(15,26.5,6.0,3.5,colr=.36,col=6.6,arch=3.3,depth=.85,r=.085),Matrix.Translation((19,32.5,0)),'Jeti',"Kanopi kubah tong jejambat utama, bentang 15 m",'foto')
put('Kanopi_JejambatBarat',vault(6,54,3.3,1.1,truss=False,seg=8,colr=.13,inset=.35,r=.06),Matrix.Translation((-3,3.5,0)),'Jeti',"Kanopi jejambat sempit barat",'lukisan')
m=M()
for a,b in((-24.5,-3.9),(3.9,18.2),(34.8,84.5)): m.box(a,55.3,4.0,b,58.3,4.16,'Bumbung_Emas'); m.box(a,55.3,3.86,b,58.3,4.0,'Siling')
obj('Kanopi_BelakangKepalaT_Bumbung',m,'Bumbung_Jeti',"Kanopi rata nipis di sisi darat kepala T",'lukisan')
m=M(); [m.cyl(-24+i*6,56.8,0,3.9,.11,'Keluli_Putih',8) for i in range(19) if not(16<-24+i*6<36 or -4<-24+i*6<4)]; obj('Kanopi_BelakangKepalaT_Tiang',m,'Jeti',"Tiang kanopi belakang",'anggaran')
# kanopi melayang (swoop) di atas eskalator
def swoop():
    S,T=M(),M(); x0,x1,y0,y1=17.4,35.6,4.6,42.5; seg=16 if HI else 8; ny=26 if HI else 10
    zc=lambda t:10.6+4.8*t**1.45; rise=lambda t:.7+2.4*t**1.6
    def P(i,j,dz=0,ins=0):
        a=arc(x0+ins,x1-ins,zc(j),rise(j),seg)[round(i*seg)]; y=y0+(y1-y0)*j; y+=(-3.2*(2*i-1)**2+0)*j**6   # hujung melengkung
        return (a[0],y,a[1]+dz)
    S.grid(lambda i,j:P(i,j,.18),seg,ny,'Bumbung_Emas',True,lambda i,j:((y0+(y1-y0)*j)/3.2,i*5.7)); S.grid(lambda i,j:P(i,j,.03),seg,ny,'Dek_Putih',True,lambda i,j:((y0+(y1-y0)*j)/1.6,i*11.4),flip=True)
    for j in(0,1): S.sweep([P(i/seg,j,.1) for i in range(seg+1)],.13,'Keluli_Putih',6)
    for i in(0,1): S.sweep([P(i,j/ny,.08) for j in range(ny+1)],.15,'Keluli_Putih',6)
    n=13
    for k in range(n+1):
        t=k/n; U=[P(i/seg,t,-.05) for i in range(seg+1)]; T.sweep(U,.08,'Keluli_Putih',6)
        D=[(x,y,z-.85*math.sin(math.pi*min(1,max(0,.06+.88*i/seg)))**.6) for i,(x,y,z) in enumerate(U)]; T.sweep(D,.08,'Keluli_Putih',6)
        if HI:
            for i in range(seg): T.tube(D[i],U[i+1],.038,'Keluli_Putih',4); T.tube(U[i],D[i],.038,'Keluli_Putih',4)
    for i in range(1,seg,2): T.sweep([P(i/seg,j/ny,-.01) for j in range(ny+1)],.05,'Keluli_Putih',4)
    for y in(6.2,12.2,18.2,24.2,30.2,36.2):
        t=(y-y0)/(y1-y0)
        for i in(.09,.91,.36,.64) if y>19 and y<33 else (.09,.91):
            x=x0+(x1-x0)*i
            z=arc(x0,x1,zc(t),rise(t),40)[round(i*40)][1]-.5
            T.cyl(x,y,0 if y>10.5 or i in(.09,.91) else 6,z,.27,'Keluli_Putih',16)
            for s in(1,-1): T.tube((x,y,z-1.6),(x,y+s*1.5,z+.2),.07,'Keluli_Putih',6)
    return S,T
put('Kanopi_Melayang',swoop(),Matrix(),'Jeti',"Kanopi melayang dari aras 1 terminal, naik ke +18.5 m di hujung sungai",'foto')
# balkoni + eskalator aras 1 -> dek
m=M(); m.prism(sbox(17.6,3.4,35.4,10.2),5.4,6,'Plaster_Putih'); m.poly(sbox(17.8,3.4,35.2,10.0),6.02,'Jubin_Lantai')
for l in([(17.8,3.6),(17.8,10),(20.2,10)],[(23.1,10),(25.0,10)],[(28.0,10),(29.9,10)],[(32.8,10),(35.2,10),(35.2,3.6)]): m.rail(l,6,1.1)
for x in(18.6,34.4): m.cyl(x,9.4,0,5.4,.3,'Keluli_Putih',14)
obj('Balkoni_Pelepasan',m,'Jeti',"Balkoni pelepasan aras 1",'foto')
run=6/math.tan(math.radians(30)); E=props.escalator().mesh('Eskalator')
for i,x in enumerate((21.65,31.35)): obj(f'Eskalator_Jeti_{i+1}',E,'Jeti',"Eskalator aras 1 ke dek jeti (naik 6 m, 30 darjah)",'foto',(x,10.2+1.4+run,0))
st=props.stair(6,2.8,36); obj('Tangga_Jeti',st,'Jeti',"Tangga tengah aras 1 ke dek",'anggaran',(26.5,10.2+st.run,0))
# ───────────── TERMINAL: struktur ─────────────
ATR=sbox(42,-35,58,-15); INN=OUTER.buffer(-.5); L1=INN.difference(ATR)
m=M(); m.prism(L1,5.4,6.0,'Plaster_Putih',bot='Siling'); m.poly(L1.intersection(OUTER.buffer(-3)),6.02,'Jubin_Lantai'); m.poly(L1.difference(OUTER.buffer(-3)),6.02,'Konkrit'); obj('Terminal_Papak_Aras1',m,'Terminal',"Papak aras 1 (+6.0 m) dengan atrium",'foto')
m=M(); cz=CANAL.buffer(.8); GR=OUTER.buffer(-1.4)
for x,y in ring_pts(OUTER.buffer(-1.3),7.6,.4):
    if 13<x<40 and y>0: continue
    m.cyl(x,y,-7 if cz.contains(Point(x,y)) else 0,10.6,.45,'Plaster_Putih',18,caps=False)
gx=[5+i*11 for i in range(10)]; gy=[-8,-20,-32,-44]; IN5=OUTER.buffer(-4.5)
for x in gx:
    for y in gy:
        p=Point(x,y)
        if IN5.contains(p) and not ATR.buffer(.6).contains(p):
            m.box(x-.4,y-.4,-7 if cz.contains(p) else 0,x+.4,y+.4,5.4,'Plaster_Putih','bt'); m.cyl(x,y,6,10.6,.38,'Plaster_Putih',16,caps=False)
obj('Terminal_Tiang',m,'Terminal',"Tiang bulat perimeter dan grid dalaman 11 x 12 m",'foto')
m=M()
for x in gx:
    for l in lines(LineString([(x,-80),(x,20)]).intersection(L1.buffer(-.3))): (a,b),(c,d)=l.coords[0],l.coords[-1]; m.beam((a,b,5.0),(c,d,5.0),.5,.85,'Plaster_Putih')
for y in gy:
    for l in lines(LineString([(-20,y),(140,y)]).intersection(L1.buffer(-.3))): (a,b),(c,d)=l.coords[0],l.coords[-1]; m.beam((a,b,5.1),(c,d,5.1),.4,.65,'Plaster_Putih')
e=[Vector((*p,5.0)) for p in OUTER.buffer(-1.3).exterior.simplify(.02).coords]
for a,b in zip(e,e[1:]): m.beam(a,b,.45,.9,'Plaster_Putih')
obj('Terminal_Rasuk',m,'Terminal',"Rasuk aras 1 termasuk rentang merentasi alur Tok Pasai",'foto')
m=M(); m.box(-6.3,-54.4,0,-5.2,4.6,13.4,'Plaster_Putih'); obj('Terminal_Dinding_Barat',m,'Terminal',"Dinding bilah putih hujung barat",'lukisan')
m=M(); o=OUTER.buffer(-.75).exterior.difference(sbox(17,2,36,6)).difference(sbox(104,-28,120,-4)).difference(sbox(47,0,73,6)).difference(sbox(-8,-60,-3.8,8))
for l in lines(o): m.rail([p for p in l.simplify(.03).coords],6,1.1,'Keluli_Tahan_Karat')
m.rail([(42,-35),(58,-35),(58,-15),(42,-15),(42,-35)],6,1.1,'Keluli_Tahan_Karat'); obj('Terminal_Susur_Aras1',m,'Terminal',"Susur tangan teres aras 1",'foto')
# anjung tepi sungai (blok segi empat dalam foto BERNAMA)
m=M(); m.prism(sbox(47.5,3.3,72.5,10.4),5.4,6,'Plaster_Putih'); m.poly(sbox(47.5,3.3,72.5,10.4),6.02,'Jubin_Lantai')
for x in(48.6,54.3,60,65.7,71.4): m.cyl(x,9.4,0,10.2,.32,'Keluli_Putih',16,caps=False)
m.rail([(47.7,3.6),(47.7,10.2),(72.3,10.2),(72.3,3.6)],6,1.1,'Keluli_Tahan_Karat'); obj('Terminal_Anjung_Sungai',m,'Terminal',"Anjung tepi sungai, teres aras 1",'foto')
m=M(); m.prism(sbox(47,3,73,11.2),10.2,12.3,'Plaster_Putih',bot='Siling'); m.poly(sbox(47.4,3,72.6,10.8),12.32,'Kelabu'); obj('Terminal_Anjung_Bumbung',m,'Bumbung_Terminal',"Bumbung rata anjung sungai",'foto')
# ───────────── TERMINAL: bumbung ─────────────
NP=int(144*NS); PH=[2*math.pi*i/NP for i in range(NP)]; RO=[rad(OUTER,p) for p in PH]; RU=[rad(UP,p) for p in PH]; RI=[min(u*.945,o-1.0) for u,o in zip(RU,RO)]
at=lambda i,r,z:(CC[0]+r*math.cos(PH[i%NP]),CC[1]+r*math.sin(PH[i%NP]),z)
m=M(); nr=12 if HI else 6; E0,CR=15.3,4.3
ue=lambda i:E0+.35*math.cos(PH[i%NP]*2)
m.grid(lambda a,b:at(round(a*NP),RU[round(a*NP)%NP]*max(b,.002),E0*0+ue(round(a*NP))*b**6+E0*(1-b**6)+CR*(1-b**2.1)),NP,nr,'Bumbung_Emas',wrap=True,flip=True)
m.grid(lambda a,b:at(round(a*NP),RU[round(a*NP)%NP]*(1+.004*b),ue(round(a*NP))-.75*(1-b)),NP,1,'Bumbung_Emas',False,wrap=True)
m.grid(lambda a,b:at(round(a*NP),RU[round(a*NP)%NP]*(1-.09*b),ue(round(a*NP))-.75),NP,1,'Siling',False,wrap=True,flip=True)
obj('Bumbung_Emas_Atas',m,'Bumbung_Terminal',"Bumbung emas atas: cangkerang bujur ~115 x 49 m, puncak +19.6 m",'lukisan')
m=M(); m.grid(lambda a,b:at(round(a*NP),RO[round(a*NP)%NP]*(1-b)+RI[round(a*NP)%NP]*b,12.45+1.2*b**.8),NP,4 if HI else 2,'Bumbung_Emas',wrap=True)
obj('Bumbung_Emas_Bawah',m,'Bumbung_Terminal',"Bumbung emas bawah (skirt selatan)",'lukisan')
m=M(); m.grid(lambda a,b:at(round(a*NP),RI[round(a*NP)%NP],13.5+1.35*b),NP,1,'Hitam',False,wrap=True); obj('Bumbung_Klerestori',m,'Bumbung_Terminal',"Celah klerestori gelap antara dua lapis bumbung",'lukisan')
m=M(); m.walls(OUTER,10.6,12.5,'Plaster_Putih',smooth=False); m.poly(OUTER,10.6,'Siling',True)
f=OUTER.buffer(.25,join_style=2); m.prism(f.difference(OUTER),12.2,12.6,'Plaster_Putih'); m.prism(f.difference(OUTER),10.55,10.75,'Plaster_Putih')
for x in range(4,108,6):
    for y in range(-50,2,8):
        if IN5.contains(Point(x,y)): m.box(x-.6,y-.08,10.52,x+.6,y+.08,10.58,'Lampu')
obj('Bumbung_Fascia_Siling',m,'Bumbung_Terminal',"Gelang fascia putih 1.9 m dan siling aras 1",'foto')
# papan nama
def sign(txt,size,cx,mat='Biru'):
    m=M(); x=0; g=[]
    for ch in txt:
        if ch==' ': x+=size*.42; continue
        t=props.text(ch,size,.16,mat); g.append((x,t)); x+=t.w+size*.14
    for px,t in g:
        u=cx-x/2+px+t.w/2; y=-16-40*math.sqrt(1-((u-25)/87)**2); dy=40*((u-25)/87**2)/math.sqrt(1-((u-25)/87)**2)
        m.join(t,Matrix.Translation((u,y-.33,11.05))@Matrix.Rotation(math.atan(dy),4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Translation((-t.w/2,0,0)))
    return m
obj('Papan_Nama_Selatan',sign('TERMINAL FERI KUALA KEDAH',1.25,34),'Bumbung_Terminal',"Huruf timbul pada fascia selatan",'anggaran')
t=props.text('KUALA KEDAH',1.35,.16,'Biru'); m=M(); m.join(t,Matrix.Translation((60+t.w/2,11.3,10.75))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')); obj('Papan_Nama_Sungai',m,'Bumbung_Terminal',"Huruf timbul menghadap sungai",'anggaran')
# ───────────── TERMINAL: fasad kaca ─────────────
def glaze(m,lns,z0,z1,step=2.2,mid=True,kick=.35):
    for l in lns:
        n=max(1,round(l.length/step)); P=[l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]
        for (a,b),(c,d) in zip(P,P[1:]):
            m.add([(a,b,z0+kick),(c,d,z0+kick),(c,d,z1),(a,b,z1)],[(0,1,2,3)],'Kaca'); m.beam((a,b,z0+kick/2),(c,d,z0+kick/2),.14,kick,'Aluminium')
            if mid: m.beam((a,b,z0+2.6),(c,d,z0+2.6),.09,.10,'Aluminium')
        for a,b in P: m.box(a-.055,b-.055,z0,a+.055,b+.055,z1,'Aluminium','bt')
F1=OUTER.buffer(-3); D1=[sbox(19,0,34,3),sbox(50,0,70,3),sbox(100,-24,112,-10)]
F0=OUTER.buffer(-7).intersection(sbox(-3,-60,76,10)); D0=[sbox(a,-60,a+7,-40) for a in(8,28,52)]+[sbox(20,-5,33,5),sbox(-2,-5,3,5)]
cut=lambda P,D:[l for l in lines(_d(P,D))]
def _d(P,D):
    g=P.exterior
    for d in D: g=g.difference(d)
    return g
m=M(); glaze(m,cut(F1,D1),6,10.6); obj('Terminal_Kaca_Aras1',m,'Fasad',"Dinding kaca penuh aras 1",'lukisan')
m=M(); glaze(m,cut(F0,D0),.15,5.4); obj('Terminal_Kaca_Aras_Bawah',m,'Fasad',"Dinding kaca aras bawah, diundur 7 m",'lukisan')
# ───────────── DALAMAN (anggaran) ─────────────
m=M(); m.prism(F0,.02,.15,'Jubin_Lantai'); obj('Dalaman_Lantai',m,'Dalaman',"Lantai dewan tiket",'anggaran')
m=M()
def rooms(x0,y0,x1,y1,z,h,front,mat='Plaster_Putih'):
    m.box(x0,y0,z,x1,y1,z+h,mat); n=round((x1-x0)/4)
    for i in range(n):
        a=x0+(x1-x0)*i/n+.25; b=x0+(x1-x0)*(i+1)/n-.25; yy=y0 if front<0 else y1; m.box(a,yy,z+.1,b,yy+front*.04,z+2.6,'Kaca_Biru'); m.box(a,yy,z+2.75,b,yy+front*.12,z+3.35,['Biru','Jingga','Merah','Hijau_Dek'][i%4])
rooms(6,-22,38,-16,.15,3.6,-1); rooms(62,-34,74,-12,.15,3.6,-1); rooms(62,-40,82,-33,6,3.4,1); rooms(4,-46,28,-41,6,3.4,1)
m.box(-3.4,-30,.15,3,-8,3.8,'Plaster_Putih')
obj('Dalaman_Bilik_Kedai',m,'Dalaman',"Kedai, pejabat, tandas (susun atur anggaran)",'anggaran')
m=M()
for i in range(8): x=8+i*3.7; m.box(x,-23.8,.15,x+3.2,-23.1,1.2,'Biru'); m.box(x,-23.9,1.2,x+3.2,-22.9,1.26,'Keluli_Tahan_Karat'); m.box(x+.4,-22.1,2.9,x+2.8,-22.05,3.5,'Skrin')
for i in range(6):
    for j in range(4): x=9+i*5; m.cyl(x,-25.5-j*1.6,.15,1.1,.03,'Keluli_Tahan_Karat',6); m.cyl(x,-25.5-j*1.6,.15,.18,.17,'Keluli_Tahan_Karat',10)
    m.box(9+i*5-.02,-30.3,1.0,9+i*5+.02,-25.5,1.05,'Biru')
for i in range(7): x=20.2+i*1.9; m.box(x-.12,-3.6,6,x+.12,-2.0,7.0,'Keluli_Tahan_Karat'); m.box(x-.13,-3.0,6.9,x+.13,-2.7,7.05,'Skrin')
for x in(66,72): m.box(x,-24,6,x+1,-21,7.4,'Kelabu'); m.box(x-.6,-26,6.7,x+1.6,-19,6.8,'Hitam'); m.box(x+2.4,-22.7,6,x+2.6,-22.3,8.2,'Kelabu'); m.box(x+3.6,-22.7,6,x+3.8,-22.3,8.2,'Kelabu'); m.box(x+2.4,-22.7,8.2,x+3.8,-22.3,8.4,'Kelabu')
for x,y in((14,-8),(38,-12),(80,-20)): m.box(x-1.8,y-.06,8.9,x+1.8,y+.06,9.9,'Skrin'); m.box(x-1.9,y-.05,8.8,x+1.9,y+.05,10.6,'Aluminium')
obj('Dalaman_Kaunter_Pagar',m,'Dalaman',"Kaunter tiket, pagar pelepasan, pengimbas, skrin jadual",'anggaran')
for i,x in enumerate((45.5,48.4)): obj(f'Eskalator_Dalaman_{i+1}',E,'Dalaman',"Eskalator dewan utama",'anggaran',(x,-31.8+run,0))
m=M(); m.prism(sbox(53,-34,57.4,-29.5),0,.2,'Kelabu')
for x,y in((53,-34),(57.4,-34),(53,-29.5),(57.4,-29.5)): m.box(x-.1,y-.1,0,x+.1,y+.1,10.4,'Aluminium')
m.walls(sbox(53,-34,57.4,-29.5),.2,10.4,'Kaca'); m.box(53.3,-33.7,6,57.1,-29.8,8.3,'Keluli_Tahan_Karat'); obj('Dalaman_Lif',m,'Dalaman',"Lif panorama atrium",'anggaran')
m=M(); m.prism(sbox(44.0,-35,50,-33.2),5.4,6.02,'Jubin_Lantai'); obj('Dalaman_Pendarat_Eskalator',m,'Dalaman','Pendarat eskalator','anggaran')
B=props.bench().mesh('Bangku'); k=0
for x in range(6,40,3):
    for y in(-9,-10.6,-13,-14.6,-26,-27.6,-30,-31.6,-34,-35.6):
        if not any(abs(x+1.1-a)<1.9 and abs(y+.3-b)<.9 for a in gx for b in gy): k+=1; obj(f'Bangku_{k:03d}',B,'Dalaman','Bangku menunggu 4 tempat duduk','anggaran',(x,y,6.02))
for x in(-20,-14,8,14,42,50,56,76):
    for y in(59.6,): k+=1; obj(f'Bangku_{k:03d}',B,'Jeti','Bangku menunggu 4 tempat duduk','anggaran',(x,y+.6,0))
# ───────────── TAPAK ─────────────
FW=props  # singkatan
main=sbox(-33,-161,200,-146)
CPK=sbox(137,-67,170,15); CORE=sbox(129,-33,137,-21); SUB=sbox(-24,-56,-12,-40)
walk=[sbox(-31,-146,-28.5,-1),sbox(-33,-146,200,-142.5),sbox(20,-87,24,-59),sbox(48,-87,52,-59),sbox(96,-6,113,20),sbox(112,-30,129,-6)]
pav=OUTER.buffer(3.2).intersection(sbox(-12,-70,130,4))
for w in walk: pav=pav.union(w)
pav=pav.union(CPK.buffer(2)).union(CORE.buffer(1.5)).intersection(LAND.buffer(-1.0)).difference(CPK).difference(sbox(129,-150,200,-135)).difference(sbox(84,-150,96,-135)).difference(sbox(-20,-150,-6,-135))
gr=[Polygon([(38,3),(46,7.8),(56,9.8),(66,9.4),(75,5),(80,4.4),(38,4.4)]),CANAL.buffer(9).intersection(sbox(0,-142,110,-86)),sbox(-28.5,-142,-24,-62),sbox(24,-86,48,-72),sbox(0,-86,20,-76),sbox(64,-86,104,-74),sbox(172.5,-75,186,18),sbox(100,-73,136,-69.5),Polygon([(138,-74),(168,-74),(160,-112)])]
gr+=[sbox(-18,-104-i*0,-18+38,-101) for i in(0,)]+[sbox(-18,-123,16,-120),sbox(76,-104,120,-101),sbox(66,-123,118,-120)]
G=Polygon()
for g in gr: G=G.union(g.buffer(0))
MSQ=sbox(122,-126,137,-111)
G=G.union(MSQ.buffer(4)).difference(pav).difference(CANAL.buffer(.8).difference(COVER)).difference(MSQ).intersection(LAND.buffer(-1.0)).difference(sbox(129,-150,200,-135))
FLO=F0.buffer(.01)
m=M(); m.poly(LAND.buffer(-.9).difference(pav).difference(G).difference(CPK),0,'Asfalt'); obj('Tapak_Asfalt',m,'Tapak',"Jalan dan parkir terbuka",'lukisan')
m=M(); m.prism(pav.difference(FLO),0,.12,'Paver_Terakota','Konkrit','-'); obj('Tapak_Paver',m,'Tapak',"Laluan pejalan kaki paver terakota",'lukisan')
m=M(); m.prism(G,0,.15,'Rumput','Konkrit','-'); obj('Tapak_Rumput',m,'Tapak',"Lanskap",'lukisan')
# tebing: dinding cerucuk + rasuk kap (foto)
m=M(); cap=LAND.difference(LAND.buffer(-.9)).difference(sbox(-34,-166,-32.05,3)).difference(sbox(-46,-166,201,-164.05)).difference(sbox(199.05,-166,201,30)); m.prism(cap,-.75,.12,'Konkrit')
shore=LAND.buffer(-.45).exterior.difference(sbox(-34,-166,-32,.2)).difference(sbox(-46,-167,201,-164)).difference(sbox(199,-166,201,24)); st_=.8 if HI else 2.4
for l in lines(shore):
    n=int(l.length/st_)
    for i in range(n+1): p=l.interpolate(i*st_); m.cyl(p.x,p.y,-7,-.74,.40 if HI else 1.2,'Konkrit_Lusuh',8,caps=False)
obj('Tebing_Cerucuk',m,'Tapak',"Dinding penahan cerucuk rapat dengan rasuk kap konkrit",'foto')
m=M(); m.prism(COVER.intersection(CANAL.buffer(1)),-.7,-.02,'Konkrit'); obj('Tebing_Pembetung',m,'Tapak',"Papak penutup alur di plaza hadapan",'lukisan')
# tanda jalan
m=M(); Z=.015
def ln(x0,y0,x1,y1,mat='Cat_Putih_Jalan'): m.add([(x0,y0,Z),(x1,y0,Z),(x1,y1,Z),(x0,y1,Z)],[(0,1,2,3)],mat)
for x in range(-32,198,9): ln(x,-157.6,x+4,-157.45); ln(x,-149.7,x+4,-149.55)
ln(-33,-153.9,200,-153.75,'Cat_Kuning'); ln(-33,-153.4,200,-153.25,'Cat_Kuning')
lots=[]
for x0,x1,ys in((-18,18,(-101,-109.4,-120,-128.4)),(76,118,(-101,-109.4,-120)),(-18,18,(-92.6,)),(104,132,(-92,))):
    for y in ys:
        up=y in(-101,-120,-92.6,-92); yy=y if up else y; n=int((x1-x0)/2.5)
        for i in range(n+1):
            x=x0+i*2.5
            if CANAL.buffer(9.5).contains(Point(x,yy+2.5)) or MSQ.buffer(4.2).intersects(Point(x,yy+2)): continue
            ln(x-.05,yy,x+.05,yy+5.0); 
            if i<n and not CANAL.buffer(9.5).intersects(sbox(x,yy,x+2.5,yy+5)) and not MSQ.buffer(4.2).intersects(sbox(x,yy,x+2.5,yy+5)): lots.append((x+1.25,yy+2.5,math.pi/2 if up else -math.pi/2))
for i in range(5): x=-2+i*4.4; ln(x,-70.4,x+.12,-60.4,'Cat_Kuning')
for i in range(9): ln(20.2+i*.0,-87.2-i*1.0,23.8,-86.7-i*1.0) if i<5 else ln(48.2,-87.2-(i-5)*1.0,51.8,-86.7-(i-5)*1.0)
obj('Tapak_Tanda_Jalan',m,'Tapak',"Garisan jalan & petak parkir",'anggaran')
# dasar sungai / lumpur pasang surut
N=LAND.union(sbox(-46,-166,201,-20)); sx=60 if HI else 24; sy=44 if HI else 18
def bed(i,j):
    x=-110+380*i; y=-60+260*j; d=0 if N.contains(Point(x,y)) else N.distance(Point(x,y)); cd=CANAL.distance(Point(x,y))
    h=-1.9-1.5*(1-math.exp(-d/16))-2.6*(1-math.exp(-max(0,d-34)/22))+.22*math.sin(x*.21+math.sin(y*.13)*2)*math.cos(y*.17)
    h-=1.1*math.exp(-(cd/5)**2) if y<30 else .9*math.exp(-((x-91-(y-30)*.1)/7)**2)*max(0,1-(y-30)/30); return (x,y,h if d>0 else min(h,-3.0))
m=M(); m.grid(bed,sx,sy,'Lumpur'); obj('Dasar_Lumpur',m,'Tapak',"Dataran lumpur pasang surut",'foto')
# ───────────── JEJAMBAT ─────────────
CL=chaikin([(200,-141),(182,-139),(162,-122),(144,-99),(131,-76)],3); L=LineString(CL); W=5.8
DK=LineString(chaikin([(131.6,-77),(130.4,-52),(124,-24),(122,-10)],3)).buffer(4.4,cap_style=2).union(LineString(chaikin([(129,-73),(117,-60),(110.5,-46),(112,-32),(118,-16)],3)).buffer(4.0,cap_style=2)).union(sbox(110,-29,128.6,-7)).union(sbox(126.2,-79,136.6,-74)).difference(OUTER.buffer(-.4)).difference(CORE).difference(CPK.buffer(.3)).buffer(-.6).buffer(.6)
zr=lambda s:min(6,max(0,(s-4)*.075))
m=M(); nn=int(L.length/2.5); prev=None
def frame(s):
    p=L.interpolate(s); a,b=L.interpolate(max(0,s-.5)),L.interpolate(min(L.length,s+.5)); t=Vector((b.x-a.x,b.y-a.y,0)).normalized(); return Vector((p.x,p.y,zr(s))),Vector((-t.y,t.x,0))
fr=[frame(L.length*i/nn) for i in range(nn+1)]
prof=[(-W,0,'Asfalt'),(W,0,'Plaster_Putih'),(W,.95,'Plaster_Putih'),(W+.3,.95,'Plaster_Putih'),(W+.3,-.9,'Konkrit'),(-W-.3,-.9,'Plaster_Putih'),(-W-.3,.95,'Plaster_Putih'),(-W,.95,'Plaster_Putih')]
for k,(a,h,mt) in enumerate(prof):
    a2,h2,_=prof[(k+1)%8]; v=[]
    for p,n in fr: v+=[p+n*-a+Vector((0,0,h+.02)),p+n*-a2+Vector((0,0,h2+.02))]
    m.add(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(nn)],mt)
for i in range(nn):
    if i%3==0: p,n=fr[i]; q,_=fr[i+1]; m.beam(p+Vector((0,0,.035)),q+Vector((0,0,.035)),.14,.01,'Cat_Putih_Jalan')
for i in range(4,nn,7):
    p,n=fr[i]
    if p.z>2.2: m.cyl(p.x,p.y,0,p.z-1.6,.75,'Konkrit',18,caps=False); m.beam(p-n*4.2+Vector((0,0,-1.3)),p+n*4.2+Vector((0,0,-1.3)),1.4,.85,'Konkrit')
m.prism(DK,5.1,6.0,'Asfalt','Plaster_Putih','Konkrit')
pr=DK.buffer(0).difference(DK.buffer(-.3)).difference(OUTER.buffer(1)).difference(sbox(125,-80.5,137.2,-73.6)).difference(sbox(127,-31,130,-22)).buffer(0); m.prism(pr,6,6.95,'Plaster_Putih')
for x,y in((131,-72),(130,-56),(127,-40),(121,-26),(121,-12),(118,-60),(111,-48)): m.cyl(x,y,0,4.5,.7,'Konkrit',18,caps=False); m.cyl(x,y,4.3,5.1,.7,'Konkrit',18,1.5)
obj('Jejambat',m,'Jejambat',"Jejambat dua hala ke tempat turun penumpang aras 1",'lukisan')
m=M(); m.prism(sbox(107.5,-23,121,-9),10.2,10.75,'Bumbung_Emas',bot='Siling'); m.prism(sbox(120,-28,129.4,-21.5),9.5,9.65,'Kaca_Biru')
for x in(120.3,124.7,129): m.beam((x,-28,9.4),(x,-21.5,9.4),.12,.2,'Keluli_Putih')
obj('Kanopi_Penghubung_Bumbung',m,'Bumbung_Terminal',"Kanopi emas + kaca biru penghubung ke parkir",'lukisan')
m=M(); [m.cyl(x,y,6,10.2 if x<121 else 9.4,.2,'Keluli_Putih',12) for x,y in((119.5,-10.5),(119.5,-20.3),(124.5,-21.8),(124.5,-27.7))]; obj('Kanopi_Penghubung_Tiang',m,'Jejambat',"Tiang kanopi penghubung",'anggaran')
# ───────────── PARKIR BERTINGKAT ─────────────
FH=3.3; NF=6; m=M(); x0,y0,x1,y1=CPK.bounds; ramp=sbox(139,-62,145,-34)
m.prism(CPK,-.2,.02,'Konkrit')
for k in range(1,NF): m.prism(CPK.difference(ramp),k*FH-.35,k*FH,'Konkrit')
m.prism(CPK,NF*FH-.4,NF*FH,'Plaster_Putih')
for k in range(NF-1): a,b=(-62,-34) if k%2==0 else (-34,-62); m.beam((142,a,k*FH-.15),(142,b,(k+1)*FH-.15),6,.3,'Konkrit')
for i in range(11):
    y=y0+.5+i*8.1
    for x in(x0+.5,x0+8.6,x0+16.5,x1-8.6,x1-.5): m.box(x-.35,y-.35,0,x+.35,y+.35,NF*FH-.4,'Plaster_Putih','bt')
obj('Parkir_Struktur',m,'Parkir',"Parkir bertingkat 33 x 82 m, 6 aras (sekitar 420 petak)",'lukisan')
m=M(); gw=lambda a,b,s:m.box(a[0],a[1],2.6,b[0],b[1],NF*FH+.3,'Dinding_Hijau')
WG=[(-67,-62.5),(-50,-45.5),(-38.5,-34),(-13,-8.5),(4,8.5)]
for a,b in WG: m.box(x0-.35,a,2.6,x0-.05,b,NF*FH+.4,'Dinding_Hijau'); m.box(x1+.05,a,2.6,x1+.35,b,NF*FH+.4,'Dinding_Hijau')
for a,b in((137,141.5),(150.5,156.5),(165.5,170)): m.box(a,y0-.35,2.6,b,y0-.05,NF*FH+.4,'Dinding_Hijau'); m.box(a,y1+.05,2.6,b,y1+.35,NF*FH+.4,'Dinding_Hijau')
obj('Parkir_Dinding_Hijau',m,'Parkir',"Jalur dinding hijau menegak",'lukisan')
m=M()
for k in range(1,NF+1):
    z=k*FH; h0,h1=z-.45,z+.95
    if k==NF: h0,h1=z-.5,z+1.0
    m.box(x1-.05,y0,h0,x1+.12,y1,h1,'Plaster_Putih'); m.box(x0,y0-.12,h0,x1,y0+.05,h1,'Plaster_Putih'); m.box(x0,y1-.05,h0,x1,y1+.12,h1,'Plaster_Putih'); m.box(x0-.12,-34,h0,x0+.05,y1,h1,'Plaster_Putih'); m.box(x0-.12,y0,h0,x0+.05,-62.5,h1,'Plaster_Putih')
    if k==NF: m.box(x0-.12,-62.5,h0,x0+.05,-34,h1,'Plaster_Putih')
    else:
        a,b=(-62.5,-34) if (k-1)%2==0 else (-34,-62.5); m.beam((x0-.04,a,(k-1)*FH+.25+(.0)),(x0-.04,b,k*FH+.25),.17,1.3,'Plaster_Putih')
for y in(-62.5,-50,-45.5,-34,-13,-8.5,4,8.5,y1,y0):
    for x in(x0-.45,x1+.45): m.box(x-.15,y-.18,0,x+.15,y+.18,NF*FH+1.1,'Plaster_Putih')
for x in(x0,141.5,150.5,156.5,165.5,x1):
    for y in(y0-.45,y1+.45): m.box(x-.18,y-.15,0,x+.18,y+.15,NF*FH+1.1,'Plaster_Putih')
rim=CPK.buffer(-.2).difference(CPK.buffer(-1.3)); m.prism(rim,NF*FH,NF*FH+.55,'Paver_Terakota')
obj('Parkir_Parapet',m,'Parkir',"Parapet putih, jalur cerun tanjakan, bingkai pekebun terakota",'lukisan')
m=M(); Zr=NF*FH
for a,b in((-60,-30),(-20,9)):
    for i in range(4):
        x=142.5+i*5.6; v=[(x,a,Zr+1.0),(x+5.0,a,Zr+1.55),(x+5.0,b,Zr+1.55),(x,b,Zr+1.0)]; m.add(v,[(0,1,2,3)],'Solar',False,[[(0,0),(2.5,0),(2.5,(b-a)/2),(0,(b-a)/2)]]); m.add([(p[0],p[1],p[2]-.06) for p in v],[(3,2,1,0)],'Kelabu')
        for y in range(int(a)+1,int(b),6): m.box(x+.3,y,Zr,x+.4,y+.1,Zr+1.0,'Aluminium'); m.box(x+4.6,y,Zr,x+4.7,y+.1,Zr+1.48,'Aluminium')
obj('Parkir_Solar',m,'Parkir',"Dua medan panel solar atas bumbung",'lukisan')
m=M(); a,b,c,d=CORE.bounds; m.prism(CORE,0,23.2,'Plaster_Putih'); m.prism(CORE.buffer(.4,join_style=2),23.2,23.6,'Plaster_Putih')
m.box(a-.05,-29,6.1,a+.02,-25,9.2,'Hitam'); m.box(a-.05,-29,12,a+.02,-25,21,'Kaca_Biru'); m.box(a+1.5,b-.05,2.8,a+3,b+.02,21,'Kaca_Biru'); m.box(a-.05,-28.5,.1,a+.02,-25.5,2.7,'Hitam')
obj('Parkir_Menara_Lif',m,'Parkir',"Menara lif & tangga, sambung ke jejambat aras 1",'lukisan')
# ───────────── RORO, pencawang, masjid, guard ─────────────
m=M(); RP=Polygon([(100,14),(113,19),(110,42),(98,42),(98,44),(98,60),(88.5,60),(88.5,44),(96,42)]).buffer(0).difference(ALL.buffer(-.5)); m.prism(RP,-.7,-.02,'Konkrit')
for p in ring_pts(max(geoms(RP.buffer(-1)),key=lambda g:g.area),6): m.cyl(p[0],p[1],-9,-.6,.4,'Konkrit_Lusuh',12,caps=False)
m.beam((98,52,-.2),(103.4,52,.3),7,.25,'Kelabu')
for y in(47,57): m.cyl(100,y,-9,3,.45,'Kelabu',12); m.cyl(100,y,2.2,3,.47,'Cat_Kuning',12)
for l in lines(RP.buffer(-.2).exterior.difference(sbox(97,44,99,60)).difference(ALL.buffer(.5))): m.rail(list(l.coords),0,1.1)
obj('RORO_Jeti_Tanjakan',m,'RORO',"Dek dan tanjakan feri RORO/kargo",'lukisan')
m=M(); m.prism(SUB,0,4.2,'Plaster_Putih'); m.prism(SUB.buffer(.5,join_style=2),4.2,4.5,'Plaster_Putih'); a,b,c,d=SUB.bounds
for i in range(3): x=a+.6+i*3.7; m.add([(x,b+.7,4.7),(x+3.4,b+.7,4.95),(x+3.4,d-.7,4.95),(x,d-.7,4.7)],[(0,1,2,3)],'Solar',False,[[(0,0),(1.7,0),(1.7,7),(0,7)]])
for i in range(4): m.box(c-.02,b+1.2+i*3.7,.1,c+.05,b+3.6+i*3.7,2.8,'Kelabu')
obj('Pencawang_Elektrik',m,'Bangunan_Sokongan',"Pencawang elektrik berbumbung solar",'lukisan')
def hip(m,P,z,h,ov,mat):
    a,b,c,d=P.buffer(ov,join_style=2).bounds; w,l=(c-a)/2,(d-b)/2; r=min(w,l); q=[(a,b,z),(c,b,z),(c,d,z),(a,d,z)]; q+=[((a+c)/2-(w-r),(b+d)/2-(l-r),z+h),((a+c)/2+(w-r),(b+d)/2+(l-r),z+h)]
    m.add(q,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)] if l>w else [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat); m.add(q[:4],[(3,2,1,0)],'Siling')
m=M(); m.prism(MSQ,0,4.2,'Plaster_Putih'); hip(m,MSQ,4.2,2.6,1.4,'Biru'); u=sbox(126.2,-121.8,132.8,-115.2); m.prism(u,5,7.6,'Plaster_Putih'); hip(m,u,7.6,2.0,.9,'Biru')
m.grid(lambda i,j:(129.5+1.55*math.cos(6.2832*i)*math.cos(math.pi/2*min(j,.99))*(1+.12*math.sin(math.pi*j)),-118.5+1.55*math.sin(6.2832*i)*math.cos(math.pi/2*min(j,.99))*(1+.12*math.sin(math.pi*j)),9.3+2.3*j),18,8,'Bumbung_Emas',wrap=True); m.tube((129.5,-118.5,11.5),(129.5,-118.5,13),.05,'Cat_Kuning')
for i in range(5):
    x=123.4+i*2.7; m.box(x,-126.04,.9,x+1.5,-125.98,3.2,'Kaca_Biru'); m.box(x,-111.02,.9,x+1.5,-110.96,3.2,'Kaca_Biru'); m.box(121.96,-125+i*2.7,.9,122.02,-123.5+i*2.7,3.2,'Kaca_Biru')
obj('Masjid_India_Konteks',m,'Bangunan_Sokongan',"Masjid India Kuala Kedah (konteks, dipermudah)",'foto')
m=M()
for x in(-14.5,90.5): m.box(x-1.2,-137,0,x+1.2,-134,2.7,'Plaster_Putih'); m.box(x-1.8,-137.6,2.7,x+1.8,-133.4,2.9,'Bumbung_Emas'); m.box(x-1.22,-136.6,1.1,x+1.22,-134.4,2.1,'Kaca_Biru'); m.box(x+1.6,-135.6,0,x+1.9,-135.3,1.1,'Cat_Kuning'); m.box(x+1.7,-135.5,.95,x+5.2,-135.4,1.07,'Merah')
obj('Pondok_Pengawal',m,'Bangunan_Sokongan',"Pondok pengawal & palang",'anggaran')
m=M()
for x in(20,48):
    m.box(x-.3,-86,3.2,x+4.3,-59.6,3.32,'Bumbung_Emas'); m.box(x-.3,-86,3.1,x+4.3,-59.6,3.2,'Siling')
    for i in range(6):
        for s in(.1,3.9): m.cyl(x+s,-85+i*4.9,0,3.1,.09,'Keluli_Putih',8)
obj('Laluan_Berbumbung',m,'Bangunan_Sokongan',"Laluan berbumbung ke parkir terbuka",'anggaran')
# ───────────── KENDERAAN & KAPAL ─────────────
f1=props.fast_ferry().mesh('Feri_Laju_A'); f2=props.fast_ferry('Merah','Biru').mesh('Feri_Laju_B')
for i,b in enumerate(BERTH): obj(f'Feri_Laju_{i+1}',[f1,f2,f1][i],'Kapal',"Feri laju Langkawi ~36 m (generik)",'anggaran',(b+(0 if i<2 else -1.5),77.75,-2.75),0)
obj('Feri_RORO',props.roro(),'Kapal',"Feri RORO ~40 m (generik)",'lukisan',(123.6,52,-2.6))
fb=[props.fishing().mesh('Bot_Nelayan_A'),props.fishing('Hijau_Dek','Jingga').mesh('Bot_Nelayan_B')]
for i in range(7): obj(f'Bot_Nelayan_{i+1}',fb[i%2],'Kapal',"Bot nelayan tradisional",'foto',(-47+i*3.7 if i<4 else 150+i*4,9+R.uniform(-1,1) if i<4 else 33,-2.7),math.pi/2+R.uniform(-.06,.06))
CM=[props.car(c).mesh('Kereta_'+c) for c in('Plaster_Putih','Kelabu','Merah','Hitam','Biru')]
k=0
for x,y,a in lots:
    if R.random()<.62: k+=1; obj(f'Kereta_{k:03d}',CM[min(4,int(R.random()**1.7*5))],'Kenderaan','Kereta','anggaran',(x,y,0),a+(math.pi if R.random()<.5 else 0))
for lv in range(6):
    for i in range(20):
        for x,a in((141.2,0),(166.4,math.pi)):
            y=-65.6+i*4.05
            if (x<150 and -64<y<-32) or R.random()<.62 or min(abs(y-(y0+.5+q*8.1)) for q in range(11))<1.2: continue
            k+=1; obj(f'Kereta_{k:03d}',CM[int(R.random()*5)],'Kenderaan','Kereta','anggaran',(x-.6 if x<150 else x+.6,y,lv*FH+.02),a)
for x,y,z,a in((6,-63,0,0),(38,-63,0,0),(70,-155.5,0,0),(20,-159,0,0),(120,-151.5,0,math.pi),(-20,-148,0,math.pi),(122.5,-38,6,1.8),(114.5,-52,6,-1.9)): k+=1; obj(f'Kereta_{k:03d}',CM[k%5],'Kenderaan','Kereta','anggaran',(x,y,z),a)
bs=[props.bus('Plaster_Putih').mesh('Bas_Putih'),props.bus('Cat_Kuning').mesh('Bas_Kuning')]
for i,(x,y,a) in enumerate(((66,-66,-.05),(80,-66,-.05),(-5,-68,math.pi/2),(150,-155,0))): obj(f'Bas_{i+1}',bs[i%2],'Kenderaan','Bas ekspres','anggaran',(x,y,0),a)
# ───────────── LANSKAP & LAMPU ─────────────
TM=[props.tree_mesh(f'Pokok_{c}',props.tree(i+1,h,r)) for i,(c,h,r) in enumerate((('A',8.5,3.6),('B',10.5,4.4),('C',6.5,2.8)))]
MM=[props.tree_mesh(f'Bakau_{c}',props.tree(i+9,h,r,False,.8,40)) for i,(c,h,r) in enumerate((('A',4.6,2.8),('B',5.4,3.2),('C',3.8,2.3)))]
def scatter(area,step,meshes,name,z,lb,bk,s=(.85,1.2),jit=.35):
    a,b,c,d=area.bounds; y=b; n=0
    while y<=d:
        x=a+(step/2 if n%2 else 0)
        while x<=c:
            p=Point(x+R.uniform(-jit,jit)*step,y+R.uniform(-jit,jit)*step)
            if area.contains(p): scatter.k+=1; obj(f'{name}_{scatter.k:03d}',meshes[int(R.random()*3)],'Pokok' if name=='Pokok' else 'Bakau',lb,bk,(p.x,p.y,z+R.uniform(-.2,0)),R.random()*6.28,R.uniform(*s))
            x+=step
        y+=step*.87; n+=1
scatter.k=0; TA=G.difference(sbox(30,2,84,12)).difference(L.buffer(8)).difference(DK.buffer(3)).difference(MSQ.buffer(3)).buffer(-.6)
scatter(TA,6.6,TM,'Pokok',.1,'Pokok teduhan','lukisan')
for g in(DECK.buffer(3.2),):
    A=sbox(-26,5,-7,51).union(sbox(7,8,15,50)).union(sbox(40,17,82,50)).difference(g).difference(LAND.buffer(2.5)); scatter(A,4.4,MM,'Bakau',-2.35,'Bakau tebing','lukisan',(.8,1.15))
LP=props.lamp().mesh('Tiang_Lampu')
pts=[(x,y,0,a) for x,y,a in((-22,-90,0),(-22,-112,0),(19.5,-98,math.pi),(19.5,-126,math.pi),(74,-98,0),(74,-114,0),(121,-104,math.pi),(16,-72,0),(44,-72,0),(62,-72,0),(134,-5,math.pi),(133,-60,math.pi),(186,-60,math.pi),(186,-20,math.pi))]+[(x,-145.3,0,-math.pi/2) for x in range(-30,130,27)]
for i,(x,y,z,a) in enumerate(pts): obj(f'Tiang_Lampu_{i+1:02d}',LP,'Lampu_Jalan','Tiang lampu 7 m','anggaran',(x,y,z),a)
# ───────────── PELANGGARAN (fizik ringan) ─────────────
C=M(); c_=lambda P,a,b:C.prism(P,a,b,'Kelabu')
c_(LAND.simplify(.4),-7,0); c_(DECK,-.8,0); c_(F0.simplify(.3),0,.15); c_(L1.simplify(.3),5.4,6.02); c_(sbox(17.6,3.4,35.4,10.2),5.4,6.02); c_(sbox(47.5,3.3,72.5,10.4),5.4,6.02); c_(sbox(44,-35,50,-33.2),5.4,6.02); c_(DK.simplify(.2),5.1,6); c_(COVER.intersection(CANAL.buffer(1)),-.7,0); c_(RP,-.7,-.02)
for x in(21.65,31.35): C.beam((x,10.2+1.4+run,-.1),(x,10.2+1.4,5.92),1.5,.2,'Kelabu'); C.box(x-.75,10,5.6,x+.75,11.8,6.02,'Kelabu')
C.beam((26.5,10.2+st.run,-.1),(26.5,10.0,5.94),2.8,.2,'Kelabu')
for x in(45.5,48.4): y=-31.8+run; C.beam((x,y,-.1),(x,y-run,5.92),1.5,.2,'Kelabu'); C.box(x-.75,y-run-1.6,5.6,x+.75,y-run+.1,6.02,'Kelabu')
for k_ in range(1,NF+1): c_(CPK.difference(ramp) if k_<NF else CPK,k_*FH-.35,k_*FH)
for k_ in range(NF-1): a,b=(-62,-34) if k_%2==0 else (-34,-62); C.beam((142,a,k_*FH-.1),(142,b,(k_+1)*FH-.1),6,.2,'Kelabu')
for a_,b_ in zip(fr[::4],fr[4::4]): C.beam(a_[0]+Vector((0,0,-.4)),b_[0]+Vector((0,0,-.4)),2*W,.8,'Kelabu')
def wall(ls,z,h,t=.2):
    for l in ls:
        p=list(l.simplify(.15).coords)
        for (a,b),(c,d) in zip(p,p[1:]):
            if math.hypot(c-a,d-b)>.05: C.beam((a,b,z+h/2),(c,d,z+h/2),t,h,'Kelabu')
wall(cut(F1,D1),6,4.6); wall(cut(F0,D0),0,5.4); wall(lines(DECK.buffer(-.18).exterior.difference(sbox(-30,71,90,75)).difference(sbox(-10,-2,50,1.2))),0,1.1); wall(lines(o),6,1.1); wall(lines(ATR.exterior.difference(sbox(43,-36,51,-34))),6,1.1)
for q in(sbox(6,-22,38,-16),sbox(62,-34,74,-12),sbox(-3.4,-30,3,-8)): c_(q,0,4)
for q in(sbox(62,-40,82,-33),sbox(4,-46,28,-41)): c_(q,6,9.4)
for b in BERTH:   # tangga pendaratan feri
    C.box(b-5.5,71.4,WL-.35,b+5.5,74.1,WL,'Kelabu'); C.box(b-5.5,71.3,-2,b+5.5,71.42,1.1,'Kelabu'); r_=12*.0+36*.3*2/6
    for s in(1,-1): C.beam((b+s*(5.5-r_),72.6,WL-.1),(b+s*5.5,72.6,-.1),2.2,.2,'Kelabu')
C.box(-25,74.0,WL,85,74.2,1.1,'Kelabu')
C.box(-6.3,-54.4,0,-5.2,4.6,13.4,'Kelabu'); c_(CORE,0,23); c_(SUB,0,4.5); c_(MSQ,0,7)
C.f=[f for f in C.f]; obj('COL_Jeti_Kuala_Kedah',C,'Pelanggaran')
# ───────────── eksport ─────────────
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
import collections as cc
tot=cc.Counter(); uniq=0; seen=set()
for o in sc.collection.all_objects:
    tot[o['kumpulan']]+=tris(o)
    if o.data.name not in seen: seen.add(o.data.name); uniq+=tris(o)
stats=dict(mode=MODE,objek=len(sc.collection.all_objects),segi_tiga=sum(v for k,v in tot.items() if k!='Pelanggaran'),segi_tiga_unik=uniq-tot['Pelanggaran'],pelanggaran=tot['Pelanggaran'],ikut_kumpulan=dict(tot),bahan=len(kit._cache)); print(json.dumps(stats,indent=1))
json.dump(stats,open(f'{OUT}/stats_{MODE}.json','w'),indent=1)
def sel(f):
    for o in sc.collection.all_objects: o.select_set(f(o))
G_=dict(export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_image_format='AUTO',export_apply=False)
nc=lambda o:o['kumpulan']!='Pelanggaran'
if MODE=='hi':
    sel(nc); bpy.ops.export_scene.gltf(filepath=f'{OUT}/JetiKualaKedah_LOD0.glb',**G_)
    sel(lambda o:not nc(o)); bpy.ops.export_scene.gltf(filepath=f'{OUT}/JetiKualaKedah_COL.glb',**{**G_,'export_materials':'NONE'})
else:
    sel(nc); bpy.ops.export_scene.gltf(filepath=f'{OUT}/JetiKualaKedah_LOD1.glb',**G_)
if 'full' in sys.argv:
    sel(nc); s='LOD0' if MODE=='hi' else 'LOD1'
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/JetiKualaKedah_{s}.fbx',use_selection=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='COPY',embed_textures=True,mesh_smooth_type='FACE',use_tspace=False)
    if MODE=='hi':
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/JetiKualaKedah.blend',compress=True)

    if MODE=='hi':
        os.makedirs(f'{OUT}/props',exist_ok=True)
        for n in('Feri_Laju_1','Feri_RORO','Bot_Nelayan_1','Bot_Nelayan_2','Kereta_001','Bas_1','Bas_2','Bangku_001','Eskalator_Jeti_1','Tiang_Lampu_01','Pokok_001','Bakau_100'):
            o=bpy.data.objects.get(n) or next(x for x in sc.collection.all_objects if x.name.startswith(n.split('_')[0]))
            l,r,s=o.location.copy(),o.rotation_euler.copy(),o.scale.copy(); o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,1,1)
            sel(lambda x:x==o); bpy.ops.export_scene.gltf(filepath=f'{OUT}/props/{o.data.name}.glb',**G_); o.location,o.rotation_euler,o.scale=l,r,s
