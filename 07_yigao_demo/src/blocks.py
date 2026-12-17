"""The distant apartment clusters in the gate view. Individual openings and ledges, recessed stairwells."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from yard import *
bpy.ops.wm.read_factory_settings(use_empty=True)
mat('Limestone',[.402,.367,.321],.83)
mat('Honey',[.395,.274,.185],.74)
mat('Flint',[.167,.158,.158],.77)
mat('DarkSandstone',[.254,.206,.164],.75)
mat('Stucco',[.521,.493,.438],.82)
mat('Slate',[.145,.133,.113],.66)
mat('Curtain',[.231,.238,.242],.51,.26)
mat('Tint',[.072,.105,.143],.29,.41)
mat('NightGlass',[.022,.035,.052],.196,.37)
mat('Rail',[.193,.219,.22],.42,.64)
def block(name,stories,wall,cornice,alt,wings=False):
    h=3.012*stories
    box(alt,0,0,h*.5,36.4,12.53,h,.806)
    for side in [-1,1]:
        for k in [-1,1]:
            x=side*14.934
            box(wall,x,k*6.397,h*.5,6.626,1.51,h,.873)
            box(cornice,x,k*6.78,h+.897,6.866,1.102,1.785,.732)
            box('Stucco',x,k*6.838,h+1.814,7.06,1.214,.129)
            box(wall,side*3.791,k*6.3,h*.5,3.511,1.274,h,.939)
            box(cornice,side*3.791,k*6.49,h+.318,3.92,1.234,.72,.846)
            for dx in (-1,1):
                box(alt,x+dx*3.21,k*7.19,h*.496,.336,.287,h*.99)
                box(alt,side*3.79+dx*1.68,k*6.982,h*.5,.232,.173,h)
        box(cornice,side*16.37,0,h+.735,3.216,13.216,1.543,.866)
        box('Slate',side*14.671,0,h+1.45,4.027,6.15,2.861)
        box(alt,side*14.571,0,h+2.984,4.443,6.67,.216)
        box(cornice,side*18.266,.672,h*.5,.179,3.941,h,.83)
    box(cornice,0,.795,h+1.672,8.126,7.668,3.293,.881)
    box('Stucco',0,.839,h+3.457,8.554,8.003,.327)
    box('Slate',0,.844,h+3.743,5.278,6.446,.453)
    for x in (-11.47,-6.01,6.171,11.221):
        pier('Rail',x,1.69,h,h+3.98,.055,5)
        box('Slate',x,1.24,h+.398,1.21,1.982,.793)
    for j in range(stories):
        z=j*3.012+1.604
        for k in (-1,1):
            if j in (0,1,stories-2,stories-1) or (wings and j%6==0):
                box(cornice,0,k*6.891,z-1.26,36.908,1.117,.379,.899)
            for s in (-1,1):
                for i,(x,width,depth) in enumerate([(1.081,.973,6.385),(3.806,2.707,7.048),(7.383,2.315,6.378),(10.552,1.689,6.398),(13.304,2.548,7.225),(16.403,2.376,7.225)]):
                    x*=s;y=k*depth
                    t=rng.uniform(.571,.954)
                    glass=rng.choices(['NightGlass','Tint','Curtain','GlassGrey'],[.46,.381,.117,.042])[0]
                    bay=i in (1,4,5);ht=2.042 if bay else 1.752
                    box(glass,x,y,z,width,.187,ht,t)
                    box('Flint',x,y+k*.098,z,.069,.071,ht+.157,.97)
                    box('Rail',x,y+k*.114,z+(rng.choice([.491,.896]) if bay else .411),width,.057,.047)
                    if bay:
                        box('Stucco',x,y+k*.117,z-1.128,width+.229,.566,.234,.819)
                        if j%5!=0:box('Rail',x,y+k*.373,z-.637,width+.117,.064,.062)
                    elif i==3 and rng.random()<.57:
                        box('Stucco',x,y+k*.137,z-1.149,.848,.639,.493,.814)
                        box('Rail',x,y+k*.468,z-1.137,.763,.021,.324)
            for y in (-3.74,4.751):
                box('NightGlass',k*18.229,y,z,.131,1.719,1.66,.887)
                box('Rail',k*18.312,y,z,.088,.073,1.684)
                box(alt,k*18.341,y,z-.924,.429,1.89,.176)
    flush(name,True,place=False)
block('SM_ResidencesA',17,'Limestone','Flint','Stucco')
block('SM_ResidencesB',16,'Honey','DarkSandstone','Limestone',True)
for s in [-1,1]:
    for j in range(6):
        x=s*(63.29+j*24.129)
        y=201.61-j*29.69 if s<0 else 217.34-j*28.17
        put('SM_ResidencesA' if s<0 else 'SM_ResidencesB',x,y,-.362,(.91,.939,1.05+rng.uniform(-.084,.106)),s*49.88)
    for j in range(3):
        put('SM_ResidencesB' if j%2==0 else 'SM_ResidencesA',s*(81.42+j*37.771),93.63-j*35.72,-.418,(.897,.973,rng.uniform(.851,1.061)),s*12.236)
for j in range(8):
    put('SM_ResidencesB' if j%3==0 else 'SM_ResidencesA',-146.131+j*42.73,-119.322-rng.uniform(0,18),-.021,(.987,1.,rng.uniform(.761,.986)),rng.uniform(-2.,2.))
for j in range(5):
    put('SM_ResidencesB',-101.92+j*48.87,-175.,-.021,(1.16,1.06,1.245),-1.254)
for s in [-1,1]:
    x=s*49.765
    for q in range(2):
        y=12.436+32.047*q
        box('Wall',x,y,7.107,28.4,25.938,14.327,.97)
        box('Band',x,y-12.994,7.09,28.62,.279,14.13,.864)
        for j in range(4):
            z=1.75+j*3.526
            box('Wall',x,y-13.256,z+1.356,28.917,.811,.657)
            for i in range(13):
                xx=x-12.638+i*2.13
                box('Glass',xx,y-13.156,z,1.814,.194,2.16,rng.uniform(.667,.966))
                box('Ivory',xx,y-13.282,z,.058,.074,2.181)
                box('Ivory',xx,y-13.282,z+.478,1.82,.074,.066)
            for i in range(12):
                yy=y-11.668+i*2.13
                box('Glass',x-s*14.235,yy,z,.148,1.626,2.03,rng.uniform(.675,.98))
                box('Ivory',x-s*14.333,yy,z,.125,.062,2.051)
        for u in range(6):
            xx=x-10+4*u
            box('Glass',xx,y-5.6,14.972,2.943,1.983,.132,.79,rx=.689)
            tube('Ivory',(xx-1.5,y-4.9,15.687),(xx+1.5,y-4.9,15.687),.227,12)
    for i in range(53):
        x=s*(22+i*2.339)
        box('RedStone',x,-1.283,1.376,.471,.55,2.762,.857)
        box('Plaster',x,-1.283,2.881,.546,.609,.252)
        box('Brick',x+s*1.168,-1.283,1.012,2.343,.387,2.034,.886)
        box('Ivory',x+s*1.168,-1.283,2.107,2.34,.412,.137)
flush('SM_CampusWings',True)
manifest('city')

