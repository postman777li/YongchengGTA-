"""Distinctive neighbourhoods, before traffic.py and runtime.py."""
from parks import *
from athletics import athletics
from alleys import EmptyArea
import sys
def run():
    w=worlddata();bake=Bake('extras')
    lake(bake,w)
    low_shore(bake,w)
    athletics(bake,w)
    import cultural_street
    cultural_street.build(bake,w)
    if 'gate_banks' in globals():gate_banks(bake,w)
    if 'xing_street' in globals():xing_street(bake,w)
    import greens
    greens.build(bake,w)
    import yards
    yards.build(bake,w)
    bake.finish()
if __name__=='__main__':run()
