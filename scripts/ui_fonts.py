"""Freeze two CJK weights for consistent rasterization across Godot targets.
Subset includes GB2312 plus every non-ASCII character in the program & city.
Original Noto Sans SC variable font and license retained under 01_reference."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.subset import Options,Subsetter
from geo import *
def build():
    txt=''.join(bytes((a,b)).decode('gb2312',errors='ignore') for a in range(0xa1,0xf8) for b in range(0xa1,0xff))
    for file in [*GAME.rglob('*.gd'),GAME/'world/guide.yc',GAME/'world/addresses.yc',*Path('scripts').glob('*.py')]:
        txt+=file.read_text(encoding='utf-8')
    uc=set(map(ord,txt))
    for a,b in ((32,383),(0x2000,0x209f),(0x2100,0x22ff),(0x2500,0x26ff),(0x3000,0x303f),(0xff01,0xffee)):
        uc.update(range(a,b+1))
    for suffix,weight in (('text',462),('head',672),('title',843)):
        name='Canal UI '+str(weight)
        base=TTFont(str(ROOT/'01_reference'/'library'/'NotoSansSC[wght].ttf'))
        opt=Options()
        opt.hinting=True
        opt.name_IDs=[0,1,2,3,4,5,6,8,9,11,13,14,16,17]
        opt.name_languages=['*']
        cutter=Subsetter(options=opt)
        cutter.populate(unicodes=sorted(uc))
        cutter.subset(base)
        font=instantiateVariableFont(base,{'wght':weight},inplace=True,updateFontNames=False)
        for item in font['name'].names:
            if item.nameID in (1,4,16):item.string=name
            if item.nameID in (2,17):item.string='Regular'
            if item.nameID==6:item.string=name.replace(' ','')
            if item.nameID==3:item.string='Yongcheng.'+name.replace(' ','')
        dst=GAME/'assets/fonts'/(suffix+'.ttf')
        font.save(str(dst))
        print(suffix,name,len(font.getBestCmap()),dst.stat().st_size)
if __name__=='__main__':build()
