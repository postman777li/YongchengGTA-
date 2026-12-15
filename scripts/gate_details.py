"""Street-level entrance families. The direction faces the public footway.
The entrance, its side doors and the passing lane have separate colliders."""
from streetfront import *
import math
COURTS={'上海春天','金博大公馆','金桂园','凤凰国际花园','名门世家','育新苑','运和上郡','天润城','双湖湾','中央名邸','中央名邸三期','中央名邸六期','江南世家','书苑名家','豫锦苑','绿城西子'}
ESTATE={'华欣家园','常青散居片','农业嘉苑','永馨园','明珠花园','黄金小区','电业局明珠小区','益民小区','师雅苑','师风苑','和谐家园','朝阳小区','永阳花苑','怡和嘉园','状元府邸'}
PUBLIC={'永城市第五初级中学','永城市第三小学','永城市第四初级中学','永城市第七小学','永城市第五小学','永城市第十三小学','永城市第六小学','永城市实验中学分校'}

def post(o,x,z,h,base,cap):
    o.block(x,.48*h,z,.84,h,.78,base)
    o.block(x,.356,z,1.041,.613,1.056,cap)
    o.block(x,h-.18,z,.994,.244,1.032,cap)
    o.block(x,h+.056,z,1.135,.166,1.143,base)
    o.block(x,h+.263,z,.613,.282,.65,'f4dfb5',LIT,b=o.f)
    o.block(x,h+.438,z,.778,.086,.777,'414644',STEEL,b=o.f)
    for xx in [-.302,.302]:
        o.block(x+xx,h+.275,z,.049,.301,.662,'474749',STEEL,b=o.f)
    o.coll_box(x,z,.941,.862,h+.455)

def pavilion(o,x,z,w,h,base,frame,top):
    o.block(x,1.19,z,w,2.642,2.72,base)
    o.block(x,h*.5,z,w-.083,h,2.689,base)
    o.block(x,.466,z,w+.165,.804,2.874,frame)
    for side in (-1,1):
        o.block(x,1.966,z+1.378*side,w-.451,1.575,.069,'384e57',(23.,.577))
        for k in range(5):
            o.block(x+(w-.313)*(k/4-.5),1.975,z+1.421*side,.057,1.655,.086,top,STEEL,b=o.f)
        o.block(x,2.32,z+1.434*side,w-.262,.066,.072,top,STEEL,b=o.f)
        o.block(x,1.15,z+1.411*side,w-.219,.102,.333,frame,STEEL,b=o.f)
        o.block(x+side*(w*.5+.021),1.967,z,.088,1.563,2.254,'314553',(23.,.42))
        for i in [-1,0,1]:o.block(x+side*(w*.5+.092),1.965,z+1.135*i,.062,1.607,.07,top,STEEL,b=o.f)
    o.block(x,h+.043,z,w+.68,.391,3.53,frame)
    o.block(x,h+.238,z,w+.94,.112,3.77,top)
    o.coll_box(x,z,w+.122,2.881,h+.27)
    o.light(x,h-.49,z+1.666)

def college(o,name):
    # Open portico with a recessed glazed bridge and raised end ribs.
    for s in [-1,1]:
        pavilion(o,s*8.204,-.232,3.953,4.1,'b87e60','e4ded4','776862')
        for dx in (-.478,.478):
            x=s*6.88+dx
            o.block(x,3.495,-.102,.57,7.19,3.12,'b76348')
            o.block(x,3.518,1.528,.394,6.98,.28,'eaded3')
        shutter(o,4.814*s,-.17,2.54,True)
    o.block(0,5.82,0,14.53,3.12,2.08,'36586c',(23.,.31))
    for x in range(-6,7):o.block(x,5.862,1.08,.086,3.021,.144,'b2c0c1',STEEL,b=o.f)
    for y in [4.315,6.898]:o.block(0,y,.08,19.42,.463,3.357,'e4ded4')
    o.block(0,6.949,.27,20.11,.192,3.785,'a49183')
    o.block(0,5.644,1.233,13.19,1.96,.522,'783e33')
    words(o,name,0,5.684,1.514,11.131,1.493,'ffdf90',.83,1)
    paving(o,0,0,20.5,4.573,'bdb4a8')

def open_school(o,name,main,edge,ink):
    red='a74636' if '第五初级' in name else 'ac5b44'
    pavilion(o,-8.136,-.365,3.68,3.498,red,'eadac1','54534c')
    # The wide stone sign sits to one side of the folding door.
    if name=='永城市第五初级中学':
        for x in [-5.671,4.859]:
            post(o,x,0.,5.984,red,'ebdacc')
            o.block(x,5.793,.092,1.599,.449,1.526,'e0d4bf')
        o.block(-.42,5.306,0,11.091,1.413,1.092,red)
        o.block(-.42,6.072,0,11.85,.244,1.498,'dfcdbb')
        words(o,name,-.42,5.315,.566,9.686,1.071,'f8d896',.703,1)
        handrail(o,7.587,.0,4.337,2.21,.094,'b05b45')
        shutter(o,3.05,0.,2.465,True)
        shutter(o,-4.078,0.,1.712,True)
    else:
        post(o,-5.474,0.,4.754,red,'e6dbc3')
        post(o,2.37,.0,4.092,red,'e6dbc3')
        o.block(6.63,1.575,.0,7.127,3.241,.92,'e0d6c8')
        o.block(6.63,1.536,.492,6.817,2.404,.209,'ae8463' if len(name)<9 else '9f5641')
        o.block(6.63,.281,0.,7.292,.515,1.078,'706458')
        o.block(6.63,3.239,0.,7.34,.159,1.296,'716859')
        words(o,name,6.63,1.787,.613,6.478,1.042,'fff5da',.89,1)
        shutter(o,-3.761,.139,2.069,True)
        o.coll_box(6.63,0.,7.127,1.003,3.26)
        garden(o,6.544,1.46,6.856,1.295,0,'6b8848',flowers=True)
    paving(o,0.,0.,20.4,4.564,'c6c2b8')

def courtyard(o,name,main,edge,ink):
    # Gatehouses with stone architraves and two pitched lengths of eaves.
    for s in (-1.,1.):
        pavilion(o,s*8.182,-.222,3.677,3.421,edge,main,'6f5947')
        solid_roof(Place(o.bake,o.pt(s*8.182,-.222),o.d,0),3.719,0.,4.684,4.296,'4c5358',1.086)
        post(o,s*5.432,0.,5.58,edge,main)
        o.block(s*5.448,2.76,.431,.482,4.118,.09,main,STEEL)
        o.block(s*5.448,3.444,.543,.155,1.334,.109,'ffdda1',LIT,b=o.f)
        shutter(o,s*4.151,-.184,1.435,True)
    o.block(0,5.024,0.,12.41,1.323,2.43,edge)
    o.block(0,5.056,1.273,11.922,1.142,.239,main)
    words(o,name,0.,5.079,1.421,min(10.97,len(name)*1.29),.978,ink,.97,1)
    for y in (4.341,5.638):
        o.block(0,y,0.,12.799,.122,2.936,main)
        o.block(0,y+.06,1.49,12.71,.046,.075,'ccaa75',STEEL,b=o.f)
    solid_roof(o,5.667,0.,13.22,4.24,'3f484f',1.188)
    for j in range(29):
        x=(j-14)*.406
        o.block(x,5.649,1.761,.157,.177,.847,'493f34',b=o.f)
    o.light(0.,4.132,.82)
    paving(o,.0,.0,20.463,4.652,'bcb6ab')

def older(o,name,main,edge,ink):
    pavilion(o,-7.84,-.106,3.67,3.288,'ded4c0',main,'808784')
    post(o,-5.16,.0,4.496,edge,main)
    post(o,5.16,.0,4.496,edge,main)
    o.block(0,4.299,0.,11.273,.937,.478,main,STEEL)
    o.block(0,4.875,0.,11.633,.164,.596,edge)
    words(o,name,0,4.303,.273,min(len(name)*1.183,10.231),.831,ink,.87,0)
    shutter(o,3.215,-.066,2.655)
    handrail(o,8.044,0.,4.422,2.176,.087,'c6b8a3')
    o.block(8.044,1.646,.386,3.971,1.862,.128,'434f52',STEEL)
    for j in range(4):
        x=8.044+(j-1.5)*.942
        o.block(x,1.641,.484,.856,1.675,.101,['d3e1dc','e8e0c8','92abb3','d1dadb'][j],b=o.f)
        for k in range(7):
            o.block(x-.051,2.287-k*.156,.548,.61 if k%3 else .474,.021,.021,main,b=o.detail)
    paving(o,0.,0.,19.556,4.263,'b3afa7')

def build(o,name,cat,main,edge,ink):
    if name=='永城市第二小学':
        # South entrance photographs show a long red stone name wall below
        # a line of trees and a second, very plain folding gate beside it.
        o.block(3.738,1.414,0.,13.456,2.81,1.068,'933f32')
        o.block(3.738,.237,0.,13.618,.442,1.207,'6a3933')
        o.block(3.738,2.853,0.,13.553,.117,1.235,'ac5843')
        for i in range(1,13):o.block(-2.99+i*1.035,1.496,.539,.017,2.558,.017,'6c3b31',b=o.f)
        for j in range(2):o.block(3.738,.96+j*.944,.54,13.41,.013,.024,'65332e',b=o.f)
        words(o,name,3.747,1.66,.572,10.931,1.327,'f6d68c',.73,1)
        o.coll_box(3.738,.0,13.456,1.117,2.92)
        shutter(o,-4.185,-.078,1.82,True)
        post(o,-9.923,.0,3.295,'963d32','67372f')
        paving(o,.0,.0,20.7,4.268,'bebbb2')
    elif name=='永城职业学院':college(o,name)
    elif name in PUBLIC:open_school(o,name,main,edge,ink)
    elif name in COURTS:courtyard(o,name,main,edge,ink)
    elif name in ESTATE:older(o,name,main,edge,ink)
    else:return False
    return True

def flanks(o,w,buildings,name,cat,depth,exclusions):
    if cat not in ('学校','医疗','住宅'):return
    # Test each wing separately; a side street or shop door can be flush with
    # one jamb even if the other faces a long open setback.
    school=cat=='学校'
    origin=9.99 if name in COURTS|ESTATE|PUBLIC or name in ('永城市第二小学','永城职业学院') else 9.395 if cat=='医疗' else 6.96 if '幼儿' in name else 8.635
    mask=w['surface']['asphalt']
    def clear(p):
        return not buildings.query(p,predicate='intersects').size and not mask.intersects(p) and not w['water'].intersects(p) and not any(r.intersects(p) for r in exclusions)
    for side in (-1,1):
        limit=origin
        step=2.263
        for j in range(10 if school else 7):
            if not clear(box2(o.pt(side*(limit+step*.5),-.13),o.d,step+.044,1.58)):break
            limit+=step
        length=limit-origin
        if length<1.8:continue
        x=side*(origin+length*.5)
        handrail(o,x,-.104,length,2.204 if school else 1.896,.067,'b6826b' if school else 'b6ad9c')
        exclusions.append(box2(o.pt(x,-.1),o.d,length,.582))
        if depth<5.37 or length<4.32:continue
        full=box2(o.pt(x,1.245),o.d,length-.282,1.851)
        if clear(full):
            garden(o,x,1.245,length-.39,1.543,int(length//7.15),'759052',.074,True)


