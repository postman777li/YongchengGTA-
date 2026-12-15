"""Image-space assessment of the hand-built street elevations.

Records hand-picked pixel coordinates only. The photos and crops aren't part of
the assets. Never infer the site scale from one picture. Camera position is a
fit in the game's world, not GPS. Principal point assumed at image centre.
"""
import math,csv
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]
CHECK=ROOT/'05_review'/'照片比对'
def projected(K,geom,res=(670,670)):
    x,y,z,pan,pitch,f=K
    u,v,w=(np.array(geom)-[x,y,z]).T
    a,b=np.radians([pan,pitch])
    a0=u*np.cos(a)+w*np.sin(a)
    a1=u*np.sin(a)-w*np.cos(a)
    den=np.cos(b)*a1+np.sin(b)*v
    x0=res[0]*.5+f*a0/den
    y0=res[1]*.5-f*(v*np.cos(b)-a1*np.sin(b))/den
    return np.stack((x0,y0),axis=1)
def resids(K,geom,observed,res=(670,670)):
    return (projected(K,geom,res)-np.asarray(observed)).flatten()
def fit(pts,res,first,limits,horizon=None):
    ctl=[pt for pt in pts if pt[-1]]
    refxy=[pt[2] for pt in ctl]
    geom=[pt[1] for pt in ctl]
    def residual(K):
        err=resids(K,geom,refxy,res)
        if horizon is not None:
            horizon_px=res[1]*.5+K[5]*math.tan(math.radians(K[4]))
            err=np.r_[err,.7*(horizon_px-horizon)]
        return err
    result=least_squares(residual,first,bounds=limits,loss='soft_l1',f_scale=5.,ftol=1e-11,xtol=1e-11)
    ck=projected(result.x,[pt[1] for pt in pts],res)
    output=[]
    for (name,vertex,observed,control),p in zip(pts,ck):
        dx,dy=p-observed
        dist=math.hypot(dx,dy)
        output.append((name,'相机拟合' if control else '复核',*vertex,*observed,*np.round(p,2),round(dx,2),round(dy,2),round(dist,3),round(dist/res[0]*100,3)))
    err=[e[-1] for e in output if e[1]=='复核']
    return result.x,output,np.median(err)
def gate_controls():
    from east_gate import HALF,PAR,MAIN_WIDTH,ARCH_R,ARCH_H,PASS_X,PASS_R,PASS_H,LION_X,LION_S,LION_H,dims_roof,eave_peak
    y,w,d,h=dims_roof(0)
    y1,w1,d1,h1=dims_roof(1)
    return [
    ('中门左脚',(-ARCH_R,.14,HALF),(275,558),1),
    ('中门右脚',(ARCH_R,.14,HALF),(388,558),1),
    ('中门券顶',(0.,ARCH_H+ARCH_R,HALF),(332,453),1),
    ('垛墙左外角',(-MAIN_WIDTH/2.,8.765,HALF+.17),(95,429),1),
    ('垛墙右外角',(MAIN_WIDTH/2.,8.765,HALF+.17),(562,429),1),
    ('屋脊中央',(.0,y1+h1+.242,.0),(331,283),1),
    ('左侧门券顶',(-PASS_X,PASS_R+PASS_H,HALF),(225,493),0),
    ('右侧门券顶',(PASS_X,PASS_R+PASS_H,HALF),(437,493),0),
    ('石匾中心',(.0,8.081,HALF+.19),(332,440),0),
    ('下层左檐尖',(-w*.5,y+eave_peak(y),d*.5),(155,325),0),
    ('下层右檐尖',(w*.5,y+eave_peak(y),d*.5),(507,327),0),
    ('上层左檐尖',(-w1*.5,y1+eave_peak(y1),d1*.5),(167,277),0),
    ('上层右檐尖',(w1*.5,y1+eave_peak(y1),d1*.5),(496,278),0),
    ('南狮头顶',(-LION_X,.8+LION_H+1.354*LION_S,HALF+.71),(253,516),0),
    ('北狮头顶',(LION_X,.8+LION_H+1.354*LION_S,HALF+.71),(410,516),0)]
def gate_fit(horizon=468.):
    return fit(gate_controls(),(670,670),[.0,6.,37.,.0,10.,550.],([-6.,1.,21.,-9.,2.,245.],[6.,11.,38.,9.,29.,1540.]),horizon)
def check(code,report,write=True,verbose=True):
    K,rows,error=report
    if verbose:
        print(code,K,'median ',error)
        for r in rows:print(r[0], tuple(round(float(a),2) for a in r[-5:]))
    if write:
        CHECK.mkdir(parents=True,exist_ok=True)
        with (CHECK/(code+'.csv')).open('w',newline='',encoding='utf-8-sig') as fd:
            out=csv.writer(fd)
            out.writerow(['观察位置','用途','立面横 m','高 m','进深 m','相片 x','相片 y','投影 x','投影 y','水平偏差 px','垂直偏差 px','偏差 px','相对图宽 %'])
            out.writerows(rows)
    return K
def east_matrix():
    from districts import EAST_OUT,DONG_GATE
    from mesh import off
    K,_,error=gate_fit()
    x,h,z,pan,pitch,lens=K
    heading=math.radians(pan)
    x0,z0=off(DONG_GATE,EAST_OUT,x,z)
    x1,z1=off(DONG_GATE,EAST_OUT,x+math.sin(heading)*z,z-math.cos(heading)*z)
    fov=math.degrees(2*math.atan(335./lens))
    return [float(x0),float(h),float(z0)],[float(x1),float(h+math.tan(math.radians(pitch))*z),float(z1)],fov,error
if __name__=='__main__':check('W07',gate_fit())

