"""Original pen-and-paper graphics for door stickers, hanging shop signs, menus and maps.
Rasterisation is deterministic. All prices, opening times and businesses are invented for play."""
from signs import *
import math
from pathlib import Path
from mesh import quad_uv,shift
SLATS=[
'水煎包','早点铺','老照相馆','茶庄','修车','手工馍','鞋帽','面皮','酸梅汤','书店','烘焙','服饰',
'便民商店','麻辣烫','小馄饨','理发','鲜花','凉皮','热汤','干洗','冰粉','糖炒栗子','文具','米面粮油',
'眼镜','小院','牛肉汤','电车行','炒面','百货','冷饮','点心','水果','家常菜','小茶馆','药房','图文',
'蛋糕坊','杂货','胡辣汤','牌坊街','夜市','青石巷','禁行','永城','冲印','生鲜','小吃']
FOOD=[
('麦香一笼','鲜煎包','水煎包 胡辣汤 鸡蛋汤 现磨豆浆'),
('来碗热汤','牛肉汤','牛肉汤 羊肉汤 酥饼 油馍'),
('新鲜现擀','凉面皮','擀面皮 凉皮 热干面 麻酱拌面'),
('香甜清凉','冰饮铺','酸梅汤 冰粉 刨冰 西瓜汁'),
('一日之计','早点铺','牛肉煎包 菜煎包 茶叶蛋 小米粥'),
('炊烟袅袅','大炒锅','辣子鸡 酸辣土豆丝 木耳鸡蛋 家常豆腐'),
('小锅慢煮','麻辣烫','麻辣烫 冒菜 米线 酸辣粉'),
('麦浪飘香','家常面','鸡蛋面 手工烩面 肉丝面 葱油拌面'),
('炭火慢烤','老烧饼','五香饼 甜烧饼 小油条 香酥麻花'),
('四季时鲜','鲜果铺','雪梨 红苹果 当季鲜桃 时令蔬菜'),
('书香旧巷','书店','小城故事 乡土笔记 风物志 诗与散文'),
('剪裁时光','衣橱','棉麻上装 夏日长裙 短袖衬衣 休闲凉鞋'),
('热气腾腾','小馄饨','馄饨 手工水饺 煎饺 胡辣汤'),
('留住今天','照相馆','证件照 数码冲印 照片修复 相册'),
('果香漫巷','鲜花店','茉莉 月季 向日葵 绿萝'),
('手作面包','烘焙坊','红豆包 奶油吐司 葡萄干卷 枣糕')]
SEASONS=[
('永城','街巷一日','Y O N G C H E N G'),('清风','冰饮上市','夏 日   特 供'),('初夏','换季上新','轻 装 过 夏 天'),
('好物','街角小店','春 日   精 选'),('慢读','城市与书','文 化 生 活'),('手作','一针一线','棉 麻 织 物'),
('留影','街角记忆','底 片 · 相 册'),('花开','在街角','自 然 生 活'),('新麦','面香一城','小 麦 · 面 粉'),
('晨光','早点铺','老 街 滋 味'),('听风','一杯清茶','茶 里 四 季'),('暖汤','家常味道','烟 火 市 井'),
('南风','夏天的信','你 好 · 永 城'),('蓝调','巷口的夜','夜 晚 散 步'),('沱河','城市绿道','水 岸 · 慢 行'),
('冬酿','时令甜品','暖 心 一 碗'),('光影','小城放映','城 市 记 忆'),('照相','老城底片','一 瞬 · 永 恒'),
('纸笺','春日手账','文 具 · 礼 物'),('晨读','风物志','本 地 · 故 事'),('乐游','双城记','街 巷 · 楼 宇'),
('市集','正好逛街','晚 风 · 夜 色'),('芦苇','滨水公园','亲 水 · 散 步'),('丰收','麦田之歌','永 城 · 面 香'),
('单车','慢下来','城 市 · 骑 行'),('老街','煎包正热','现 做 · 现 煎'),('双城','一座家乡','寻 街 问 巷'),
('暑气','凉皮一碗','酸 辣 · 爽 口'),('细雨','晚归人','生 活 · 杂 志'),('早安','小城醒来','老 城 · 晨 曦'),
('夜色','河风轻拂','沱 滨 · 散 步'),('花间','窗前一抹绿','绿 植 养 护')]
STICKERS=[('推','PUSH'),('拉','PULL'),('营业中','OPEN'),('休息中','CLOSED'),('欢迎','光临'),('小心','台阶'),('门前','慢行'),('取餐','此处'),
('当心','玻璃'),('空调','开放'),('停车','入位'),('出口','EXIT'),('入口','ENTER'),('新鲜','出锅'),('今日','现做'),('热卖','小吃')]
PLACES=[('牌坊街','南口','淮海路'),('牌坊街','北口','中山街'),('老街','夜市','淮海路'),('青石巷','小路','注意慢行'),('沱滨','水岸','游戏体验区'),('绿道','慢行','礼让行人'),('乘车','候车亭','城市公交'),('停车','非机动车','有序停放'),
('书屋','工作日','九时至十八时'),('游泳','虚构场景','仅供游戏体验'),('亲水','休息点','注意防滑'),('东方','大道','雪枫路口'),('文明','步行街','车辆止步'),('沱河','北岸','绿树成荫'),('体育','健身','每天一小时'),('漫游','永城','老城与新城')]
def atlas(i,pad=4):
    return quad_uv((256-2*pad)/4096,(512-2*pad)/4096,(256*(i%16)+pad)/4096,(512*(i//16)+pad)/4096)
def print_on(cell,i,p,d,w,h,lit=0.,incline=0.):
    cell[6].face((p[0],p[2]),d,w,p[1]-.5*h,h,'fff',(float(lit),0.),atlas(i),incline)
def posters():
    art=Image.new('RGB',(4096,4096),'#334449')
    g=ImageDraw.Draw(art);data={}
    for idx in range(128):
        seed=4057+idx*15
        rng=random.Random(seed)
        x=(idx%16)*256;y=(idx//16)*512
        base,ink=['#'+v for v in rng.choice(PALETTE)]
        def R(a,b,c,d,fill=None,line=None,w=1):g.rectangle((x+a,y+b,x+c,y+d),fill=fill,outline=line,width=w)
        def C(a,b,r,fill=None,line=None,w=1):g.ellipse((x+a-r,y+b-r,x+a+r,y+b+r),fill=fill,outline=line,width=w)
        def T(a,b,w,h,s,col=None,f=0,sz=98):label(g,a+x,b+y,w,h,s,col or ink,f,sz)
        def poly(pts,c):g.polygon([(a+x,b+y) for a,b in pts],fill=c)
        if idx<48:
            if idx%6 in (0,1):base,ink=rng.choice([('#a0261d','#ffdb92'),('#fff2cf','#ac211b'),('#d33321','#fff3cb')])
            txt=SLATS[idx];data[idx]=txt
            R(0,0,255,511,base)
            if idx%3!=1:R(16,15,239,496,None,ink,4);R(24,24,231,487,None,ink,1)
            else:
                for a in (26,469):R(19,a,236,a+12,ink)
            for j,letter in enumerate(txt):
                T(128,46+(j+.5)*418/len(txt),168,386/len(txt),letter,ink,[3,0,1,1][idx%4],147)
        elif idx<64:
            title,txt,s=FOOD[idx-48];data[idx]=[title,txt,s]
            R(0,0,255,511,'#f4e6be' if idx%3!=2 else '#fff5e3')
            R(0,0,255,161,'#932f22' if idx%3!=2 else '#21534b')
            R(13,12,242,498,None,'#c2945e',3)
            T(128,47,164,29,' '.join(title),'#ffedd4',2,33)
            T(128,106,196,66,txt,'#ffdc83',1,74)
            for j,item in enumerate(s.split()):
                yy=204+j*66
                T(128,yy,184,43,item,'#4b3731',0,46)
                R(35,yy+32,220,yy+32,'#ceab7a')
            T(128,467,197,20,'用 心 做 好 每 一 天','#893024',2,28)
        elif idx<96:
            title,sub,tag=SEASONS[idx-64];data[idx]=[title,sub,tag]
            c=('#173e42','#efe1be','#f0b052','#327470','#933425') if idx%4==0 else ('#d9dec8','#223a45','#d74a38','#8fb7ae','#30525c') if idx%4==1 else ('#e2bc87','#62281f','#f5e5ba','#c54631','#83291e') if idx%4==2 else ('#163248','#d7e6da','#fbad5a','#467884','#15262e')
            R(0,0,255,511,c[0]);R(14,14,241,497,None,c[1],1)
            T(128,44,184,22,tag,c[1],2,29)
            T(128,115,189,91,title,c[1],1,114)
            C(147+rng.randint(-35,35),241,63,c[2])
            if idx%3==1:
                for j in range(2):
                    p=[(0,387)]+[(a,round(315+16*math.cos(a*.02+j)+25*j)) for a in range(0,258,5)]+[(255,388)]
                    poly(p,c[3+j])
                for a in range(37,234,23):
                    h=rng.randint(38,110);R(a-3,345-h,a,356,c[4]);C(a,342-h,14,c[4])
            elif idx%3==2:
                for j in range(12):
                    a=12+j*20;v=rng.randint(226,306)
                    R(a,v,a+18,383,c[3+(j%2)])
                    for k in range(v+7,379,10):
                        if rng.randint(0,3):R(a+5,k,a+8,k+3,c[2])
                R(8,373,247,389,c[4])
            else:
                R(0,359,255,388,c[3])
                for j in range(9):
                    cy=348-j*15;dx=45-j*3
                    R(115-dx//2,cy-17,115+dx//2,cy+1,c[4])
                    poly([(115-dx,cy-11),(115,cy-25),(115+dx,cy-11)],c[4])
                    R(111,cy-8,118,cy-2,c[2])
                R(114,189,116,215,c[4])
            T(128,431,193,47,sub,c[1],0,52)
            T(128,476,205,13,'Y O N G C H E N G    •    '+str(1+idx-64).zfill(2),c[1],2,16)
        elif idx<112:
            key,sub=STICKERS[idx-96];data[idx]=[key,sub]
            R(0,0,255,511,'#a42b21' if idx%3!=0 else '#19515a');R(13,12,242,499,None,'#fff3c0',6)
            for i,char in enumerate(key):
                T(128,41+(i+.5)*337/len(key),179,282/len(key),char,'#f9ebc2',3,205)
            R(34,389,221,393,'#fff3c0')
            T(128,444,173,59,sub,'#fff3c0',0,65)
        else:
            txt,sub,tag=PLACES[idx-112];data[idx]=[txt,sub,tag]
            R(0,0,255,511,'#245551' if idx%5!=1 else '#305775');R(9,9,246,502,None,'#ebdbad',3)
            C(128,102,61,None,'#ebdbad',4)
            for i in range(4):
                a=93+i*19
                R(a,144-i*23,a+12,149,'#e6cc91')
            T(128,212,193,66,txt,'#fff4da',0,79)
            T(128,300,187,56,sub,'#fff4da',0,63)
            R(32,354,224,355,'#ebdbad')
            T(128,405,184,37,tag,'#ffe8b7',0,49)
            T(128,466,172,16,'Y O N G C H E N G','#ffefdc',2,20)
    art.save(GAME/'assets/posters.png',compress_level=6)
    dump(ROOT/'01_reference'/'街头图文.json',data,True)
    print('图文',len(data))
if __name__=='__main__':posters()
