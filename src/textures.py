"""Tekstur PBR prosedural (tileable) untuk aset Jeti Kuala Kedah."""
import numpy as np, os, math, random
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures')
rng=np.random.default_rng(7); random.seed(7)
def noise(n,beta=1.6,lo=1):
    f=np.fft.fftfreq(n)*n; r=np.hypot(*np.meshgrid(f,f)); r[0,0]=1
    a=np.where(r<lo,0,r**-beta); s=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*a).real
    return (s-s.mean())/s.std()
def save(name,a): Image.fromarray(np.clip(a*255,0,255).astype('uint8')).save(f'{OUT}/{name}.jpg',quality=88)
def rgb(c,m): return np.array(c)[None,None,:]*m[...,None]
def normal(name,h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    n=np.stack([-dx,dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); save(name,n*.5+.5)
def main():
    N=512; y,x=np.mgrid[0:N,0:N]/N
    n1,n2,n3=noise(N,1.7),noise(N,.9,20),noise(N,2.2)
    c=1+.05*n1+.03*n2; save('concrete_c',rgb([.70,.69,.66],c)); normal('concrete_n',n1*.6+n2*.5,.35)
    c=1+.14*n3+.06*n2; save('concrete_stain_c',rgb([.46,.45,.41],c))
    # bumbung: rusuk standing-seam setiap 1/8 jubin
    p=(x*8)%1; rib=np.exp(-((p-.5)/.07)**2); pan=np.floor(x*8); tone=rng.normal(size=8)[pan.astype(int)]
    save('roof_gold_c',rgb([.80,.565,.17],1+.022*tone+.03*n1-.10*np.exp(-((p-.62)/.05)**2))); normal('roof_n',rib,2.2)
    p=(x*8)%1; tr=np.clip(np.minimum(np.abs(p-.5)*-8+2.4,1),0,1); save('deck_white_c',rgb([.86,.87,.87],1-.10*(1-tr)+.012*n1)); normal('deck_n',tr,1.6)
    c=1+.07*n2+.025*n1; save('asphalt_c',rgb([.36,.36,.365],c)); normal('asphalt_n',n2,.5)
    # paver terakota
    b=np.zeros((N,N)); R=16;C=8
    row=np.floor(y*R); xx=(x*C+.5*(row%2))%C; fx=xx%1; fy=(y*R)%1
    e=np.minimum(np.minimum(fx,1-fx)*2,np.minimum(fy,1-fy)); j=np.clip(e/.09,0,1)
    t=rng.normal(size=(R,C))[row.astype(int),np.floor(xx).astype(int)]
    save('paver_c',rgb([.76,.46,.32],(1+.08*t+.04*n2)*(.62+.38*j))); normal('paver_n',j,1.2)
    f=(x*4)%1,(y*4)%1; e=np.minimum(np.minimum(f[0],1-f[0]),np.minimum(f[1],1-f[1])); j=np.clip(e/.018,0,1)
    t=rng.normal(size=(4,4))[np.floor(y*4).astype(int),np.floor(x*4).astype(int)]
    save('tile_c',rgb([.84,.82,.78],(1+.025*t+.015*n1)*(.80+.20*j)))
    g=1+.20*n2+.12*n1; save('grass_c',np.stack([.30*g+.02*n1,.40*g,.17*g],-1))
    save('mud_c',rgb([.44,.38,.31],1+.10*n3+.06*n1)); normal('mud_n',n1+.6*n2,.5)
    # panel solar 6x10 sel dalam bingkai
    fx=(x*6)%1;fy=(y*10)%1; cell=(np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))>.05)*1.
    fr=(np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))<.018)*1.
    a=rgb([.05,.17,.42],1+.05*n1)*cell[...,None]+rgb([.30,.42,.60],np.ones((N,N)))*(1-cell[...,None])
    save('solar_c',a*(1-fr[...,None])+.8*fr[...,None])
    # dinding hijau + kad daun
    def leaves(sz,count,bg,wrap,L=(18,34),disc=False):
        im=Image.new('RGBA',(sz,sz),bg)
        for i in range(count):
            q=i/count
            if disc:
                r=(random.random()**.6)*sz*.43; a=random.random()*6.283; cx,cy=sz/2+r*math.cos(a),sz/2+r*math.sin(a)
            else: cx,cy=random.random()*sz,random.random()*sz
            l=random.uniform(*L); w=l*random.uniform(.34,.5); a=random.random()*6.283; s=.45+.6*q+random.uniform(-.1,.1)
            col=(int(82*s+random.uniform(-6,14)),int(118*s),int(46*s),255)
            pts=[(math.cos(t)*l/2,math.sin(t)*w/2*(1-.3*math.cos(t))) for t in np.linspace(0,6.283,12)]
            for ox in((-sz,0,sz) if wrap else (0,)):
                for oy in((-sz,0,sz) if wrap else (0,)):
                    ImageDraw.Draw(im).polygon([(cx+ox+px*math.cos(a)-py*math.sin(a),cy+oy+px*math.sin(a)+py*math.cos(a)) for px,py in pts],fill=col)
        return im
    leaves(512,1500,(34,48,22,255),True).convert('RGB').save(f'{OUT}/greenwall_c.jpg',quality=86)
    im=leaves(512,430,(60,86,34,0),False,(26,52),True); im.save(f'{OUT}/leaf_c.png')
    save('water_dummy',rgb([.4,.4,.3],np.ones((8,8)))); os.remove(f'{OUT}/water_dummy.jpg')
if __name__=='__main__': main(); print(sorted(os.listdir(OUT)))
