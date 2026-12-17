"""Blender entry point. All local vehicles are original geometric studies; no real plates."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import bpy,random
import yard as y
from traffic_bikes import bike
from traffic_cars import car
from traffic_shapes import *
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(173134)
def make_bikes():
    bicycle=bike('CityPedal',(.198,.448,.516),'cycle',extra='',tilt=-.034)
    small=bike('EbikeIvory',(.989,.828,.616),'lite',extra='cap',tilt=.032)
    teal=bike('EbikeMint',(.293,.658,.531),'lite',wind=((.094,.139,.196),(.419,.484,.531)),extra='rail',tilt=-.046)
    red=bike('EbikeCherry',(.579,.034,.046),'lite',extra='box',tilt=.043)
    blue=bike('ScooterNavy',(.043,.098,.184),extra='cap',tilt=-.031)
    pearl=bike('ScooterPearl',(.842,.924,.986),extra='box',tilt=.023)
    black=bike('ScooterOnyx',(.036,.041,.063),wind=((.201,.053,.036),(.854,.639,.456)),extra='rail',tilt=-.03)
    for sign in (-1,1):
        slots=[
            (-6.178,red),(-7.266,pearl),(-8.359,teal),(-9.552,small),(-10.623,blue),
            (-11.756,bicycle),(-12.884,pearl),(-14.993,black),(-16.104,small),(-17.349,blue)
        ] if sign==-1 else [
            (-2.274,pearl),(-3.452,blue),(-4.626,black),(-5.733,small),(-6.874,bicycle),
            (-9.157,teal),(-10.237,pearl),(-11.473,red),(-12.672,blue),(-13.879,pearl),
            (-15.193,teal),(-16.266,small),(-17.454,bicycle),(-18.618,red)]
        for i,(dy,key) in enumerate(slots):
            base=sign*90+(180 if (i+sign*2)%5 in (1,3) else 0)
            # Leave the drain grates, lamp plinths, kiosk and poster glass clear.
            y.put(key,sign*(16.162+rng.uniform(-.17,.205)),dy+rng.uniform(-.044,.044),.001,rng.uniform(.947,1.027),base+sign*rng.uniform(-12.1,8.53))
        # Additional scattered pairs across the street, clear of the crosswalk mouth.
        for i in range(5):
            key=rng.choice((teal,red,blue,pearl,small,bicycle,black))
            y.put(key,sign*(25.421+i*1.209),-84.746+rng.uniform(-.21,.18),.058,rng.uniform(.951,1.014),rng.uniform(-7.,8.)+180*(i%3==1))
def make_cars():
    pearl=car('SedanCeramic',(.964,.956,.924),False,True)
    navy=car('SedanStorm',(.037,.086,.156),False,False)
    suv=car('CrossPearl',(.911,.946,.977),True,False)
    grey=car('CrossGraphite',(.174,.194,.208),True,True)
    # Nearest edge of the western/eastern tree pits is about |x|=14.9 m.
    # At most 4.87 m long, all vehicles remain within |x|=14.65 m.
    for s in (-1,1):
        bays=[(0,suv),(1,pearl),(2,navy),(5,pearl),(7,grey),(9,suv),(10,pearl),(11,navy)] if s==-1 else [
            (1,pearl),(2,suv),(3,pearl),(4,grey),(6,pearl),(7,suv),(8,pearl),(11,navy)]
        for n,model in bays:
            y.put(model,s*(12.017+rng.uniform(-.134,.065)),10.282+2.985*n+rng.uniform(-.109,.117),-.0049,1.,s*90+rng.uniform(-3.,3.))
        for n in range(13):
            box('Paint',s*12.023,8.802+2.985*n,.001,4.978,.075,.006,rng.uniform(.61,.84))
        box('Paint',s*14.524,26.714,.001,.077,35.827,.006,.753)
        for n in range(12):
            for side in (-1,1):
                box(K,s*13.845,10.282+2.985*n+side*.715,.052,.169,.477,.114,.84)
                box(P,s*13.845,10.282+2.985*n+side*.715,.113,.13,.196,.009,AMBER)
    y.flush('SM_YC_CourtBays',True)
    # The southern lanes travel east, the northern lanes west. Keep the bridge exit free.
    for s in (-1,1):
        for x0,m in [(26.48,suv),(34.04,pearl),(40.2,navy),(54.127,grey),(69.2,pearl),(76.119,suv),(81.919,grey)]:
            y.put(m,s*x0,-55.313+rng.uniform(-.15,.15),-.002,1.,90+rng.uniform(-1.53,1.53))
        for x0,m in [(28.14,grey),(45.731,pearl),(52.0,navy),(60.11,suv),(72.9,pearl)]:
            y.put(m,s*x0,-80.242+rng.uniform(-.135,.135),-.002,1.,-90+rng.uniform(-1.92,1.92))
if __name__=='__main__':
    make_bikes()
    make_cars()
    y.manifest('traffic')
