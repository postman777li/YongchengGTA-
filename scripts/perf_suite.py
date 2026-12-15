"""Run the full-frame and special-case checks sequentially. No interaction with player profiles."""
from measure import run,LOG
import re,sys
TESTS=[('',900,()),('market',48,('scenario=market','--dusk')),('bridge',55,('scenario=bridge',)),('new',75,('scenario=newtown',)),('back',78,('scenario=newtown','--west')),('low',70,('quality=0',)),('high',70,('quality=2','--dusk'))]
def test(tag,only=()):
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',tag)
    for suffix,seconds,extra in TESTS:
        if not only or suffix in only:run(tag+suffix,seconds,extra)
    print('Suite complete')
if __name__=='__main__':test(sys.argv[1],sys.argv[2:])

