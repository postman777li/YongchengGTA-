from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from yard import *
bpy.ops.wm.read_factory_settings(use_empty=True)
def run():
    def profile(x):
        return 10.09-.0107*x*x-.0000033*x**4
    # A shallow concrete bow with a stainless drip, a recessed underside and end shoes.
    for j in range(112):
        x=-20.6+j*41.2/112;e=x+41.2/112
        for low,high,ya,yb,k in [(-1.027,0,-1.04,1.04,'Ivory'),(-.08,.028,-1.122,1.11,'Alu'),(-1.107,-1.02,-1.012,1.02,'Roof'),(-1.027,-.94,-1.065,1.055,'Steel')]:
            v=[(h,y,profile(h)+z) for z in [low,high] for h,y in [(x,ya),(e,ya),(e,yb),(x,yb)]]
            geo.add(v,cube_faces,k,rng.uniform(.928,1))
        if j%4==0:
            box('Worn',x,-1.045,profile(x)-.497,.014,.011,.918,.72)
        if j%10==3:
            box('Steel',x,-.19,profile(x)-1.15,.34,.42,.095,.95,ry=.022*x)
            box('Lamp',x,-.19,profile(x)-1.202,.27,.31,.022,.87,ry=.022*x)
    for side in (-1,1):
        def xr(z):return 10.8+.26*z+.059*z*z
        # three rising, tapered surfaces. The slit between the outer two is dark glazing.
        def frame(z):return [xr(z),xr(z)+1.32,xr(z)+2.08,22.41+.12*z]
        for j in range(17):
            za=j*.526;zb=za+.525
            def block(a,b,l,h,fa,fb,k,t):
                def row(z):
                    ra,rb=frame(z)[a],frame(z)[b]
                    x0=(ra+(rb-ra)*l)*side;x1=(ra+(rb-ra)*h)*side
                    return [(x0,fa,z),(x1,fa,z),(x1,fb,z),(x0,fb,z)]
                v=row(za)+row(zb)
                geo.add(v,cube_faces if side==1 else [q[::-1] for q in cube_faces],k,t)
            block(0,1,0,1,.512,4.85,'RedStone',rng.uniform(.814,.984))
            block(1,2,0,1,.976,4.75,'GlassDark' if j%4 else 'Steel',.97)
            block(2,3,0,1,.656,4.7,'RedStone',rng.uniform(.8,.963))
            for n in (0,1,2):
                block(n,n+1,.003,.012,.493,.68,'Alu' if n>0 else 'StoneEdge',.9)
            for q,f in ((0,.49),(2,.638)):
                xa=frame(za)[q];xb=frame(za)[q+1]
                box('StoneEdge',side*(xa+xb)*.5,f,za+.01,xb-xa,.026,.017,.56)
            if j%3==0:
                xa,xb=frame(za)[1:3]
                box('Steel',side*(xa+xb)*.5,.954,za+.01,xb-xa,.045,.055)
            if j<14:
                xl,xr0=frame(za)[2:4];xk,xj=frame(zb)[2:4]
                for c in range(1,12):
                    if xl+c*1.019<xr0:
                        xa=xl+c*1.019
                        tube('StoneEdge',(side*xa,.638,za),(side*min(xk+c*1.019,xj),.638,zb),.007,4,.64)
        box('RedStone',side*21.09,2.651,9.231,5.146,4.01,.59,.91)
        box('Alu',side*21.09,2.638,9.57,5.279,4.137,.132)
        box('RedStone',side*25.93,2.84,4.19,5.11,3.23,8.38,.84)
    flush('SM_Bow')
    # Retractable gates, individual interlaced slats and stainless runners.
    box('RedStone',0,.178,1.23,7.45,1.22,2.46,.76)
    box('DarkRed',0,-.462,1.07,7.17,.08,1.72,.8)
    box('Black',0,-.518,2.043,7.22,.085,.487)
    box('Ivory',0,.155,2.418,7.93,1.49,.119,.88)
    for s in [-1,1]:
        box('Ivory',s*3.91,.128,1.18,.485,1.37,2.36,.94)
        for j in range(5):box('Steel',s*3.91,-.573,.37+.393*j,.37,.024,.026)
        for i in range(18):
            x0=s*(4.19+.367*i)
            x1=x0+s*.367
            for yy in [.19,.46]:
                tube('Steel',(x0,yy,.12),(x0,yy,1.62),.024,6)
                tube('Alu',(x0,yy+.014,.173),(x1,yy+.014,1.322),.025,6)
                tube('Alu',(x1,yy-.013,.173),(x0,yy-.013,1.322),.025,6)
            box('Alu',x0,.333,1.602,.067,.34,.152)
            tube('Black',(x0,.156,.125),(x0,.28,.125),.104,10)
        for z in (.26,1.42,1.63):box('Alu',s*7.493,.332,z,6.612,.067,.047)
        for x in (4.21,10.75):
            box('Steel',s*x,.355,.887,.26,.55,1.745)
            box('Black',s*x,.055,1.339,.175,.07,.482)
            box('Retro',s*x,.014,1.48,.113,.04,.144)
    box('RedStone',0,-1.16,.216,7.989,1.317,.43,.59)
    box('Ivory',0,-1.17,.441,8.08,1.419,.092,.93)
    box('Ground',0,-1.17,.493,7.89,1.225,.036)
    box('Hedge',0,-1.16,.714,7.88,1.09,.412)
    # Displaced little booth on the west side.
    box('Band',-15.21,-3.23,1.5,3.43,3.238,3.0,.89)
    box('RedStone',-15.21,-3.23,.531,3.48,3.28,1.063,.81)
    for l in range(4):
        box('Glass',-16.43+.809*l,-4.884,1.926,.756,.047,1.384)
        box('Steel',-16.842+.809*l,-4.917,1.914,.049,.058,1.52)
        box('Glass',-13.46,-4.463+.763*l,1.926,.045,.72,1.384)
    box('Alu',-15.21,-3.21,3.11,3.935,3.812,.213,.95)
    box('White',-15.21,-3.21,3.255,3.731,3.684,.081)
    box('Steel',-15.21,-4.938,1.193,3.559,.25,.087)
    for side in [-1,1]:
        x=side*17.684
        for j in range(3):
            y=-6.41-5.02*j
            for v in (-2.231,2.226):pier('Steel',x,y+v,0,2.21,.049)
            box('Alu',x,y,1.729,.137,4.704,1.72)
            box('Blue',x-side*.081,y,1.728,.029,4.58,1.615,.72+.09*j)
            box('Band',x,y,2.713,.453,4.892,.236)
            for q in range(6):
                box('Paper',x-side*.109,y-1.882+.75*q,1.707,.019,.672,1.169,rng.uniform(.66,.99))
                for a in range(5):box('Ink',x-side*.128,y-1.882+.75*q,1.3+.165*a,.016,rng.uniform(.32,.6),.039,.6)
    flush('SM_GateDetail',True)
    letters('永城市第一高级中学','Gold',0,-.568,1.195,.786,1.123,.033,'ma')
    letters('立 德 树 人      笃 学 力 行','Screen',0,-.572,2.052,.243,1.018,.009,'hei')
    flush('SM_Nameplate',False)
    # Deck. Wide slabs, cooler repairs, a separate worn painted band course and curb.
    box('Board',0,-27,-.169,38.4,54,.308,.48)
    for j in range(14):
        for i in range(10):
            y=-1.919-3.834*j
            x=-17.238+3.831*i
            k='Paving' if rng.random()>.18 else 'Board'
            box(k,x,y,-.064+rng.uniform(-.001,.001),3.818,3.817,.127,rng.uniform(.774,1.0))
    for side in [-1,1]:
        for j in range(39):
            y=-.698-1.376*j
            box('Plaster',side*18.59,y,.071,1.136,1.362,.17,.91)
            box('StoneEdge',side*18.045,y,.095,.187,1.36,.203,.94)
        for j in range(3):
            y=-17.133-13.2*j
            box('Steel',side*17.788,y,.005,.316,.654,.016,.57)
            for m in range(9):box('Charcoal',side*17.788,y-.257+m*.062,.016,.262,.034,.01)
    box('Board',0,34.75,-.225,155,69.5,.44,.913)
    box('Ground',0,111,-.5,372,84,.95)
    box('Grass',0,179,-.115,493,87,.19)
    for s in [-1,1]:
        box('Grass',s*56,-9,-.421,75,28,.795)
        box('Grass',s*61.638,-45,-.328,84,12,.628)
        box('Roof',s*53.8,-49,-1.9,70,5,3.73)
        box('Water',s*71,-32.6,-2.014,105,22.9,.014)
        box('StoneEdge',s*61,-40,-1.629,84,1.24,3.22)
        box('StoneEdge',s*61,-22,-1.629,84,1.24,3.22)
        box('Plaster',s*18.998,-31.2,-1.704,.516,23.5,3.411)
    box('Road',0,-68,-.128,336,29,.253)
    box('Paving',0,-88,-.118,340,11,.35)
    box('Grass',0,-152,-.29,372,122,.5)
    flush('SM_BridgeDeck',True)
    for s in [-1,1]:
        for i in range(5):
            x=s*(4.27+2.243*i)
            for j in range(19):
                y=-3.673-j*2.639
                box('Paint',x,y,.0049,.061+rng.uniform(-.007,.012),2.638,.0048,rng.uniform(.58,.97))
        for i in range(21):
            x=s*(.697+i*.739)
            box('Paint',x,-53.102,.005,.42,1.957,.006,rng.uniform(.64,.88))
        for i in range(31):
            x=-150+10*i
            box('Paint',x,-68+s*5.15,.005,5.937,.153,.01,.81)
        box('Traffic',0,-68+s*.132,.005,309,.118,.011,.821)
    for j in range(12):
        box('Worn',0,3+4.06*j,.002,35.74,.019,.009,.38)
    for j in range(11):box('Worn',-17.5+3.502*j,27.84,.002,.022,55.6,.007,.48)
    flush('SM_BridgePaint',False)
    # Five-rail parapets and bevelled square posts.
    for s in (-1,1):
        x=s*18.676
        for j in range(16):
            y=-18.18-j*2.166
            box('Wall',x,y,.775,.219,.236,1.236,rng.uniform(.79,1))
            box('Ivory',x,y,1.419,.257,.277,.126,.935)
            box('Ivory',x,y,1.535,.188,.202,.119)
            box('Plaster',x,y,.365,.317,.331,.409)
            if j==15:break
            for z,d,h in ((.457,.152,.155),(1.186,.155,.144),(1.23,.181,.065)):
                box('Ivory',x,y-1.083,z,d,2.156,h,.91)
            for n in range(1,10):
                yy=y-.217*n
                box('Wall',x,yy,.791,.1,.089,.621,.97)
                box('Ivory',x,yy,.937,.127,.123,.189,.84)
        for j in range(7):
            y=-.03-j*2.56
            box('Band',s*18.472,y,.455,.42,2.555,.908)
            box('RedStone',s*18.472,y,1.379,.384,.526,2.731)
            box('White',s*18.472,y,2.806,.472,.667,.145)
            for m in range(15):pier('Charcoal',s*18.472,y-.17*m,.876,2.44,.025,6)
            box('Steel',s*18.472,y-1.27,2.268,.103,2.56,.068)
    flush('SM_Parapet',True,.009)
    for j in range(22):
        y=-3.02-j*2.243;x=rng.uniform(-.088,.077)
        tube8=rng.random()>.14
        box('Tire',x,y,.042,.381,.377,.071,.863,rng.uniform(-.26,.26))
        pier('Black',x,y,.062,.23,.155,12,1,.119)
        pier('Traffic' if tube8 else 'Signal',x,y,.226,.408,.119,12,.878,.081)
        pier('Black',x,y,.407,.498,.081,12,.913,.065)
        pier('Traffic' if tube8 else 'Signal',x,y,.495,.574,.065,12,.94,.048)
        pier('Black',x,y,.572,.693,.048,12,.952,.037)
    for s in (-1,1):
        for y in (-19.72,-47.46):
            x=s*17.554
            box('Plaster',x,y,.252,.601,.622,.516,.72)
            pier('White',x,y,.452,2.195,.182,16,.914,.157)
            pier('White',x,y,2.17,12.34,.128,12,.923,.068)
            for z in (2.021,2.17,12.282):pier('Alu',x,y,z,z+.106,.171 if z<4 else .094)
            line('White',[(x,y,11.85),(x-s*.351,y,12.375),(x-s*1.053,y,12.664),(x-s*1.978,y,12.718)],.05)
            orb('Ivory',x-s*2.,y,12.72,.544,.234,.108,u=14)
            orb('Lamp',x-s*2.,y,12.645,.386,.158,.068,u=12)
    flush('SM_StreetFurniture',True)
def school():
    # Courtyard block: open ground floor, three dark curtain-wall strips,
    # sheltered red upper storey, white fins and outer staircase wings.
    Y=56.2
    box('Wall',0,Y+9.18,9.594,70.2,16.814,19.23,.892)
    box('Brick',0,Y+1.119,17.879,66.4,1.31,3.227,.946)
    box('GlassDark',0,Y+.312,8.628,36.437,.325,16.995,.614)
    for s in (-1,1):
        box('Band',s*24.598,Y+.84,9.531,12.365,1.412,19.062,.919)
        box('Brick',s*29.106,Y-.121,9.488,3.43,.85,19.01,.82)
        box('Wall',s*33.316,Y+.215,9.161,5.917,1.044,18.32,.976)
        box('Glass',s*30.869,Y-.611,9.483,.614,.089,18.995,.81)
        for j in range(5):
            z=1.866+3.784*j
            for i in range(6):
                x=s*(19.34+i*1.347)
                box('GlassGrey',x,Y+.033,z,1.266,.158,2.193,.788+rng.random()*.211)
                for a in (-.481,0,.481):box('Ivory',x+a,Y-.062,z,.048,.109,2.211)
                box('Alu',x,Y-.071,z+.408,1.29,.088,.059)
            box('Ivory',s*23.643,Y-.232,z-1.546,13.994,.329,.521,.96)
            box('Wall',s*29.084,Y-.601,z-1.69,3.484,.148,.543,.935)
            box('GlassDark',s*33.99,Y-.359,z,2.752,.175,2.171)
            for i in range(8):box('White',s*(32.76+i*.355),Y-.45,z,.053,.131,2.309,.822)
    for j in range(8):
        x=(j-3.5)*4.49
        for i in range(4):
            z=1.854+3.698*i
            if i==0 and j in (2,3,4,5):
                box('Black',x,Y+.231,1.777,4.366,.257,3.528)
                box('Band',x-2.03,Y-.356,1.823,.442,.874,3.586)
                for q in range(4):box('Steel',x+(q-1.5)*.978,Y-.027,1.477,.056,.113,2.912)
                continue
            for p in range(5):
                xx=x+(p-2)*.854
                for q in range(3):
                    zz=z+(q-1)*1.061
                    opening=q==1 and rng.random()<.122
                    color=rng.choice(['GlassDark','Glass','GlassDark','GlassGrey']) if not opening else 'GlassGrey'
                    box(color,xx,Y-.087-(.147 if opening else 0),zz,.825,.069,1.013,rng.uniform(.658,.992),rx=-.28 if opening else 0)
                box('Steel',xx+.427,Y-.194,z,.03,.073,3.24)
            for zz in (z-1.61,z-.526,z+.531,z+1.632):
                box('Steel',x,Y-.205,zz,4.239,.098,.049,.86)
        for p in range(4):
            xx=x+(p-1.5)*.928
            box('GlassDark',xx,Y+.317,17.061,.882,.057,1.95)
            box('White',xx+.47,Y+.248,17.056,.049,.076,2.045)
            box('Alu',xx,Y+.24,17.448,.918,.087,.069)
    for i in range(9):
        x=(i-4)*4.49
        box('Wall',x,Y-.466,10.211,.27,.734,20.435)
        box('Steel',x,Y-.846,10.171,.044,.067,20.321,.854)
    for i in range(1,5):
        z=i*3.7
        box('Wall',0,Y-.122,z,36.72,.887,.476 if i<4 else .983,.997)
        box('Ivory',0,Y-.59,z+.224,36.81,.098,.066)
    box('Wall',0,Y,19.75,63.886,2.006,1.022)
    box('Plaster',0,Y+8.544,19.31,71.49,17.31,.418)
    for i in range(33):
        x=(i-16)*1.116
        box('Wall',x,Y-.025,19.147,.109,2.632,.376,.863)
    for s in (-1,1):
        v=[(0,Y-1.198,20.16),(17.846*s,Y-1.198,20.16),(0,Y-1.198,23.009)]
        plane('Wall',v if s>0 else v[::-1])
        tube('Alu',(0,Y-1.203,23.011),(s*17.955,Y-1.203,20.16),.123,6)
    for q in range(3):box('GlassDark',0,Y-1.23,20.886+q*.64,1.77,.108,.49)
    # Recessed portico and folded canopy, with a line of rooftop guards.
    box('Steel',0,Y-2.482,3.723,18.823,4.707,.195)
    for j in range(31):box('Ivory',-9.214+j*.615,Y-2.489,3.846,.041,4.72,.137)
    box('Alu',0,Y+2.248,20.211,69.39,.082,.061)
    for j in range(71):pier('Steel',j-35,Y+2.25,19.44,20.261,.029,5)
    for x in [-17.28,-12.88,12.88,17.28]:
        box('Band',x,Y-1.624,1.746,3.469,.194,2.176)
        box('Paper',x,Y-1.74,1.746,3.207,.075,1.987)
        box('Blue',x,Y-1.777,2.488,3.093,.063,.324)
    flush('SM_TeachingBlock',True)
    for i,glyph in enumerate('永城市第一高级中学'):
        x=(i-4)*3.615;z=24.083-abs(x)*.16
        letters(glyph,'Scarlet',x,Y-1.36,z,2.451,1,.081,'hei',tilt=.139*(1 if i>4 else (-1 if i<4 else 0)))
        for dx in [-.77,.77]:pier('Steel',x+dx,Y-1.11,z-1.631,z+1.049,.045,5)
    letters('创 中 华 名 校','Gold',-8.557,Y-1.257,20.561,.791,1.23,.044,'ma')
    letters('育 民 族 精 英','Gold',8.557,Y-1.257,20.561,.791,1.23,.044,'ma')
    for j,glyph in enumerate('永城市第一高级中学'):
        letters(glyph,'Gold',0,Y-.932,18.236-j*1.422,1.102,1,.053,'ma')
    flush('SM_Lettering',False)
    Y=28.44
    for i in range(4):box('Plaster',0,Y,.104+i*.195,6.3-i*.718,5.5-i*.698,.199,.826+.033*i)
    for x in (-1.28,0,1.28):
        box('Ivory',x,Y,1.093,.78,.78,.719)
        pier('Alu',x,Y,1.354,15.84 if x==0 else 14.65,.093,12,1,.047)
        orb('Gold',x,Y,15.869 if x==0 else 14.66,.114,.114,.115)
    F=[];M=[]
    for j in range(14):
        v=j/13
        for i in range(28):
            u=i/27
            F.append((-.072-u*3.14,Y+u*.989+sin(u*12+v*2.4)*u*.383,15.674-2.046*v-.48*u*u+.14*sin(u*7-v)*u))
            if i*j:
                a=j*28+i;M.extend([(a-29,a-1,a,a-28),(a-28,a,a-1,a-29)])
    geo.add(F,M,'Fabric',1,s=True)
    flush('SM_Court',True)
if __name__=='__main__':
    run();school();manifest('campus')

