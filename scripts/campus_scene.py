"""Yongcheng No. 1 Senior High, public elevations.
Based on the aerial at 36483996 and the land parcel. The axial gate, bridge,
main gable, corridors and planters are estimates in the common metro grid."""
from streetfront import *
from avenue_plan import SCHOOL,D
CREAM='ecebe5'
RUST='a6473b'
PANEL='b44a39'
SAND='c6b5a2'
SILVER='caced0'
DARK='34383a'
IRON='4d5050'
def main_hall(o,h):
    # Raised white tiled front gable. Individual painted characters stand
    # clear of the roof edge on a pair of steel supports.
    w=34.2
    z=6.32
    for side in [-1,1]:
        o.block(side*15.13,h*.5,z+.28,1.48,h+.71,.99,'ded9cf')
        for k in range(5):
            o.block(side*15.13,(k+.5)*h/5,z+.809,1.10,2.79,.114,'506b73',GLASS)
        o.block(side*15.14,h+.61,z+.34,1.97,.71,1.45,CREAM)
        o.block(side*8.5,h+.77,z,17.15,1.71,.88,CREAM)
        pts=(o.at(0,h+6.44,z+.51),o.at(side*w*.5,h+1.56,z+.51),o.at(0,h+1.56,z+.51))
        o.m.tri(*pts,(o.d[0],0.,o.d[1]),'e1e0dc')
        o.beam((0,h+6.54,z+.51),(side*w*.5,h+1.64,z+.51),.168,'9faaa9',STEEL,n=6)
        o.beam((0,h+6.72,z+.45),(side*w*.5,h+1.85,z+.45),.102,'eee9dd',STEEL,n=6)
        o.beam((0,h+6.35,z+.45),(side*w*.5,h+1.48,z+.45),.083,'777a7c',STEEL,n=6)
    for i,char in enumerate('永城市第一高级中学'):
        xx=(i-4)*3.36
        yy=h+6.817-abs(xx)*.285+1.19
        for dx in (-1,1):o.beam((xx+dx*1.344,yy-1.69,z+.408),(xx+dx*1.344,yy+1.243,z+.408),.042,'403c36',STEEL,o.f,5)
        for dy in (-1.22,0,1.22):o.beam((xx-1.34,yy+dy,z+.408),(xx+1.34,yy+dy,z+.408),.042,'403c36',STEEL,o.f,5)
        words(o,char,xx,yy,z+.557,2.712,2.767,'cb2425',.95,1)
    for side,s in [(-1,'创中华名校'),(1,'育民族精英')]:
        words(o,s,side*6.17,h+2.695,z+.628,9.86,1.42,'362f2c',.06,1)
    for xx in (-.88,.88):o.block(xx,h+5.456,z+.63,.086,2.39,.054,'837e72',STEEL)
    o.block(0,h+5.55,z+.59,1.65,2.01,.13,'707577',GLASS)
    o.m.sphere(o.at(0,h+6.723,z+.64),.54,.49,.5,'c4c5c4',STEEL)
    o.block(0,h+1.168,z+.82,34.14,.264,1.21,'b5b9b7')
    # Square, pale tiled entrance columns and a projecting lintel.
    entrance(o,0,z,10.76,.171,False)
    for xx in (-6.37,-3.925,3.925,6.37):
        o.block(xx,2.374,z+2.75,.754,4.372,.759,'e0dcd3')
        o.block(xx,.51,z+2.75,.938,.906,.94,'86756c')
        o.coll_box(xx,z+2.75,.753,.753,4.51)
    o.block(0,4.594,z+1.475,15.38,.658,4.28,'c2c6c1')
    o.block(0,4.381,z+3.624,15.33,.139,.16,'877365',STEEL)
    o.block(0,4.163,z+2.18,14.11,.063,.205,'fff0ce',LIT,b=o.f)
    o.light(0,3.86,z+2.71,1)
    for i in range(3):
        o.step(0,z+5.47-i*.39,15.72-i*.456,.39,.17+i*.071,c='c3bcb0')
    for i in (-1,1):o.block(i*24.44,h+.336,0,9.29,.673,10.13,'e1d6c6')
def education_wing(bake,b):
    style=b['facade2']
    dorm=style=='dorm'
    main=style=='assembly'
    preschool=style=='preschool'
    clinic=style=='clinic'
    front=style=='frontoffice'
    g=sh.orient_polygons(b['g'])
    h=b['h'];N=int(b['floors'])
    floor=h/N
    c=g.centroid.coords[0]
    cell=bake.cell(c,0)
    seed=stable_seed(b['id'])%171
    outside,trim,accent=RUST,CREAM,'8e4130'
    if style=='civic':outside,trim,accent='c9c0ad','efeee5','797063'
    if clinic:outside,trim,accent='e2dfd4','fcf8eb','4a8383'
    if front:outside,trim,accent='e4decf','f4f1e9','834034'
    if preschool:outside,trim,accent='f0dbb0','efeae2','5a9d99'
    if style=='academy':
        outside,trim,accent={'永城市第六小学':('c46946','f3e3cd','994c37'),'永城市第三高级中学':('a95143','dfded4','803e30'),
        '永城市第七小学':('cc9b68','f4e5cd','b55a39'),'七小教育集团建设路校区':('b75841','e6e2d8','9d3d31'),
        '永城市实验中学分校':('ba7769','eed5c4','875947'),'永城市第二小学':('d0b38a','eee2c8','884335'),
        '永城市第三初级中学':('ad5638','d9d4c9','923d2b'),'永城市第五小学':('c67f52','f0e4cd','775246'),
        '永城职业学院':('b77056','e6dbcd','814b40'),'永城市第十三小学':('da8355','f4ead6','a45738'),
        '永城市第一小学':('c17e51','efe8d5','984835'),'永城市第十小学':('e3c68e','eeeeea','bf583d'),
        '永城市第三小学':('b76144','efe1c9','7e4537'),'永城市第五初级中学':('b95c40','eee6da','8d3c2c'),
        '小龙人中学':('c58f65','e7e0cd','875344'),'永城市外国语学校':('cc7a5c','e8dec7','963a2c'),
        '永城市第四初级中学':('b76f50','f2e8db','6a5d59'),'永城市第十七小学':('af6050','d8cbbb','8b372b')}.get(b['name'],('c78763','e9dfce','974c39'))
    cell[1].poly(g,h,'9d9a8c',(4.,0.),3.)
    roof=g.representative_point();radius=min(roof.distance(g.boundary),5.7)
    if radius>1.44 and not front:
        k=Place(bake,roof.coords[0],D,0)
        k.block(0,h+1.1,0,radius*1.38,2.28,radius,trim)
        k.block(0,h+2.312,0,radius*1.38+.33,.252,radius+.29,'a5a5a1')
    longest=max(math.dist(a,z) for a,z in zip(g.exterior.coords,g.exterior.coords[1:]))
    for ring in (g.exterior,*g.interiors):
        pts=ring.coords[:]
        for u,v in zip(pts,pts[1:]):
            length=math.dist(u,v)
            if length<.012:continue
            n=left(twod(u,v))
            mid=mix(u,v,.5)
            o=Place(bake,mid,n,0)
            major=length>min(13.57,longest*.83) and length>6.6
            facade=(main or dorm) and (abs(n[1])>.68) or (clinic and major)
            # Long elevations have dark continuous reveals, actual storey
            # projections, tiled stair cores and set-back panes on each floor.
            if length<3.42:
                o.m.face(mid,n,length,-.26,h+.26,outside)
                continue
            count=max(1,round(length/(2.92 if major else 3.54)))
            if not major or (style=='academy' and n[1]<-.68):
                cell[2].face(mid,n,length,-.3,h+.3,outside,(5.,seed),quad_uv(count,-N-.08,0,N))
                o.block(0,h+.12,0,length,.26,.34,trim,b=o.f)
                for k in range(1,N):o.block(0,k*floor,.04,length,.235,.203,trim,b=o.f)
                continue
            o.m.face(mid,n,length,-.235,h+.235,outside,BRICK if not clinic and not preschool else (0.,0.))
            # An actual row of glass with returns, sills and two-part aluminium
            # frames. Reflections vary by orientation and floor, not a billboard.
            span0=length/count
            for k in range(N):
                y=k*floor
                center=y+floor*.545
                if facade or main:
                    o.m.face(o.pt(0,.047),n,length-.42,y+floor*.201,floor*.674,'2c3b3e')
                    o.block(0,y+.128,.092,length+.07,.354,.267,trim)
                    o.block(0,y+floor*.851,.057,length,.164,.226,trim,b=o.f)
                else:
                    o.block(0,y+.014,.081,length+.094,.23,.282,trim)
                height=floor*(.567 if dorm or not facade else .603)
                width=span0*(.756 if dorm else (.855 if facade else .658))
                for j in range(count):
                    x=(j+.5)*span0-length*.5
                    tone=('3b5059','485a60','546466','31444a')[(k*5+j*3+seed)%4]
                    if (k*13+j+seed)%11==0 and not front:
                        tone='a69771'
                        tag=(3.,.69)
                    else:tag=GLASS
                    o.m.face(o.pt(x,.093),n,width,center-height/2,height,tone,tag)
                    bar='d1d3cc' if not facade else '878d8b'
                    o.f.face(o.pt(x,.122),n,.063,center-height/2,height,bar,STEEL)
                    o.f.face(o.pt(x,.124),n,width,center+.265*height,.052,bar,STEEL)
                    if main or dorm or clinic:
                        o.f.face(o.pt(x+width*.47,.127),n,.057,center-height/2,height,bar,STEEL)
                        o.f.face(o.pt(x-width*.47,.127),n,.057,center-height/2,height,bar,STEEL)
                        if k>0 and (j*13+k+seed)%4==0 and not main:o.prop('aircon',x+width*.17,.38,center-height*.61,.84,rank=3)
                    if preschool:
                        col=['eda235','67a997','ce7252','799eca'][j%4]
                        o.block(x,center-height*.618,.141,width+.17,.39,.252,col,b=o.f)
                    if dorm and (j+seed)%3==1:
                        o.block(x,center-height*.485,.213,width+.327,.139,.438,'ede4d8',b=o.f)
            o.block(0,h-.127,.21,length+.47,.38,.697,trim)
            o.block(0,h+.202,.029,length+.16,.398,.233,accent)
            o.block(0,h+.445,.074,length+.4,.138,.444,trim,b=o.f)
            for x in [-length*.5+.23,length*.5-.23]:o.block(x,h*.496,.104,.512,h+.21,.374,trim)
            if main and n[1]>.72:
                main_hall(Place(bake,c,D,0),h)
                for s in [-1,1]:
                    for j in [1,2,3]:
                        x=s*(16.65+j*3.756)
                        o.block(x,h*.493,.224,.58,h+.42,.413,CREAM)
                    o.block(s*23.69,h+.954,-.154,14.21,1.48,.385,CREAM)
                    words(o,'厚 德  博 学' if s<0 else '笃 行  致 远',s*23.69,h+.97,.139,12.,1.04,'b62d25',.61,1)
            elif length>16. and (n[1]>.55 or (clinic and n[0]<-.69)):
                x=-length*.13 if not dorm else -length*.21
                o.block(x,h*.516,.242,3.53,h+1.37,.723,trim)
                for k in range(1,N):
                    o.block(x,k*floor+1.48,.653,1.876,2.,.108,GLAZE,GLASS,b=o.f)
                    o.block(x,k*floor+1.49,.731,.156,2.08,.089,'c1c4bc',STEEL,b=o.f)
                entrance(o,x,.65,3.37,.0)
                if dorm:
                    for j,ch in enumerate('风华楼'):
                        words(o,ch,x+1.226,h-1.44-j*1.326,.776,.937,1.112,'9c362b',.25,1)
                elif clinic and length>24.:
                    panel(o,b['name'],0,h+.92,.398,min(16.,length-.31),1.93,'eeede7','b32223')
            if dorm and length>15. and n[1]>.652:
                for j in range(max(1,int(length/4.8))):
                    x=-length/2+2.26+j*4.73
                    o.prop('roof_tank',x,-2.25,h+.026,.914,rank=2)
                    for dx in [-.6,.6]:o.beam((x+dx,h+.095,-1.543),(x+dx,h+.94,-2.31),.06,'a7abab',STEEL,o.f)
                    o.beam((x-.84,h+.971,-2.32),(x+.84,h+.971,-2.32),.203,'b8b6ad',STEEL,o.f,n=8)
    if front:
        o=Place(bake,c,D,0)
        solid_roof(o,h,0,max(5.94,longest+.43),6.31,'855b4e',1.36)
def ribbon(o,pts,depth,color,metal=STEEL):
    # Extrude the cross section of a bent beam; generate a soffit, fascia
    # and returns, avoiding floating wires or 2D strokes in silhouette.
    for a,b in zip(pts,pts[1:]):
        x,y,z,h=a;X,Y,Z,H=b
        A=o.at(x,y-h*.5,z-depth*.5);B=o.at(X,Y-H*.5,Z-depth*.5)
        C=o.at(X,Y+H*.5,Z-depth*.5);E=o.at(x,y+h*.5,z-depth*.5)
        F=o.at(x,y-h*.5,z+depth*.5);G=o.at(X,Y-H*.5,Z+depth*.5)
        I=o.at(X,Y+H*.5,Z+depth*.5);J=o.at(x,y+h*.5,z+depth*.5)
        n=(o.d[0],0.,o.d[1])
        for q,d in [((A,B,C,E),scale(n,-1.)),((F,G,I,J),n),((A,B,G,F),DOWN),((E,C,I,J),UP)]:
            o.m.quad(*q,d,color,metal)
    for x,y,z,h in [pts[0],pts[-1]]:
        o.block(x,y,z,.076,h,depth+.01,color,metal)
def gateway(o):
    # Broad profile and red paired, swept supports from the public approach.
    span0=17.68
    def crown(u):return 10.784-(u/18.55)**2*1.584
    def v(t):return -span0+span0*t/16
    ribbon(o,[(v(i),crown(v(i)),0.,1.39) for i in range(33)],3.36,'c7ccce')
    for y,depth,width,col in [(.757,3.91,.191,'909598'),(-.735,3.64,.131,'656b6e'),(-.81,3.718,.055,'e1d7b2')]:
        ribbon(o,[(v(i),crown(v(i))+y,.04,width) for i in range(33)],depth,col,LIT if width<.1 else STEEL)
    for j in range(14):
        x=-16.74+j*2.56
        o.block(x,crown(x),1.696,.029,1.27,.045,'8f9596',STEEL,b=o.f)
    for j,ch in enumerate('永城市第一高级中学'):
        x=(j-4)*2.405
        words(o,ch,x,crown(x),1.763,1.29,1.206,'9b2722',1.,1)
    for side in (-1,1):
        for d in [-1.065,1.065]:
            s=side
            # Parabolic supports are thickest just above the plinth.
            for i in range(13):
                def support(t):return (s*(13.72-4.05*t+5.03*t*t),.41+9.37*t,d)
                a=i/13;b=(i+1)/13
                o.beam(support(a),support(b),.816-.392*a,'a94538',STEEL,o.m,10,.816-.392*b)
            o.beam((s*14.15,.78,d),(s*17.37,8.984,d),.326,'91362b',STEEL,o.m,8,.196)
        o.block(13.68*s,.674,0.,2.84,1.173,4.323,'9a7666')
        o.block(13.68*s,1.322,0.,3.04,.176,4.523,'c5b9ac')
        o.coll_box(13.68*s,0.,2.86,4.31,9.86)
        o.coll_box(12.281*s,0.,1.8,3.35,6.68,'camera')
        wing=[(s*(15.07+14.37*t/17),8.01-4.87*(t/17)**.721,.0,1.02-.4*t/17) for t in range(18)]
        ribbon(o,wing,2.91,'ced1cd')
        ribbon(o,[(x,y+h*.5+.08,z,.137) for x,y,z,h in wing],3.16,'898d90')
        o.block(22.826*s,1.837,-.018,9.47,3.472,3.911,'c1bbb0')
        o.block(22.826*s,3.723,0.,9.82,.357,4.26,'9a9895')
        o.block(22.826*s,1.955,1.973,8.413,1.833,.146,GLAZE,GLASS)
        for j in range(5):o.block(22.826*s+(j-2)*1.67,1.971,2.069,.073,1.874,.057,SILVER,STEEL,b=o.f)
        o.coll_box(22.826*s,0.,9.38,3.92,3.81)
        o.block(17.59*s,2.446,0.,.856,4.631,3.212,'9b382d')
        o.block(27.79*s,1.822,0.,.992,3.631,3.421,'ac4337')
        o.coll_box(17.59*s,0,.85,3.216,4.831)
        o.block(34.15*s,1.036,.557,11.803,1.786,1.172,'925046')
        o.block(34.15*s,1.96,.557,11.992,.12,1.296,'c4b49e')
        words(o,'永城市第一高级中学' if s==-1 else '厚 德   博 学   笃 行   致 远',s*34.15,1.1,1.198,10.89,.956,'f4dba8',.82,1)
        o.coll_box(34.15*s,.557,11.8,1.174,2.017)
        o.light(16*s,3.81,1.09,1)
        handrail(o,70.*s,-.17,59.3,2.16,.08,'a69082')
        shutter(o,8.323*s,1.337,6.59,True)
        for j in range(4):
            xx=(4.6+j*1.775)*s
            o.prop('bollard',xx,4.575,.174,.811)
            o.bake.coll(o.pt(xx,4.575),.117,.935)
    for xx in (-9.77,0,9.77):o.light(xx,crown(xx)-1.13,.452,1)
    # Both sides of the passage are physical. The central opening stays clear.
    o.bake.meta['campus_gate'].append([*pt(o.p),*pt(o.d,6),10.97,1.921,8.577])
def campus(bake,w):
    o=Place(bake,SCHOOL,D,0)
    gateway(o)
    # The ditch is visible and remains impassable outside the bridge.
    paving(o,0,19.36,70.97,35.91,'b8b3a9')
    paving(o,0,65.5,63.6,25.46,'bbb7af')
    pedbridge(o,0,41.54,37.56,23.8)
    for s in [-1,1]:
        for k in range(3):
            x=(12.17+k*.62)*s
            o.slab(x,.178,19.09,.284,32.45,'8e8678',4)
            o.slab(x,.178,66.77,.284,20.81,'8e8678',4)
        for j in range(3):
            x=(28+j*5.371)*s
            if s<0 and j>0:continue
            plant(o,x,26.06,.91,.148)
        garden(o,s*23.14,15.891,3.27,18.84,3,'80915a',flowers=True)
        garden(o,s*30.56,-29.651,22.34,49.38,4,'7b965c')
        for j in range(6):
            z=-6.44-8.83*j
            plant(o,14.52*s,z,.958 if j%2 else 1.071,.145)
            if j%2==0:
                o.prop('lamp',11.98*s,z-2.,.153,.729,rank=6)
                o.bake.coll(o.pt(11.98*s,z-2.),.102,5.71)
                o.light(11.21*s,5.28,z-2.,0)
        for j in range(6):
            x=(48+j*11.17)*s
            plant(o,x,22.9,.903,-.04,'poplar')
            plant(o,x,57.3,.913,-.04,'willow')
        garden(o,10.95*s,-32.28,2.455,20.268,0,'86a04b',flowers=True)
    paving(o,0,-28.91,40.,63.07,'c0b9ac')
    for x in (-12.44,-8.38,8.38,12.44):o.slab(x,.172,-28.32,.445,56.25,'7d7b71',4)
    flags(o,0,-34.87)
    for r,level,col in [(6.36,.178,'988c80'),(5.82,.189,'d7c8ac'),(5.153,.201,'a98b73')]:
        o.base[1].poly(Point(o.pt(0,-32.59)).buffer(r,quad_segs=24),level,col,(1.,0.),2.8)
    for j in range(29):
        t=j*TAU/29
        x,z=4.76*sin(t),-32.59+4.76*cos(t)
        o.prop('shrub',x,z,.2,.637)
        if j%2:o.prop('flowers',x,z+.25,.341,.84,rank=3)
    # The east frontage is independently visible from Mangdang Road.
    k=Place(bake,(3472.47,-1686.42),(.9859,.1672),0)
    k.block(0,1.49,0.,24.63,2.752,1.37,'985748')
    k.block(0,2.892,0.,25.03,.272,1.69,CREAM)
    words(k,'永城市第一高级中学',0,1.62,.73,20.84,1.683,'f5db99',.96,1)
    k.coll_box(0,0,24.6,1.33,3.01)
    for s in [-1,1]:handrail(k,s*46.5,.0,67.,1.89)
    garden(k,0,2.45,24.,2.74,0,'708549',.12,True)

