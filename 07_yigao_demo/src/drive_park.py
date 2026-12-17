"""Pick parked vehicles on contiguous paved verges, using V3 directed lanes and the terrain raster.
Run from project root with the bundled tools/Python/python.exe -s -X utf8.
"""
from pathlib import Path
import math,random,functools,struct,gzip,json,collections
D=Path(__file__).resolve().parents[1]
W=D.parent/'04_game/world'
A=D/'work/art'
def table(n):return json.loads((W/(n+'.yc')).read_text('utf-8-sig'))
class Pavement:
    def __init__(self):
        self.f=(W/'terrain.yc').open('rb')
        self.f.seek(-8,2)
        n,magic=struct.unpack('<II',self.f.read(8))
        assert magic==0x59433031
        self.f.seek(-n-8,2)
        self.tiles=json.loads(self.f.read(n))
    @functools.lru_cache(maxsize=12)
    def page(self,i,j):
        k=f'{i},{j}'
        if k not in self.tiles:return b''
        offset,size,*_=self.tiles[k]
        self.f.seek(offset)
        return gzip.decompress(self.f.read(size))
    def __call__(self,x,z):
        ix,a=divmod(math.floor(x*2),512)
        iz,b=divmod(math.floor(z*2),512)
        data=self.page(ix,iz)
        return data[a+b*512] if data else 6
class Spacing:
    def __init__(self,w):self.data=collections.defaultdict(list);self.w=w
    def add(self,x,z):self.data[(math.floor(x/self.w),math.floor(z/self.w))].append((x,z))
    def distance(self,x,z,default):
        i=math.floor(x/self.w);j=math.floor(z/self.w)
        return min(((x-a)**2+(z-b)**2 for p in (i-1,i,i+1) for q in (j-1,j,j+1) for a,b in self.data.get((p,q),())),default=default**2)**.5
def generate():
    rng=random.Random(586002)
    g=table('guide')
    stops=Spacing(20);attractions=Spacing(245);important=Spacing(310)
    for x,z,*_ in g['signals']:stops.add(x,z)
    entrances=[item['spawn'] for item in g['places']]
    for item in g['places']:
        important.add(*item['spawn']);attractions.add(*item['spawn'])
    for item in table('addresses'):attractions.add(*item['p'])
    for item in g['event']:important.add(*item[1:3])
    del g
    terrain=Pavement()
    models=json.loads((A/'traffic.json').read_text('utf8'))['models']
    cars=[k for k in models if k.startswith(('SM_YC_Sedan','SM_YC_Cross'))]
    bikes=[k for k in models if k.startswith(('SM_YC_Ebike','SM_YC_Scooter','SM_YC_CityPedal'))]
    assert (len(cars),len(bikes))==(4,7)
    lines=table('life')['lines']
    output=[];occupied=Spacing(28)
    for kind,target in [(0,628),(1,218)]:
        candidates=[]
        for k,speed,length,pts,signals,variant in lines:
            # In the west district the baked cycle lanes are sparse. Include its
            # obstacle-clipped pavement tracks only where a street touches them.
            west_sidewalk=kind==1 and k==2 and pts[0][0]<0
            if (k!=kind and not west_sidewalk) or variant!=0:continue
            dist=0;next_s=rng.uniform(9.,22.)
            for (ax,az),(bx,bz) in zip(pts,pts[1:]):
                length=math.hypot(bx-ax,bz-az)
                if length<.03:continue
                dx,dz=(bx-ax)/length,(bz-az)/length
                while next_s<dist+length:
                    s=next_s-dist
                    next_s+=rng.uniform(11.,19.) if kind==0 else rng.uniform(8.,16.)
                    if s<2.6 or s>length-2.6:continue
                    x,z=ax+dx*s,az+dz*s
                    if math.hypot(x-3293.61,z+1559.91)<161. or math.hypot(x-3283.39,z+1490.62)<161.:continue
                    if stops.distance(x,z,30)<17.5 or math.hypot(x+355.6,z+1513.6)<215:continue
                    if any(abs(dist+s-v[0])<17. for v in signals):continue
                    if kind==0:
                        if terrain(x,z)!=1:continue
                        # Follow the outer side of each directed lane to the actual curb.
                        step=next((r for r in (1.,1.5,2.,2.5,3.,3.5,4.,4.5,5.,5.5) if terrain(x-dz*r,z+dx*r)!=1),None)
                        if not step:continue
                        if terrain(x-dz*step,z+dx*step)!=2:continue
                        shift=step-1.76
                        x-=dz*shift;z+=dx*shift
                        if not all(terrain(x+dx*t-dz*r,z+dz*t+dx*r)==1 for t in (-2.42,0.,2.42) for r in (-1.04,1.04)):continue
                        if not all(terrain(x+dx*t-dz*1.97,z+dz*t+dx*1.97)==2 for t in (-3.33,3.33)):continue
                        if terrain(x+dz*4.45,z-dx*4.45)!=1:continue
                    else:
                        if not all(terrain(x+dx*t-dz*r,z+dz*t+dx*r)==2 for t in (-.88,0.,.88) for r in (-.37,.37)):continue
                        if west_sidewalk and not any(terrain(x-dz*r,z+dx*r)==1 for r in (-2.5,2.5,-3.5,3.5)):continue
                    nearest=attractions.distance(x,z,300)
                    focus=important.distance(x,z,350)
                    if focus<5.:continue
                    weight=.62+5.6*math.exp(-nearest/79.)+9.*math.exp(-focus/94.)
                    priority=-math.log(max(1.e-8,rng.random()))/weight
                    candidates.append((priority,x,z,math.degrees(math.atan2(-dx,-dz))))
                dist+=length
        chosen=[]
        closest=[min(candidates,key=lambda p:(p[1]-a)**2+(p[2]-b)**2) for a,b in entrances]
        for _,x,z,yaw in closest+sorted(candidates):
            if occupied.distance(x,z,35)<(14.7 if kind==0 else 6.1):continue
            if kind==1 and chosen and occupied.distance(x,z,35)<8.:continue
            occupied.add(x,z)
            key=rng.choice(cars if kind==0 else bikes)
            theta=yaw+rng.uniform(-.86,.86)*(1. if kind==0 else 4.2)
            bottom=models[key]['center'][2]-.5*models[key]['size'][2]
            h=(.018 if kind==0 else .155)-bottom-.002
            chosen.append([key,round(x,3),round(-z,3),round(h,4),[1,1,1],round(theta,3)])
            if len(chosen)==target:break
        print('bikes' if kind else 'cars',len(chosen),'of',len(candidates),'west district',sum(v[1]<0 for v in chosen))
        assert len(chosen)==target
        output+=chosen
    terrain.f.close()
    route=A/'drivable.json'
    route.write_text(json.dumps(output,separators=(',',':')),'utf8')
    print(route,len(output),'closest school',min(math.hypot(x-3293.61,y-1559.91) for _,x,y,*_ in output))
if __name__=='__main__':generate()

