"""Supplementary suspended displays. The time base is the same one the
lane graph consumes. Control codes 9/10/11 map to green/amber/red."""
import math
from mesh import *
def overarm(bake,p,d,phase,w,one,road):
    c=bake.cell(p,2);m=c[0]
    far=bake.cell(p,0)[0]
    def pos(x,y,z=.0):return xyz(off(p,d,x,z),y)
    length=w*.78+1 if one else w*.405+1.
    pole='879194'
    # d points towards approaching traffic. Looking towards the post the
    # crosshead extends to our left. Same orientation as the vertical lens.
    far.beam(pos(0,.058),pos(0,6.71),.134,pole,(1.,0.),8,.083)
    far.beam(pos(.13,6.46),pos(-length,6.46),.101,pole,(1.,0.),8,.082)
    m.beam(pos(0,5.24),pos(-1.72,6.46),.069,pole,(1.,0.),7)
    m.box(pos(0,.52),.36,.92,.36,'3b4141',(1.,0.),d=d)
    m.box(pos(0,.815),.378,.107,.378,'e4cd58',(3.,.442),d=d)
    # The longitudinal posts on opposite approaches share one phase.
    for k,x in enumerate([-length+.69,-length*.391] if length>6.7 else [-length+.69]):
        far.box(pos(x,5.872),1.58,.617,.211,'202424',(1.,0.),d=d)
        far.box(pos(x,5.872,.109),1.503,.556,.046,'121516',(1.,0.),d=d)
        for side in (-1,1):m.box(pos(x+side*.491,6.319),.043,.338,.055,pole,(1.,0.),d=d)
        for j,(code,col) in enumerate([(11.,'fc2114'),(10.,'ffbc23'),(9.,'10ed73')]):
            a=x+(j-1)*.481
            m.box(pos(a,6.094,.236),.433,.043,.26,'212321',(1.,0.),d=d)
            far.beam(pos(a,5.862,.135),pos(a,5.862,.169),.177,col,(code,float(phase)),14)
            # The mast on the far side also has a smaller facing repeater
            # visible after a car has crossed its own near-side stop line.
            if not j:m.box(pos(x,5.878,-.119),1.51,.579,.065,'1a1c1c',(1.,0.),d=d)
            back=x-(j-1)*.481
            m.box(pos(back,6.082,-.232),.431,.052,.237,'242525',(1.,0.),d=d)
            m.beam(pos(back,5.86,-.16),pos(back,5.86,-.197),.174,col,(code,float(phase)),14)
            # The curved visor only covers the top of a lens.
            for i in range(6):
                t=i*math.pi/6;u=(i+1)*math.pi/6
                m.quad(pos(a+.203*math.cos(t),5.862+.203*math.sin(t),.148),
                       pos(a+.203*math.cos(u),5.862+.203*math.sin(u),.148),
                       pos(a+.203*math.cos(u),5.862+.203*math.sin(u),.341),
                       pos(a+.203*math.cos(t),5.862+.203*math.sin(t),.341),
                       (0.,1.,0.),'21252a',(1.,0.))
    bake.meta['extended_signals'].append([road,*pt_local(p),phase])
def pt_local(p):return [round(q,2) for q in p]
