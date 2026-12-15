"""Build temporary inspection grids from local Cycles and game QA outputs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,sys,json
root=Path(__file__).resolve().parents[1]
view=root/'05_review/机位'
qa=Path(os.environ['APPDATA'])/'Yongcheng/TwinTown/QA_01'
source=sys.argv[1]
start=int(sys.argv[2]) if len(sys.argv)>2 else 0
count=int(sys.argv[3]) if len(sys.argv)>3 else 6
w=int(sys.argv[4]) if len(sys.argv)>4 else 370
h=round(w*9/16)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
if source=='compare':
    ids=json.loads((view/'cameras.json').read_text('utf8'))
    columns=4
    grid=[]
    for row in ids[start:start+count]:
        ident=row['id']
        grid.extend((view/folder/(ident+'_'+mode+'.png'),ident+' '+(folder if i else row['title'])) for i,(mode,folder) in enumerate([('day','游戏'),('day','Blender'),('dusk','游戏'),('dusk','Blender')]))
else:
    columns=3
    shots=Path(source) if Path(source).is_dir() else qa/source
    vals=sorted([x for x in shots.glob('*') if x.suffix in ('.jpg','.png')])
    grid=[(f,f.stem) for f in vals[start:start+count]]
if not grid:raise ValueError('missing grid')
img=Image.new('RGB',(w*columns,(h+26)*((len(grid)+columns-1)//columns)),(21,34,34))
draw=ImageDraw.Draw(img)
for n,(path,label) in enumerate(grid):
    x=n%columns*w
    y=n//columns*(h+26)
    if path.is_file():
        with Image.open(path) as shot:
            shot.thumbnail((w,h),Image.Resampling.LANCZOS)
            img.paste(shot,(x,y+26))
    draw.text((x+9,y),label,font=font,fill=(239,233,204))
img.save(root/f'work/shots/check_{start}.jpg',quality=93,subsampling=0)

