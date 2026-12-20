from PIL import Image, ImageOps, ImageEnhance
import numpy as np
im=Image.open('icon.jpg').convert('L')
def prep(n, crop=None, contrast=1.4, gamma=1.0, bgdark=0.0):
    g=im if crop is None else im.crop(crop)
    g=g.resize((n,n),Image.LANCZOS)
    g=ImageOps.autocontrast(g, cutoff=2)
    g=ImageEnhance.Contrast(g).enhance(contrast)
    a=(np.asarray(g).astype(float)/255.0)**gamma
    if bgdark:
        yy,xx=np.mgrid[0:n,0:n]; c=(n-1)/2; r=np.hypot(xx-c,yy-c)/(n/2)
        a=a*(1-bgdark*np.clip((r-0.55)/0.45,0,1))
    return a
def circle(n):
    yy,xx=np.mgrid[0:n,0:n]; c=(n-1)/2; return (xx-c)**2+(yy-c)**2 <= (n/2-0.5)**2
def fs(a):
    a=a.copy(); h,w=a.shape; out=np.zeros_like(a,bool)
    for y in range(h):
        for x in range(w):
            o=a[y,x]; nv=1.0 if o>=0.5 else 0.0; out[y,x]=nv>0; e=o-nv
            if x+1<w: a[y,x+1]+=e*7/16
            if y+1<h:
                if x>0: a[y+1,x-1]+=e*3/16
                a[y+1,x]+=e*5/16
                if x+1<w: a[y+1,x+1]+=e/16
    return out
def show(bits, name, scale):
    n=bits.shape[0]; g=np.zeros((n,n,3),np.uint8); g[:]=(30,110,60); g[bits]=(240,240,232)
    Image.fromarray(g).resize((n*scale,n*scale),Image.NEAREST).save(name)
if __name__=='__main__':
    big=fs(prep(150, gamma=1.35, bgdark=0.5))&circle(150); show(big,'v_big.png',4); np.save('big_bits.npy',big)
    face=fs(prep(88, crop=(150,60,330,240), gamma=1.2))&circle(88); show(face,'v_face.png',6); np.save('face_bits.npy',face)
    face2=fs(prep(88, crop=(40,30,370,360), gamma=1.3, bgdark=0.5))&circle(88); show(face2,'v_face2.png',6); np.save('face2_bits.npy',face2)
