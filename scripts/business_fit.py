"""Estimate the location of the CBD towers from alignment to junctions in
a public aerial shot. Hand-marked positions only. This is a fit and should not
be presented as a survey or withheld cross-validation result.
"""
import numpy as np, math
from scipy.optimize import least_squares
from anglecheck import projected,fit
RES=(802,451)
START=(160,78)
def controls():
    rows=[
        ('中原北路近交叉口',(5440,-3309),(179,379)),
        ('雪枫路延长方向近交叉口',(4782,-3410),(913,377)),
        ('东西向次路与东侧干道',(5389,-2979),(261,196)),
        ('东侧斜桥口',(5144,-3016),(473,196)),
        ('西侧斜桥口',(4970,-3042),(645,196)),
        ('东西向次路与西侧支路',(4732,-3079),(854,196)),
        ('绿地以东路口',(5345,-2698),(315,118)),
        ('绿地以西路口',(4685,-2744),(795,119)),
        ('南侧收口',(5004,-2721),(555,117))]
    return [(name,(p[0],0.,p[1]),(mark[0]-START[0],mark[1]-START[1]),i not in (5,6,7)) for i,(name,p,mark) in enumerate(rows)]
def solve():
    # Bounds permit a wide array of typical drone focal lengths and pitches.
    return fit(controls(),RES,[5190,350,-3880,189,-31,622],
           ([4960,120,-4320,176,-65,370],[5530,660,-3570,206,-14,1080]))
def onto(K,x,y,h=0.):
    pt=(x-START[0],y-START[1])
    def residual(p):
        return projected(K,[(p[0],h,p[1])],RES)[0]-pt
    return least_squares(residual,[5100,-3150]).x
def look(K):
    x,h,z,pan,pitch,lens=K
    a=math.radians(pan);b=math.radians(pitch)
    return [x,h,z],[x+math.sin(a)*720,h+math.tan(b)*720,z-math.cos(a)*720],math.degrees(2*math.atan(RES[1]*.5/lens))
def place_estimates(K):
    return [(s,onto(K,x,y)) for s,x,y in [
        ('西塔地面中轴',726,307),('东塔地面中轴',417,324),('柱脚',554,282),
        ('柱顶北侧广场端',554,348),('西塔外沿',765,302),('东塔外沿',378,324),
        ('水面东端',468,239),('水面西端',640,234),('水面北端',553,268),('水面南端',550,212),
        ('东侧南排东',310,270),('东侧南排中',357,270),('东侧中排中',320,305),
        ('弧面多层',432,171),('前排圆楼',361,178),('后排圆楼',392,135)]]
if __name__=='__main__':
    K,rows,err=solve()
    print('camera',K,'look',look(K))
    for r in rows:print(r[0],r[1],tuple(map(float,r[5:9])),r[-1])
    for name,p in place_estimates(K):print(name,p.round(1))
    for k,x,y,topx,topy in [('west',726,307,770,130),('east',417,324,405,220),('pillar',554,282,554,242),('oval',361,178,359,100)]:
        def res(t):
            return onto(K,topx,topy,t[0])-onto(K,x,y)
        solution=least_squares(res,[75])
        print(k,solution.x,solution.fun)

