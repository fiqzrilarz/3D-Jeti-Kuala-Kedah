"""Kit geometri kecil di atas bpy. Unit meter, Z ke atas, X=sepanjang tebing, Y=ke arah sungai."""
import bpy, os, math
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures'))
HI=True
# nama: (warna, kasar, logam, tekstur, normal, saiz jubin m, alfa, emisi)
MATS={
 'Konkrit':((.70,.69,.66),.9,0,'concrete_c','concrete_n',4,1,0),
 'Konkrit_Lusuh':((.46,.45,.41),.95,0,'concrete_stain_c','concrete_n',5,1,0),
 'Plaster_Putih':((.87,.87,.85),.75,0,None,None,4,1,0),
 'Keluli_Putih':((.84,.86,.87),.42,.15,None,None,1,1,0),
 'Bumbung_Emas':((.80,.565,.17),.38,.45,'roof_gold_c','roof_n',3.2,1,0),
 'Dek_Putih':((.86,.87,.87),.5,.15,'deck_white_c','deck_n',1.6,1,0),
 'Siling':((.90,.90,.88),.9,0,None,None,1,1,0),
 'Kaca':((.10,.20,.23),.06,.1,None,None,1,.42,0),
 'Kaca_Biru':((.10,.33,.58),.08,.1,None,None,1,.6,0),
 'Aluminium':((.32,.35,.37),.4,.7,None,None,1,1,0),
 'Keluli_Tahan_Karat':((.62,.64,.66),.28,.9,None,None,1,1,0),
 'Asfalt':((.36,.36,.365),.95,0,'asphalt_c','asphalt_n',5,1,0),
 'Paver_Terakota':((.76,.46,.32),.9,0,'paver_c','paver_n',2,1,0),
 'Jubin_Lantai':((.84,.82,.78),.35,0,'tile_c',None,2.4,1,0),
 'Rumput':((.30,.40,.17),1,0,'grass_c',None,6,1,0),
 'Dinding_Hijau':((.22,.32,.13),1,0,'greenwall_c',None,2.5,1,0),
 'Daun':((.30,.42,.17),.9,0,'leaf_c',None,1,'MASK',0),
 'Daun_Teras':((.17,.25,.09),1,0,None,None,1,1,0),
 'Batang':((.30,.24,.19),1,0,None,None,1,1,0),
 'Solar':((.05,.17,.42),.2,.2,'solar_c',None,2,1,0),
 'Lumpur':((.44,.38,.31),.6,0,'mud_c','mud_n',9,1,0),
 'Cat_Putih_Jalan':((.88,.88,.86),.8,0,None,None,1,1,0),
 'Cat_Kuning':((.88,.66,.10),.7,0,None,None,1,1,0),
 'Hitam':((.06,.06,.065),.75,0,None,None,1,1,0),
 'Merah':((.62,.10,.08),.6,0,None,None,1,1,0),
 'Biru':((.05,.17,.44),.5,.05,None,None,1,1,0),
 'Jingga':((.88,.36,.07),.5,.05,None,None,1,1,0),
 'Kelabu':((.42,.44,.46),.7,.1,None,None,1,1,0),
 'Hijau_Dek':((.16,.36,.30),.8,0,None,None,1,1,0),
 'Lampu':((1,.95,.82),.4,0,None,None,1,1,3.0),
 'Skrin':((.10,.35,.75),.3,0,None,None,1,1,1.2),
}
_cache={}
def lin(c): return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
def material(name):
    if name in _cache: return _cache[name]
    col,ro,me,tc,tn,ts,al,em=MATS[name]
    m=bpy.data.materials.new('M_'+name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me
    m.diffuse_color=(*lin(col),1)
    def img(f,cs):
        p=[os.path.join(TEX,f+e) for e in('.jpg','.png') if os.path.exists(os.path.join(TEX,f+e))][0]
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(p,check_existing=True); n.image.colorspace_settings.name=cs; return n
    if tc:
        t=img(tc,'sRGB'); nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
        if al=='MASK':
            r=nt.nodes.new('ShaderNodeMath'); r.operation='GREATER_THAN'; r.inputs[1].default_value=.45   # -> alphaMode MASK
            nt.links.new(t.outputs['Alpha'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Alpha'])
    if tn:
        t=img(tn,'Non-Color'); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    if al!='MASK' and al<1: b.inputs['Alpha'].default_value=al; m.surface_render_method='BLENDED'
    if em: b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=em
    m.use_backface_culling=not(al=='MASK' or name.startswith('Kaca'))
    _cache[name]=m; return m

class M:
    """Satu mesh bergabung; setiap muka ada bahan sendiri dan UV skala dunia."""
    def __init__(s): s.v=[]; s.f=[]
    def add(s,vs,fs,mat,smooth=False,uvs=None):
        o=len(s.v); s.v+=[tuple(p) for p in vs]
        for k,f in enumerate(fs): s.f.append(([i+o for i in f],mat,smooth,uvs[k] if uvs else None))
        return s
    def box(s,x0,y0,z0,x1,y1,z1,mat,skip=''):
        x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1))
        v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        F={'b':(3,2,1,0),'t':(4,5,6,7),'s':(0,1,5,4),'e':(1,2,6,5),'n':(2,3,7,6),'w':(3,0,4,7)}
        return s.add(v,[f for k,f in F.items() if k not in skip],mat)
    def beam(s,a,b,w,h,mat,up=(0,0,1)):
        """kotak dari a ke b, lebar w, tinggi h (berpusat)."""
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); up=Vector(up)
        if abs(d.dot(up))>.98: up=Vector((0,1,0))
        r=d.cross(up).normalized()*w/2; u=r.cross(d).normalized()*h/2
        v=[a-r-u,a+r-u,a+r+u,a-r+u,b-r-u,b+r-u,b+r+u,b-r+u]
        return s.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat)
    def sweep(s,pts,r,mat,n=6,closed=False,smooth=True,caps=True):
        pts=[Vector(p) for p in pts]
        if not HI: n=max(3,n//2)
        rings=[]; L=len(pts)
        for i,p in enumerate(pts):
            a=pts[i-1] if (i or closed) else p; b=pts[(i+1)%L] if (i<L-1 or closed) else p
            d=(b-a).normalized(); up=Vector((0,0,1)) if abs(d.z)<.95 else Vector((0,1,0))
            x=d.cross(up).normalized(); y=x.cross(d)
            rings+= [p+(x*math.cos(t)+y*math.sin(t))*r for t in (2*math.pi*(k+.5)/n for k in range(n))]
        f=[]
        for i in range(L if closed else L-1):
            j=(i+1)%L
            f+=[(i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k) for k in range(n)]
        s.add(rings,f,mat,smooth)
        if caps and not closed:
            o=len(s.v)-len(rings); s.f.append(([o+k for k in reversed(range(n))],mat,False,None)); s.f.append(([o+(L-1)*n+k for k in range(n)],mat,False,None))
        return s
    def tube(s,a,b,r,mat,n=6): return s.sweep([a,b],r,mat,n)
    def cyl(s,x,y,z0,z1,r,mat,n=14,r1=None,caps=True):
        if not HI: n=max(6,n//2)
        r1=r if r1 is None else r1; v=[]
        for z,q in((z0,r),(z1,r1)): v+=[(x+q*math.cos(2*math.pi*k/n),y+q*math.sin(2*math.pi*k/n),z) for k in range(n)]
        s.add(v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],mat,True)
        if caps:
            o=len(s.v)-2*n; s.f.append(([o+n+k for k in range(n)],mat,False,None)); s.f.append(([o+k for k in reversed(range(n))],mat,False,None))
        return s
    def poly(s,P,z,mat,down=False):
        """isi poligon shapely (boleh berlubang) pada aras z."""
        for g in geoms(P):
            loops=[list(g.exterior.coords)[:-1]]+[list(r.coords)[:-1] for r in g.interiors]
            V=[Vector((x,y,0)) for l in loops for x,y in l]
            tri=tessellate_polygon([[Vector((x,y,0)) for x,y in l] for l in loops]); F=[]
            for a,b,c in tri:
                if (V[b]-V[a]).cross(V[c]-V[a]).z<0: b,c=c,b
                F.append((c,b,a) if down else (a,b,c))
            s.add([(p.x,p.y,z) for p in V],F,mat)
        return s
    def walls(s,P,z0,z1,mat,inner=True,smooth=False):
        for g in geoms(P):
            rs=[(g.exterior,True)]+([(r,False) for r in g.interiors] if inner else [])
            for r,ext in rs:
                c=list(r.coords)[:-1]
                if r.is_ccw!=ext: c=c[::-1]
                n=len(c); s.add([(x,y,z0) for x,y in c]+[(x,y,z1) for x,y in c],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,smooth)
        return s
    def prism(s,P,z0,z1,mat,side=None,bot=None,smooth=False):
        s.poly(P,z1,mat); s.walls(P,z0,z1,side or mat,smooth=smooth)
        if bot!='-': s.poly(P,z0,bot or side or mat,True)
        return s
    def grid(s,fn,nu,nv,mat,smooth=True,uv=None,flip=False,wrap=False):
        """permukaan parametrik fn(i/nu,j/nv)->(x,y,z)."""
        W=nu if wrap else nu+1; v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(W)]; f=[];U=[]
        for j in range(nv):
            for i in range(nu):
                i1=(i+1)%W; q=[j*W+i,j*W+i1,(j+1)*W+i1,(j+1)*W+i]
                if flip:q=q[::-1]
                f.append(q)
                if uv:
                    u=[uv(i/nu,j/nv),uv((i+1)/nu,j/nv),uv((i+1)/nu,(j+1)/nv),uv(i/nu,(j+1)/nv)]; U.append(u[::-1] if flip else u)
        return s.add(v,f,mat,smooth,U if uv else None)
    def rail(s,pts,z=0,h=1.1,mat='Keluli_Putih',bars=4,step=2.0,post=.035):
        """susur tangan: tiang + palang; pts [(x,y)] atau [(x,y,z)]."""
        P=[Vector((*p,z)) if len(p)==2 else Vector(p) for p in pts]
        for a,b in zip(P,P[1:]):
            L=(b-a).length; n=max(1,round(L/step))
            for k in range(bars if HI else 2):
                zz=h*(1-k/(bars+.3)) if HI else h*(1-k*.5); s.sweep([a+Vector((0,0,zz)),b+Vector((0,0,zz))],.032 if k==0 else .014,mat,6 if k==0 else 4,caps=False)
            if HI:
                for i in range(n+1): p=a.lerp(b,i/n); s.box(p.x-post,p.y-post,p.z,p.x+post,p.y+post,p.z+h,mat,'bt')
        return s
    def xf(s,mx):
        s.v=[tuple(mx@Vector(p)) for p in s.v]; return s
    def join(s,o,mx=None):
        k=len(s.v); s.v+=[tuple(mx@Vector(p)) if mx else p for p in o.v]
        s.f+=[([i+k for i in f],m,sm,u) for f,m,sm,u in o.f]; return s
    def mesh(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],[f[0] for f in s.f]); ms=[]
        for f in s.f:
            if f[1] not in ms: ms.append(f[1])
        for m in ms: me.materials.append(material(m))
        idx={m:i for i,m in enumerate(ms)}
        me.polygons.foreach_set('material_index',[idx[f[1]] for f in s.f]); me.polygons.foreach_set('use_smooth',[f[2] for f in s.f])
        uv=me.uv_layers.new(name='UVMap').data; k=0
        for f,p in zip(s.f,me.polygons):
            if f[3]:
                for q in f[3]: uv[k].uv=q; k+=1
                continue
            ts=MATS[f[1]][5]; n=p.normal
            if abs(n.z)>.7: g=lambda c:(c[0]/ts,c[1]/ts)
            else:
                t=Vector((-n.y,n.x,0)); t=t.normalized() if t.length>1e-6 else Vector((1,0,0)); g=lambda c:((c[0]*t.x+c[1]*t.y)/ts,c[2]/ts)
            for i in f[0]: uv[k].uv=g(s.v[i]); k+=1
        me.validate(); me.update(); return me
def geoms(P): return [g for g in (P.geoms if hasattr(P,'geoms') else [P]) if g.geom_type=='Polygon' and g.area>1e-4]

COLS={}
def coll(name):
    if name not in COLS: COLS[name]=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(COLS[name])
    return COLS[name]
def obj(name,m,col,label='',bukti='anggaran',loc=(0,0,0),rot=0,scale=1):
    me=m.mesh(name) if isinstance(m,M) else m
    o=bpy.data.objects.new(name,me); coll(col).objects.link(o); o.location=loc; o.rotation_euler=(0,0,rot); o.scale=(scale,)*3
    if label: o['label']=label
    o['bukti']=bukti; o['kumpulan']=col; return o
def arc(x0,x1,zs,rise,n):
    """lengkung bulat antara dua tumpuan pada aras zs."""
    w=(x1-x0)/2; R=(w*w+rise*rise)/(2*rise); a=math.asin(min(1,w/R)); cx=(x0+x1)/2
    return [(cx+R*math.sin(t),zs+rise-R*(1-math.cos(t))) for t in (-a+2*a*i/n for i in range(n+1))]
