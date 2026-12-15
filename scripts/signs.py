"""New game lettering. Proprietary logos, real shop photos, phone numbers and vehicle plates are not used."""
from geo import *
from PIL import Image,ImageFont,ImageDraw
import random,functools
LIB=ROOT/'01_reference/library'
SHOP=('水煎包 胡辣汤 老街理发 粮油铺 小巷花店 城东书店 街角茶铺 手工馍店 棉麻衣坊 灯火面馆 '
 '沱河照相馆 新华文具 巷口超市 裁缝店 早点铺子 牛肉汤 老街豆花 大锅麻辣烫 青石杂货 绿叶果蔬 好味烧饼 '
 '四季鲜花 春和茶庄 老汤面 卷饼铺 许记凉皮 小桥美发 如意日杂 岁月照相 手工面皮 粉汤铺 西城百货 '
 '书香文具 永夏车行 水果大卖场 清凉刨冰 北巷裁缝 同心五金 老街副食 烤红薯 现磨豆浆 花房慢递 '
 '北门鞋铺 惠民粮油 铁锅炒菜 初夏衣橱 竹青小馆 手工水饺 老家烩面 电动车维修 小城茶饮 新潮服饰 '
 '月白窗帘 小巷发屋 故里书屋 麦田烘焙 邻里便利 南街花坊 光阴文具 牛肉水煎包 老店豆腐脑 家常菜馆 '
 '巷陌布艺 任记烧饼 巷尾馄饨 山野茶铺 双城眼镜 永兴副食 春雨服装 三餐小馆 柴火地锅鸡 '
 '百味凉菜 枫桥茶事 汤面馆 小时候零食 桃李烘焙 蓝天服饰 河畔咖啡 鲜切水果 花影衣舍 蛋糕坊 '
 '东方书舍 清风家居 薛湖水煎包 城南牛肉馆 五谷杂粮 向日葵花艺 百味馄饨 小城旧物 平安果业 '
 '新街鞋帽 港湾洗衣 巷子里 火烧夹馍 周末放映店 拾光童装 中原茶庄 香酥烧饼 稻香米行 五金水电 '
 '永兴家纺 春风文印 白露花房 清晨早点铺 城市台球 巷口熟食 石磨香油 果木烤鸭 麻酱面皮 健康路车行 荷塘月色 新城便利').split()
NAMES=['中原路','雪枫路','东方大道','欧亚路','永兴街','文化路','建设路','芒砀路','开源路','光明路','沱滨路','东环路','双湖大道','中原北路','百花路','僖山路','杭州路','苏州路','纬三路','磨山路','连栾线','淮海路','牌坊街','中山街','健康路','堤顶路','日月湖','沱河桥','人民广场','崇法寺塔','体育馆','护城河']
PINYIN=['ZHONGYUAN LU','XUEFENG LU','DONGFANG DADAO','OUYA LU','YONGXING JIE','WENHUA LU','JIANSHE LU','MANGDANG LU','KAIYUAN LU','GUANGMING LU','TUOBIN LU','DONGHUAN LU','SHUANGHU DADAO','ZHONGYUAN BEILU','BAIHUA LU','XISHAN LU','HANGZHOU LU','SUZHOU LU','WEISAN LU','MOSHAN LU','LIANLUAN XIAN','HUAIHAI LU','PAIFANG JIE','ZHONGSHAN JIE','JIANKANG LU','DIDING LU','RIYUE HU','TUOHE QIAO','RENMIN GUANGCHANG','CHONGFASI TA','TIYUGUAN','HUCHENG HE']
SPECIAL={112:'薛湖牛肉水煎包',113:'大锅麻辣烫',114:'冰镇酸梅汤',115:'糖炒栗子',116:'手工面皮',117:'刨冰  冷饮',118:'服装  百货',119:'老街照相馆',120:'小城理发',121:'手工烧饼',122:'早餐铺',123:'精品女装',124:'修车  补胎',125:'沱河鱼馆',126:'鲜花绿植',127:'小巷文具',
160:'老城  ←    →  新城',161:'↑  欧亚路     雪枫路  →',162:'东方大道  ↑    人民广场',163:'←  崇法寺塔     牌坊街  →',164:'←  老城区    东城区  ↑',165:'永 城    YONGCHENG',166:'↑  沱滨路     文化路  ←',167:'←  日月湖     永城体育馆  ↑',168:'沱河大桥',169:'连栾线   G311',170:'进入环岛  减速慢行',171:'慢行  注意行人',172:'城市公交',173:'沱滨水岸',174:'沱河公园',175:'步行街  请下车步行',176:'公共自行车',177:'便民服务',178:'停车区   P',179:'志愿服务站',180:'永城市人民政府',181:'永城体育馆',182:'人民广场',183:'崇法寺公园',184:'街 坊 牌',185:'新城   ⇄   高铁站',186:'崇 法 寺 塔',187:'日 月 湖',188:'水煎包',189:'淮 海 夜 市',190:'东方大道  市民广场',191:'雪枫路      永兴街',192:'永 城',193:'老 城',194:'新 城',195:'永城欢迎您',196:'醉美永城    诗意家园',197:'早安 · 永城',198:'街巷有味',199:'永城花开',200:'河南 · 永城',201:'一碗热汤  一份乡情',202:'平安出行   文明礼让',203:'夏日有风',204:'烟火老街',205:'市民书屋',206:'江淮之间 · 芒砀山下',207:'人在永城  遇见美好',208:'水岸  游戏体验区',209:'绿道  慢行',210:'禁止车辆入内',211:'水深危险  请勿靠近',212:'浮桥  →',213:'双城小站',214:'永城  记忆',215:'防滑慢行',216:'乡味',217:'早餐',218:'牌坊街',219:'沱河',220:'雪枫',221:'豆花',222:'凉皮',223:'茶',224:'服饰',225:'鲜花',226:'馄饨',227:'炒面',228:'鞋帽',229:'炸串',230:'水果',231:'冷饮',232:'热汤',233:'煎包',234:'小吃',235:'百货',236:'烧饼',237:'机修',238:'饭馆',239:'夜市',240:'YONGCHENG',241:'半城烟火   半城湖光',242:'永城双城',243:'石桥 · 夏夜',244:'双城漫游',245:'永兴路口',246:'老城 · 步行街',247:'雪枫路口',248:'永城旧梦',249:'林间小径',250:'水岸公园',251:'阅报栏',252:'公交站',253:'永城  01',254:'青石巷',255:'今日营业'}
ALL_SIGNS={**{i:SHOP[i%len(SHOP)] for i in range(112)},**{i+128:n for i,n in enumerate(NAMES)},**SPECIAL}
def road_label(name):
    return 128+NAMES.index(name) if name in NAMES else 165
@functools.lru_cache(maxsize=680)
def face(sz,style=0):
    f=ImageFont.truetype(str(LIB/('MaShanZheng-Regular.ttf' if style==1 else 'NotoSansSC[wght].ttf')),int(sz))
    if style!=1:f.set_variation_by_axes([700 if style==0 else 450 if style==2 else 860])
    return f
def label(d,x,y,w,h,s,color,style=0,sz=76,stroke=0,ink=None):
    f=face(sz,style)
    r=d.textbbox((0,0),s,font=f,stroke_width=stroke);rw=r[2]-r[0];rh=r[3]-r[1]
    k=min(w/max(1,rw),h/max(1,rh),1.4)
    f=face(max(6,round(sz*k)),style)
    r=d.textbbox((0,0),s,font=f,stroke_width=stroke)
    d.text((round(x-(r[0]+r[2])*.5),round(y-(r[1]+r[3])*.5)),s,font=f,fill=color,stroke_width=stroke,stroke_fill=ink or color)
PALETTE=[('382a25','f7d190'),('991d1f','fff2ce'),('e9e1c9','5f3422'),('16484a','f7dfa5'),('2e3c37','ece3c7'),('732e28','fed991'),('e6e4dc','232a2d'),('1f3040','faf7eb'),('c43725','ffe1a1'),('202429','f2d184'),('ded3b9','343936'),('355574','e7ecdd'),('8d4429','ebe4cc'),('1c4d64','f7ecd8'),('512f32','e2be87'),('923925','fffed7'),('dca64d','582a19'),('ebdfd5','823b28')]
def main():
    art=Image.new('RGB',(4096,4096),'#263033')
    d=ImageDraw.Draw(art)
    for i,s in ALL_SIGNS.items():
        x=i%8*512;y=i//8*128
        rng=random.Random(4321+i)
        st=rng.randint(0,6)
        base,letter=rng.choice(PALETTE)
        fontstyle=rng.choice((0,0,1,1,3))
        def rect(x1,y1,x2,y2,fill=None,out=None,w=1):d.rectangle((x+x1,y+y1,x+x2,y+y2),fill=fill,outline=out,width=w)
        def text(cx,cy,w,h,msg,c,style=0,sz=80,stroke=0,ink=None):label(d,x+cx,y+cy,w,h,msg,c,style,sz,stroke,ink)
        if i<128:
            if 112<=i<118:base,letter=rng.choice([('ab3020','ffedbb'),('ebbd65','5b281c'),('90301e','ffcd63')]);fontstyle=1;st=0
            rect(0,0,511,127,'#'+base)
            if st==0:
                rect(11,9,500,118,None,'#'+letter,2);rect(15,13,496,114,None,'#'+letter,1)
                for ox in [17,476]:
                    for oy in [15,94]:
                        rect(ox,oy,ox+19,oy+17,None,'#'+letter,2);rect(ox+6,oy+5,ox+12,oy+12,'#'+letter)
                text(256,62,405,78,s,'#'+letter,fontstyle)
            elif st in (1,2):
                d.ellipse((x+24,y+20,x+111,y+107),fill='#'+letter)
                text(67,62,63,67,s[0],'#'+base,1)
                text(304,61,346,86,s,'#'+letter,fontstyle)
            elif st in (3,4):
                text(256,48,432,63,s,'#'+letter,fontstyle)
                text(255,99,295,18,('Y O N G C H E N G   •   '+('S T O R E' if st==4 else 'L I F E')),'#'+letter,2,18)
                rect(34,99,110,100,'#'+letter);rect(401,99,477,100,'#'+letter)
            else:
                rect(5,5,506,10,'#'+letter);rect(5,118,506,123,'#'+letter)
                text(256,62,452,84,s,'#'+letter,fontstyle)
        elif i<160:
            rect(0,0,511,127,'#145692')
            rect(5,5,506,122,None,'#edf5e7',3)
            rect(7,8,69,119,'#e8f1e1');rect(442,8,504,119,'#e8f1e1')
            text(38,61,47,51,'西' if i%3!=1 else '南','#175083',0)
            text(472,61,47,51,'东' if i%3!=1 else '北','#175083')
            text(256,48,344,65,' '.join(s),'#ffffff')
            text(256,96,343,23,PINYIN[i-128],'#f7fcf8',2,24)
        elif i==185:
            rect(0,0,511,127,'#195899')
            text(256,61,488,98,s,'#f1f5ff',0,88)
        elif i==184:
            rect(0,0,511,127,'#c5b193');rect(6,6,505,121,None,'#726148',4);rect(14,14,497,113,None,'#93866c',2)
            text(256,61,426,91,'街  坊  牌','#423129',1,97,1)
        elif i in (180,181,182,183,186,187):
            rect(0,0,511,127,'#574737' if i!=180 else '#c5bba4')
            text(256,64,473,90,s,'#ebca81' if i!=180 else '#8f2920',1 if i!=180 else 0)
        elif i==246:
            rect(0,0,511,127,'#215986')
            rect(5,5,506,122,None,'#f1f1ea',2)
            text(256,62,468,88,s,'#fbf7e5',0,88)
        elif i==192:
            rect(0,0,511,127,'#c6c0b0')
            rect(5,5,506,122,None,'#aba797',3)
            text(256,65,381,108,s,'#383631',1,108)
        elif i<180 or i in (190,191,202,208,209,210,211,212,215):
            rect(0,0,511,127,'#176494' if i<165 or i in (169,172,178,191) else '#176354' if i not in (175,210,211) else '#a73725')
            rect(9,8,502,119,None,'#f1f3e8',3)
            text(256,62,459,85,s,'#f6f6eb')
        else:
            rect(0,0,511,127,'#'+base)
            rect(10,10,501,117,None,'#'+letter,2)
            text(256,63,458,88,s,'#'+letter,fontstyle)
    art.save(GAME/'assets/lettering.png',compress_level=5)
    dump(ROOT/'01_reference'/'店招文字.json',ALL_SIGNS,True)
    print('Sign atlas',len(ALL_SIGNS),'legends')
if __name__=='__main__':main()
