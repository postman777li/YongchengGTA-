"""Check if independent datasets add credible coverage before using any infills."""
from get_eastasia import subset
from plan import *
from east_survey import cross_pos,at
def diagnostic():
    ids,gg=subset()
    primary=[r['g'] for r in records('building')]
    ind=STRtree(primary)
    for k,area in [('W',WEST),('E',EAST),('L',LINK_AREA)]:
        select=sh.covers(area,sh.point_on_surface(gg))&(sh.area(gg)>15.)
        other=gg[select];other_id=ids[select]
        ii,jj=ind.query(other,predicate='intersects')
        ge=sh.intersection(other[ii],ind.geometries[jj]);a=sh.area(ge)
        coverage=np.zeros(len(other))
        np.add.at(coverage,ii,a/sh.area(other[ii]))
        dice=2*a/(sh.area(other[ii])+sh.area(ind.geometries[jj]))
        same=np.zeros(len(other));np.maximum.at(same,ii,dice)
        centre=sh.get_coordinates(sh.centroid(other[ii]))-sh.get_coordinates(sh.centroid(ind.geometries[jj]))
        print(k,len(other),'overlap',np.round(np.quantile(coverage,[0,.1,.25,.5,.75,.9,.99]),3),'without',sum(coverage<.05),'identical',sum(same>.98),'matched dxy',np.round(np.quantile(centre[dice>.75],[.1,.5,.9],axis=0),2))
        if k=='E':
            note=[]
            for j in np.where((coverage<.15)&(sh.area(other)>65))[0]:
                p=other[j].centroid
                u,s=cross_pos(p.x,p.y)
                if -800<s<1140 and abs(u)<130:note.append((round(s),round(u),other_id[j].item(),int(other[j].area)))
            print('E07 candidates',(len(note)),sorted(note))
if __name__=='__main__':diagnostic()
