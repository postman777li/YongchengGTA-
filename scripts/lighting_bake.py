"""Distant static light masks derived solely from our geometry in local metres.
Red is occluder height when looking southeast at the daytime sun. Green is
a two-frequency contact occlusion estimate. Blue holds broad streetlamp spill.
The directional channel is ignored near the full-resolution shadow cascades.
"""
from plan import *
from rasterio import features
from affine import Affine
from PIL import Image
from scipy.ndimage import gaussian_filter,maximum_filter
from mesh import BAKE
from citymesh import DATA,read_json
OX,OZ=-6144,-5632
W,H=7168,5120
PITCH=2.
def height(w):
    # Encode heights as half metres. Paint roofs back-to-front for adjacent outlines.
    shapes=[(b['g'],min(247,round((b['h']+b['roof']*1.32)*2))) for b in w['buildings']]
    shapes.extend([(Point(TOWER).buffer(3.57),63),(Point(DONG_GATE).buffer(8.2),33),
                  (Point(STADIUM).buffer(59.),49)])
    for name in ('trees','landmarks','extras','alleys','district'):
        for x,z,rad,h,cat in load(BAKE/(name+'.json')).get('posts',[]):
            if cat=='tree':shapes.append((Point(x,z).buffer(max(1.75,rad*12.),quad_segs=2),round(rad*78)))
    shapes.sort(key=lambda x:x[1])
    return features.rasterize(shapes,out_shape=(H,W),transform=Affine(PITCH,0,OX,0,PITCH,OZ),fill=0,dtype='uint8')
def march(m):
    # 2m step towards the sun. The fractional X shift is accumulated periodically.
    a=m.copy()
    c=np.zeros_like(m)
    y=0;x=0
    for i in range(1,41):
        j=round(i*.42/.51);drop=round(i*PITCH*.76/.51*2)
        # Floor instead of byte wrap.
        k=c[:-i,:-j]
        h=m[i:,j:]
        np.subtract(np.maximum(h,drop),drop,out=k)
        np.maximum(a[:-i,:-j],k,out=a[:-i,:-j])
    return a
def emit():
    lamps=np.zeros((H,W),dtype='float32')
    pts=[]
    guide=read_json(DATA/'guide.yc')
    print('lamp groups',len(guide['lights']))
    for ll in guide['lights'].values():
        for p in ll:
            x,z,h,k=p[:4]
            pts.append([round((x-OX)/2.-.5),round((z-OZ)/2.-.5),int(k)])
    pts=np.array(pts,dtype=int)
    for a in range(2):
        compact=np.zeros_like(lamps)
        for x,z,k in pts:
            if (k==0) != (a==0) or x<0 or z<0 or x>=W or z>=H:continue
            compact[z,x]=max(compact[z,x],1. if not k else .711 if k>=3 else .5)
        sig=3.194 if a==0 else 1.481
        lamps+=gaussian_filter(compact,sigma=sig,mode='constant')*(sig*sig*6.28318)
    return (np.clip(lamps,0.,1.)*245).astype('uint8')
def main():
    st=time.time()
    world=worlddata()
    m=height(world)
    print('heights',int(m.max()),m.shape,round(time.time()-st,1))
    out=np.empty((H,W,3),np.uint8)
    out[:,:,0]=gaussian_filter(march(m),sigma=.43,mode='constant')
    density=np.clip(m.astype('float32')/23.,0.,1.)*254.
    ao=gaussian_filter(density,sigma=4.4)*.47
    ao+=gaussian_filter(density,sigma=1.08)*.53
    out[:,:,1]=ao.astype('uint8')
    del ao,density,m
    print('occlusion',round(time.time()-st,1))
    out[:,:,2]=emit()
    file=GAME/'assets'/'city_light.png'
    Image.fromarray(out).save(file,compress_level=5)
    print('masks',round(time.time()-st,1),round(file.stat().st_size/1e6,2),'MB')
    base_plain(world,out)

def base_plain(w,field):
    """4 m aerial diffuse far layer. Painted solely from project features.
    The static light mask adds soft treelines, silhouettes and evening lamps.
    Premultiplied alpha is avoided. Pixels past the project bounds fade away.
    """
    stamp=[(LIMIT.buffer(156),1)]
    for r in w['land']:
        t=r['class']
        k=2 if t in ('park','forest','grass','garden','meadow') else 3 if t in ('farmland','greenfield') else 4 if t in ('pitch','track') else 5 if t in ('industrial','construction') else 6 if t in ('school','hospital','commercial','retail') else 7
        stamp.append((r['g'],k))
    stamp+= [(SQUARE,6),(PARK,2),(w['water'],8),(w['surface']['bed'],9),(w['surface']['asphalt'],10),(w['surface']['foot'],11)]
    for b in w['buildings']:
        stamp.append((b['g'],12 if b['roof'] else 13))
    a=features.rasterize(stamp,out_shape=(H//2,W//2),transform=Affine(4,0,OX,0,4,OZ),fill=0,dtype='uint8')
    colours=['768556','778559','647e4b','a4ac67','9c7456','ada69b','b4ab9f','87936a','5b807f','b4b0a4','69665d','b8b19a','9b6554','a9a59c']
    table=np.asarray([[int(c[i:i+2],16) for i in (0,2,4)] for c in colours],dtype='float32')
    m=table[a]
    # The file stores a locally shaded diffuse colour and a lamp channel.
    # Only tree and roof shadowing affect the former.
    f=field.reshape(H//2,2,W//2,2,3).mean(axis=(1,3),dtype='f4')
    occlusion=1.-.3*np.minimum(1.,f[:,:,0]/9.)-.22*f[:,:,1]/255.
    m*=occlusion[:,:,None]
    dst=np.zeros((m.shape[0],m.shape[1],4),dtype=np.uint8)
    dst[:,:,:3]=np.clip(m,.0,255.).astype('uint8')
    dst[:,:,3]=np.clip(f[:,:,2]+2,2.,255.).astype('uint8')
    file=GAME/'assets'/'horizon.png'
    Image.fromarray(dst).save(file,compress_level=6)
    print('far terrain',file.name,file.stat().st_size)
if __name__=='__main__':
    if '--far' in sys.argv:base_plain(worlddata(),np.asarray(Image.open(GAME/'assets/city_light.png')))
    else:main()

