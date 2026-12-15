"""E07: infer longitudinal vantage using the ORDER of visible junctions.
Third-party pixels are NOT included. The readings below are manual estimates
of a centre-line crossing in an 811 x 456 player. No control on altitude,
digital stabilization or principal point. Not an independent accuracy score.
"""
import numpy as np,math,csv
from scipy.optimize import least_squares
from east_survey import at,CITY
OBS=[
 (20,-783,432),(20,-610,300),(20,-392,201),
 (24,-610,422),(24,-392,257),
 (36,0,202),(42,0,251),(46,0,348),
 (51,294,208),(58,294,291),(64,294,460),(64,510,223),(68,510,318),(73,510,452),
 (80,637,354),(80,928,171),(85,928,245)]
def solution():
    t,ss,py=np.array(OBS,dtype=float).T
    def projection(v):
        f,alt,horizon,s0,speed=v
        a=math.atan2(234.-horizon,f)
        z=ss-s0-speed*t
        return 234.+f*(alt-z*math.tan(a))/(z+alt*math.tan(a))
    def fn(v):
        return np.hstack(((projection(v)-py)/(4.5+py*.034),[(v[0]-587.)/67.,(v[2]-21.)/8.,(v[1]-131.)/24.]))
    sol=least_squares(fn,[587.,135.,20.,-1493.,26.5],loss='soft_l1',bounds=([480.,82.,4.,-1860.,21.],[805.,202.,46.,-1350.,35.]))
    f,alt,horizon,s0,speed=sol.x
    return dict(f=f,alt=alt,horizon=horizon,s0=s0,speed=speed,near=projection(sol.x))
def pose(t,e=2.5):
    p=solution()
    f,alt,horizon,s0,speed=[p[k] for k in ('f','alt','horizon','s0','speed')]
    s=s0+speed*t
    # Use the most visible principal junction as a local anchor in each
    # rendered shot. Distinct from fitting all frames to a constant speed.
    anchor={24:(-392,257),46:(0,348),58:(294,291),64:(294,460),73:(510,452),85:(928,245)}
    if t in anchor:
        station,y=anchor[t];s=station-alt*(f-(y-234.)*(234.-horizon)/f)/(y-horizon)
    x,z=at(e,s)
    xx,zz=at(e,s+alt*f/(234.-horizon))
    return ([round(float(a),3) for a in (x,alt,z)],[round(float(a),3) for a in (xx,0.,zz)],round(math.degrees(math.atan(228./f))*2,4))
if __name__=='__main__':
    p=solution();print(p)
    for row,fit in zip(OBS,p['near']): print(*row,round(fit),'dy',round(fit-row[-1]),'s',round(p['s0']+p['speed']*row[0]))
    for t in (24,46,64,85):print(t,pose(t))
