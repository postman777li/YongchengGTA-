"""Commercial elevations. Shape, programme, facade materials and placement
are treated independently; shop brands and printed advertising are fictional."""
from streetfront import *
from cbd_scene import pairs,glasshouse,cap_details,apron,offset
from avenue_plan import D
STAR='d8d5ce'
BLUE='284156'
DEEP='31383a'
GOLD='c3a875'
WALLS={'jin':('cebea6','775846','dab888','金博大购物广场','JINBODA PLAZA'),
 'market':('f0e7d7','b92f25','dd9f3b','先帅超市','XIANSHUAI'),
 'rivershop':('ccbaa4','765843','d7b278','先帅新天地','XIANSHUAI'),
 'starmall':('e3e2df','3b4144','b7ad90','星悦荟购物广场','CITY STAR'),
 'star':('c9c4b7','484c55','d1c2a9','城市之星','CITY STAR')}
def edge(o,x,y,z,w,h,d,c,b=None):o.block(x,y,z,w,h,d,c,STEEL,b=b)
def lobby(o,w,accent,panel0=False):
    width=min(16.94,w*.59)
    edge(o,0.,4.72,.297,width+1.777,9.531,.781,'303638')
    col=max(4,round(width/1.643))
    for j in range(col):
        x=width*((j+.5)/col-.5)
        for k in range(2):
            yy=4.666+2.875*k
            o.block(x,yy,.789,width/col-.094,2.731,.169,'365263',(23.,.343 if (j+k)%5==0 else .0))
        edge(o,x,6.37,.912,.063,5.669,.047,'9da2a1',o.f)
    for j in range(2 if width>9.32 else 1):
        x=(-1+2*j)*width*.245 if width>9.32 else 0
        entrance(o,x,.823,width*.462 if width>9.32 else width*.846,.092,False)
    edge(o,0,3.793,2.731,width+3.786,.409,5.527,accent)
    edge(o,0,3.951,2.781,width+3.859,.149,5.613,'4d5458')
    o.block(0,3.571,5.236,width+3.671,.073,.069,'f7cf83',(3.,1.13))
    for s in [-1,1]:
        x=s*(width/2+.859)
        edge(o,x,4.878,.682,.93,9.85,1.511,accent)
        edge(o,x,4.998,1.482,.116,9.559,.173,'ece5d5',o.f)
        o.beam((x,6.452,.746),(x,4.011,5.171),.053,'a2a399',STEEL,o.f,n=6)
        o.light(x*.729,3.12,3.433,1)
        o.coll_box(x,.632,.912,1.277,9.77)
    o.bake.wall(o.pt(-width*.5,.713),o.pt(width*.5,.713),3.52)
def illuminated(o,x,y,z,w,h,style):
    edge(o,x,y,z-.026,w+.62,h+.649,.421,'23272c')
    edge(o,x,y,z+.034,w+.23,h+.227,.449,'8c8d89')
    # Original running motion graphic, not an image from the references.
    o.m.face(o.pt(x,z+.283),o.d,w,y-h*.5,h,'eeeeeb',(24.,style))
def shopline(o,x,l,seed,accent):
    n=max(1,round(l/6.63));pitch=l/n
    for j in range(n):
        a=x+pitch*(j+.5)-l*.5
        edge(o,a,2.35,.147,pitch-.072,4.88,.315,DEEP)
        for k in range(4):
            xx=a+pitch*((k+.5)/4.-.5)
            o.block(xx,1.823,.343,pitch/4.-.095,3.338,.117,BLUE,(25.,((j*5+seed)%11)/11.),b=o.f)
            o.detail.face(o.pt(xx,.414),o.d,pitch/4.-.121,1.156,.119,'adaea5',STEEL)
        for sd in (-1,1):
            edge(o,a+sd*.136,1.51,.478,.037,.949,.063,'ead2a5',o.f)
            edge(o,a+sd*(pitch*.5-.09),1.891,.429,.158,3.86,.286,accent,o.f)
        o.board(19+(seed+j*7)%78,a,4.169,.352,pitch-.213,1.146,1,.971)
        edge(o,a,4.912,.49,pitch-.01,.138,1.261,accent,o.f)
        o.block(a,4.815,.989,pitch-.033,.059,.073,'e4c891',LIT,b=o.f)
def elevation(bake,b):
    g=sh.orient_polygons(b['g'])
    c=g.centroid.coords[0]
    m=bake.cell(c,0)[0]
    mid=bake.cell(c,2)[0]
    style=b['facade2'];h=b['h'];n=b['floors'];uid=b['id'][:8]
    if style=='jin':
        west=box2((4298.61,-1371.321),D,31.56,30.411)
        wt=dict(b,g=west,facade2='jintower',h=99.8,id='jbwest',floors=30)
        elevation(bake,wt)
    if style=='jintower':
        west=uid=='jbwest'
        podium=25.76 if west else -.15
        glasshouse(g,m,mid,podium,h,25 if west else 30,uid,'493f3a','ad8651',1.91,.148,.198,.226)
        cap_details(m,g,c,h)
        for a,z,n0,w in pairs(g):
            o=Place(bake,mix(a,z,.5),n0,0)
            height=h-podium
            for s in [-1,1]:
                edge(o,s*(w*.5-.783),podium+height*.5,.195,1.261,height+.341,.576,'b09268')
                o.block(s*(w*.5-.762),podium+height*.5,.521,.148,height,.124,'f0a45d',LIT)
            pitch=max(1,round(w/1.977))
            for j in range(pitch):
                xx=w*((j+.5)/pitch-.5)
                edge(o,xx,podium+height*.5,.187,.191,height,.364,'b69c76')
            for i in [0.,.04,.934,1.]:edge(o,0,podium+height*i,.19,w,.642,.636,'c3ae8d')
            if not west:
                edge(o,0,11.92,.12,w,23.9,.776,'413e3c')
                if w>19.88:illuminated(o,.0,15.29,.441,w-2.714,12.394,2.04)
                shopline(o,0,w-.185,38,'d9b78a')
            if w>22. and (n0[0]>.658 or n0[1]>.638):
                panel(o,'金博大广场',0,h-2.03,.536,19.6,3.318,'34393e','f2eada')
        return
    if style=='star' and n>=6:
        glasshouse(g,m,mid,-.16,h,n,uid,'354b5f','90a2ae',1.94,.112,.351,.222)
        cap_details(m,g,c,h)
        for a,z,n0,w in pairs(g):
            o=Place(bake,mix(a,z,.5),n0,0)
            if w>9.1:
                for k in range(n+1):edge(o,0,k*h/n,.124,w+.16,.336,.536,'d4d3d1')
                if w>16.7 and abs(n0[0])>.597:entrance(o,0,.185,6.2,.04)
        return
    primary,second,accent,name,en=WALLS[style]
    main=style in ['jin','market','starmall','rivershop']
    frontvec={'jin':D,'starmall':(.989,.145),'rivershop':rev(D),'market':D}.get(style,(.992,.127))
    weight=lambda a:math.dist(a[0],a[1])*(.18+.82*max(.0,a[2][0]*frontvec[0]+a[2][1]*frontvec[1]))
    faces=list(pairs(g))
    best=max(faces,key=weight)
    m.poly(g,h,'a4a49d')
    seed=stable_seed(uid)%111
    def dist(a):return math.dist(a,c)
    for info in faces:
        a,z,n0,w=info
        o=Place(bake,mix(a,z,.5),n0,0)
        full=main and info==best
        edge(o,0,h*.497,.0,w,h+.41,.119,primary)
        edge(o,0,h-.143,.0,w+.134,.407,.476,second)
        if w<3.:continue
        # Broad pale aluminium panels, metal sills and a recessed retail band.
        for k in range(1,max(2,round(w/2.445))):
            x=w*(k/max(2,round(w/2.445))-.5)
            o.f.face(o.pt(x,.078),o.d,.032,3.9,h-4.08,'817f77',STEEL)
        for k in range(5,max(6,int(h)),2):
            o.f.face(o.pt(0,.079),o.d,w,k,.039,'898680',STEEL)
        for y in [5.31,h-.53]:
            edge(o,0.,y,.191,w+.171,.48,.617,second)
            o.block(0.,y+.284,.406,w,.046,.072,'edd0a2',LIT,b=o.f)
        if w<6.31:continue
        if full:
            gatew=min(22.4,w*.656)
            lobby(o,w,accent)
            span0=(w-gatew)*.5-.932
            if span0>3.35:
                for s in [-1,1]:shopline(o,s*(gatew+span0)*.5,span0,seed+s,accent)
            if w>30.5:
                pl=min(31.76,w-.544)
                edge(o,0.,h-2.997,.641,pl+1.387,4.771,1.177,second)
                words(o,name,.0,h-2.441,1.291,pl*.954,2.67,'fff2d3',1.12)
                words(o,en,.0,h-4.27,1.298,pl*.61,.839,'e5c998',.79,2)
            else:
                panel(o,name,0,h-2.412,.531,w-.413,3.415,second,'ffe2af')
            if w>42.31:
                for s in [-1,1]:
                    x=s*(w*.331)
                    width=min(w*.262,24.68)
                    if s==1 or style=='jin':
                        illuminated(o,x,h*.519,.577,width,min(h*.435,10.13),float(seed%8+s))
                    else:
                        edge(o,x,h*.54,.159,width,h*.39,.376,'383c42')
                        for j in range(7):
                            o.block(x+width*(j-3)/7.2,h*.54,.417,width/7.2-.12,h*.37,.173,'2d4d5f',(23.,.42))
                        words(o,'影 城',x,h*.52,.571,width*.704,2.094,'fff1c7')
            # Geometric animated glass corner at an oblique entrance.
            if style=='jin':
                for s in (-1,1):
                    xx=s*(w*.454)
                    edge(o,xx,12.86,.497,9.791,15.32,1.018,'3b4549')
                    for k in range(9):edge(o,xx+(k-4)*1.026,12.782,1.447,.346,15.118,.77,accent if k%3 else primary)
                for k,s in enumerate(['美食','影院','百货','超市']):
                    panel(o,s,-20.55+k*13.732,11.99,.719,9.11,2.422,'6d5045','f7e1b6')
            if style=='starmall':
                for j in range(2):
                    y=6.352+j*3.78
                    edge(o,0.,y,.178,w,.527,.585,'a89e89')
            if style=='market':edge(o,0,h-4.463,.455,w+.4,.221,1.108,'b02223')
        else:
            if w>6.835:shopline(o,0.,w-.618,seed,accent)
            if w>10.55:
                # Two horizontal rows of continuous windows under a deep white
                # cornice, broken by chamfered corner fins.
                for j in range(max(0,n-1)):
                    hh=(h-5.758)/max(1,n-1)
                    y=5.292+hh*(j+.5)
                    if y>h-.59:break
                    length=w-.915
                    count=max(1,int(length/1.87))
                    pitch=length/count
                    for k in range(count):
                        xx=length*((k+.5)/count-.5)
                        o.m.face(o.pt(xx,.095),n0,pitch-.072,y-hh*.294,hh*.614,'344d5a',(23.,.4 if (j*19+k)%5==0 else .0))
                    edge(o,0.,y-hh*.333,.232,w,.29,.617,primary,o.f)
                if style=='market' and w>12:panel(o,'先帅超市',.0,h-2.175,.485,min(w-.329,15.1),2.528,second,'fff5eb')
                if style=='starmall' and w>20.:panel(o,'星悦荟',0,h-1.95,.451,13.07,2.71,'383f49')
        if w>12.6:
            for s in (-1,1):edge(o,(w*.5-.361)*s,h*.484,.174,.689,h-.412,.406,trim_color(primary,second))
    if g.area>129.:
        cap_details(m,g,c,h)
        for j in range(3):
            o=Place(bake,g.representative_point().coords[0],D,0)
            if g.boundary.distance(Point(o.pt((j-1)*3.725,0.)))>2.61:o.prop('heatpump',(j-1)*3.725,0,h+.13,1.43,rank=2)
def trim_color(primary,second):return tint(primary,.918)
def plazas(bake,w):
    # The visible corner lantern of the podium is laid out with the same
    # direction as Zhongyuan North Road, not the axis of the aerial camera.
    o=Place(bake,(5315.87,-2851.39),(.9891,.1471),0)
    paving(o,0.,11.,79.62,22.985,'b8b5aa',.157)
    for s in [-1,1]:
        garden(o,27.116*s,14.7,16.686,3.13,2,'6e854a',flowers=True)
        for j in range(4):
            x=(7.717+4.87*j)*s
            o.prop('bollard',x,18.63,.155,.946)
            o.bake.coll(o.pt(x,18.63),.164,.84)
        o.prop('lamp',30.06*s,8.64,.157,.804,rank=6)
        o.bake.coll(o.pt(30.06*s,8.64),.13,5.7)
        o.light(30.06*s,6.735,7.38,0)
    k=Place(bake,(5328.2,-2891.52),(.988,.154),0)
    edge(k,0,3.035,0,3.78,5.853,.74,'383d40')
    k.block(-1.78,3.025,.406,.089,5.681,.112,'d9b27c',LIT)
    words(k,'城市之星',0,4.876,.397,3.28,.735,'f5e4b8')
    for j,s in enumerate(['天玺','云玺','星悦荟','购物广场']):
        words(k,s,0,3.846-.732*j,.397,1.723 if j<2 else 2.738,.506,'f1f0e8',.91)
    k.coll_box(.0,0,3.78,.743,6.03)
    k.light(0.,5.061,.91,2)
    q=Place(bake,(4347.71,-1330.666),D,0)
    paving(q,0,9.393,144.,18.17,'c3b8a7')
    for t in range(4):q.slab(0,.166+t*.001,5.7+t*2.573,143.34,.279,'87796f',1)
    for s in [-1,1]:
        for j in range(3):garden(q,s*(19.51+18.675*j),14.292,12.86,2.449,2,'739455',flowers=j%2==0)
        for j in range(6):
            x=s*(6.27+j*1.845)
            q.prop('bollard',x,14.983,.155,.841,rank=2)
            q.bake.coll(q.pt(x,14.983),.122,.761)
    q=Place(bake,(4330.34,1684.37),(.133,-.9911),0)
    paving(q,0,16.31,67.43,32.48,'c2baac')
    for off0 in (-9.61,9.61):q.slab(off0,.169,17.7,.235,29.26,'897b72')
    for k in range(3):q.slab(0,.166+k*.001,20.1+k*3.161,66.73,.232,'a29689')
    for s in [-1,1]:garden(q,s*22.78,15.367,13.43,2.679,2,'7b9156',flowers=True)
