using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;

namespace Yongcheng {
    sealed partial class Menu {
        static readonly Color Ivory=Color.FromArgb(254,251,240), Gold=Color.FromArgb(255,192,66),
            Ash=Color.FromArgb(221,224,216), Ink=Color.FromArgb(10,15,17);
        const string Zh="Microsoft YaHei", Latin="Segoe UI";
        static Color Alpha(Color c,float a) {return Color.FromArgb((int)(Sat(a)*255),c.R,c.G,c.B);}
        static void Line(Graphics g,Color c,float w,float x,float y,float x2,float y2) {
            using(Pen p=new Pen(c,w)) g.DrawLine(p,x,y,x2,y2);
        }
        static void Polygon(Graphics g,Color c,params float[] xy) {
            PointF[] points=new PointF[xy.Length/2];
            for(int i=0;i<points.Length;i++) points[i]=new PointF(xy[i*2],xy[i*2+1]);
            using(SolidBrush b=new SolidBrush(c)) g.FillPolygon(b,points);
        }
        static void TextAt(Graphics g,string s,float x,float centerY,float size,Color c,
            bool bold=false,string family=Zh,bool right=false,float tracking=0) {
            if(c.A==0) return;
            using(Font f=new Font(family,size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
            using(Brush b=new SolidBrush(c))
            using(StringFormat fmt=(StringFormat)StringFormat.GenericTypographic.Clone()) {
                fmt.FormatFlags|=StringFormatFlags.NoWrap|StringFormatFlags.MeasureTrailingSpaces;
                fmt.LineAlignment=StringAlignment.Center;
                if(tracking==0) {
                    if(right) fmt.Alignment=StringAlignment.Far;
                    g.DrawString(s,f,b,new PointF(x,centerY),fmt);
                } else {
                    foreach(char ch in s) {
                        string t=ch.ToString();
                        g.DrawString(t,f,b,new PointF(x,centerY),fmt);
                        x+=g.MeasureString(t,f,1000,fmt).Width+tracking;
                    }
                }
            }
        }
        static void Wash(Graphics g, RectangleF r, bool vertical, Color c, float[] pos, float[] density) {
            ColorBlend blend=new ColorBlend();
            Color[] colors=new Color[pos.Length];
            for(int i=0;i<colors.Length;++i) colors[i]=Alpha(c,density[i]);
            blend.Colors=colors; blend.Positions=pos;
            using(LinearGradientBrush b=new LinearGradientBrush(r,c,c,vertical?90f:0f)) { b.WrapMode=WrapMode.TileFlipXY;
                b.InterpolationColors=blend;
                g.FillRectangle(b,r);
            }
        }
        static void Chevron(Graphics g,float x,float y,float w,float h,int direction,Color c,float stroke) {
            PointF[] v={new PointF(x-direction*w*.5f,y-h*.5f),new PointF(x+direction*w*.5f,y),
                new PointF(x-direction*w*.5f,y+h*.5f)};
            using(Pen p=new Pen(c,stroke)) {p.LineJoin=LineJoin.Miter;g.DrawLines(p,v);}
        }
        // The sloping paired strokes echo the two streets on the application icon.
        static void Mark(Graphics g,float x,float y,float d) {
            GraphicsState st=g.Save();
            g.TranslateTransform(x,y);
            g.ScaleTransform(d/64,d/64);
            Polygon(g,Gold,0,53,16,11,36,11,29,29,22,29,13,53);
            Polygon(g,Ivory,20,53,28,35,35,35,44,11,57,11,41,53);
            g.Restore(st);
        }
        static void Title(Graphics g) {
            Mark(g,101,58,62);
            TextAt(g,"YONGCHENG",176,88,24,Ivory,true,Latin,false,6);
            Line(g,Alpha(Ivory,.45f),2,421,76,413,101);
            TextAt(g,"04",441,87,25,Gold,true,Latin,false,3);
            using(GraphicsPath type=new GraphicsPath())
            using(Font f=new Font(Zh,114,FontStyle.Bold,GraphicsUnit.Pixel))
            using(StringFormat fmt=StringFormat.GenericTypographic) {
                type.AddString("永城双城",f.FontFamily,(int)FontStyle.Bold,114,new PointF(0,0),fmt);
                RectangleF bounds=type.GetBounds();
                using(Matrix m=new Matrix(.985f,0,-.11f,1f,112-bounds.Left+bounds.Top*.11f,175-bounds.Top))
                    type.Transform(m);
                using(Pen p=new Pen(Ivory,3.8f))
                using(Brush b=new SolidBrush(Ivory)) {p.LineJoin=LineJoin.Bevel; g.DrawPath(p,type); g.FillPath(b,type);}
            }
            TextAt(g,"老城与新城",108,329,28,Ash,false,Zh,false,14);
            Line(g,Alpha(Ivory,.38f),1.5f,342,329,542,329);
        }
        // Broken dry paint flecks, generated with a stable seed. No bitmap art dependencies.
        static void Sweep(Graphics g,float y,float length,float t) {
            if(t<=0) return;
            GraphicsState st=g.Save();
            g.TranslateTransform(91,y); g.RotateTransform(-1.9f);
            g.SetClip(new RectangleF(-43,-55,(length+43)*t,77));
            Polygon(g,Alpha(Ivory,.8f*t),-10,-8,length*.44f,-13,length*.9f,-9,length,-8,length*.57f,-7,
                length*.36f,-2,2,7,-21,6);
            var random=new Random(57);
            for(int k=0;k<102;k++) {
                float sx=(float)random.NextDouble()*(length+20)-24;
                float h=(float)random.NextDouble()*14-9-11*sx/length;
                float w=(float)random.NextDouble()*length*.23f+2;
                Line(g,Alpha(Ivory,t*(.23f+.59f*(float)random.NextDouble())),.6f+(float)random.NextDouble()*1.8f,sx,h,sx+w,h-w*.038f);
            }
            g.Restore(st);
        }
        void Row(Graphics g, Item id, string caption,float size, float length) {
            int i=(int)id;
            float y=Rows[i], f=Ease(focus[i]);
            bool on=EnabledFor(id);
            bool down=id==pressed||id==released;
            float shift=down?2:8*f, dy=down?3:0;
            float luminance=on?(.84f+.16f*f):.35f;
            Color fg=Alpha(f>.25f?Ivory:Ash,luminance);
            if(down&&on) fg=Gold;
            if(id!=Item.Start && (i==0||focus[i-1]<.1f)) Line(g,Alpha(Ivory,.19f),1.3f,109,y-53,520,y-53);
            if(f>0) {
                float x=76-13*f;
                Chevron(g,x-8,y,10,26,1,Alpha(Gold,luminance*f*.44f),5);
                Chevron(g,x+5,y,10,26,1,Alpha(Gold,luminance*f),5);
                Sweep(g,y+size*.73f+(id==Item.Start?10f:18f),length,f*(on?1:.38f));
            }
            TextAt(g,caption,106+shift,y+dy,size,fg,id==Item.Start||f>.42f,Zh,false,id==Item.Start?3:5);
            if(id==Item.Quality) {
                float x=360+shift;
                Color mark=Alpha(on?Gold:Ash,luminance);
                if(change>0) TextAt(g,Names[lastPreset],x-38,y-9*(1-change),36,Alpha(mark,change*luminance),true,Zh,false,3);
                TextAt(g,Names[preset],x-38,y+dy+11*change,36,Alpha(mark,(1-change)*luminance),true,Zh,false,3);
                Chevron(g,x-78-5*f,y,10,20,-1,fg,3);
                Chevron(g,x+77+5*f,y,10,20,1,fg,3);
            } else if(id==Item.Guide||id==Item.Classic) {
                float x=108+shift+caption.Length*(size+5)+24;
                Line(g,fg,2.5f,x,y+8,x+17,y-9);
                Line(g,fg,2.5f,x+2,y-9,x+17,y-9);
                Line(g,fg,2.5f,x+17,y-10,x+17,y+6);
            }
        }
        void WindowButtons(Graphics g) {
            for(int i=0;i<2;i++) {
                Item id=(Item)((int)Item.Minimize+i);
                float t=Ease(focus[(int)id]),x=RightEdge-139+i*80, y=52+(id==pressed?4:0);
                Color c=Alpha(t>0?Gold:Ivory,.86f+.14f*t);
                float h=11+2*t;
                if(i==0) Line(g,c,3,x-h,y+5,x+h,y+5);
                else {
                    Line(g,c,3,x-h,y-h,x+h,y+h);
                    Line(g,c,3,x+h,y-h,x-h,y+h);
                }
                if(t>0) Line(g,Alpha(Gold,t),3,x-19,y+28,x-19+38*t,y+28);
            }
        }
        void Footer(Graphics g) {
            float bottom=BottomEdge;
            float y=bottom-75;
            int units=Math.Min((screenWork.Width-32)/16,(screenWork.Height-64)/9);
            units=Math.Max(32,units-units%2);
            int target=preset==2?120:Math.Min(units,preset==1?100:80);
            string mode=(target*16)+" × "+(target*9)+(preset==2?"   全屏":"   窗口");
            string note=message;
            if(note=="") {
                if(!hasGame) note="未找到 Yigao.exe，请完整解压游戏。";
                else if(!hasGuide) note="未找到同目录下的玩法说明.txt。";
                else if(current==Item.Quality) note=Names[preset]+"    /    "+mode;
                else if(current==Item.Classic) note="启动独立的第三版，画质选项仅适用于第四版。";
                else if(current==Item.Guide) note="打开玩法说明.txt";
                else if(current==Item.Start) note=launched?"游戏启动中…":"";
            }
            if(note!="") TextAt(g,note,109,y-100,25,Gold,false);
            Line(g,Alpha(Ivory,.33f),1.3f,110,y-46,RightEdge-109,y-46);
            Line(g,Gold,3.2f,110,y-46,161,y-46);
            if(!controller) {
                string[] keys={ "WASD","左 Shift","空格","F","M" };
                string[] acts={ "移动","小跑","跳跃","上下车","地图" };
                float[] xp={ 109,298,493,654,821 };
                float[] dx={ 90,103,63,31,41 };
                for(int i=0;i<keys.Length;++i) {
                    TextAt(g,keys[i],xp[i],y,24,Gold,true,i==0||i>=3?Latin:Zh);
                    TextAt(g,acts[i],xp[i]+dx[i],y,24,Ash);
                }
                TextAt(g,"↑ ↓  选择       ← →  画质       Enter  确认       Esc  退出",RightEdge-109,y,23,Ivory,false,Zh,true);
            } else {
                TextAt(g,"左摇杆  移动        右摇杆  视角        X  上下车",109,y,25,Ivory);
                TextAt(g,"方向键  选择与调节画质        A  确认        B  退出",RightEdge-109,y,24,Ivory,false,Zh,true);
            }
        }
        void PaintScene(Graphics g) {
            g.Clear(Ink);
            g.SmoothingMode=SmoothingMode.AntiAlias;
            g.PixelOffsetMode=PixelOffsetMode.HighQuality;
            g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            g.ScaleTransform(ScaleFactor,ScaleFactor);
            float w=RightEdge,h=BottomEdge;
            float sweep=1-Ease(appear);
            if(scene!=null) {
                float fit=Math.Max(w/scene.Width,h/scene.Height)*(1+.012f*sweep);
                float dw=scene.Width*fit,dh=scene.Height*fit;
                g.InterpolationMode=InterpolationMode.HighQualityBilinear;
                g.DrawImage(scene,(w-dw)/2-1,(h-dh)/2-1,dw+2,dh+2);
            } else {
                using(Pen pen=new Pen(Color.FromArgb(23,31,33),17))
                    for(int i=1250;i<w+1000;i+=53) g.DrawLine(pen,i,0,i-550,h);
                Mark(g,w-786,h*.5f-233,476);
            }
            Wash(g,new RectangleF(-1,-1,1050,h+2),false,Ink,
                new float[]{0,.15f,.36f,.56f,.78f,1},new float[]{.93f,.84f,.71f,.46f,.14f,0});
            Wash(g,new RectangleF(-1,-1,w+2,224),true,Ink,
                new float[]{0,.27f,1},new float[]{.56f,.33f,0});
            Wash(g,new RectangleF(-1,h-312,w+2,314),true,Ink,
                new float[]{0,.31f,.61f,1},new float[]{0,.29f,.74f,.97f});
            GraphicsState st=g.Save();
            g.TranslateTransform(-27*sweep,Offset);
            Title(g);
            Row(g,Item.Start,"开始游戏",62,407);
            Row(g,Item.Quality,"画质",40,430);
            Row(g,Item.Guide,"玩法说明",40,325);
            if(hasClassic) Row(g,Item.Classic,"经典版",30,261);
            g.Restore(st);
            Footer(g);
            WindowButtons(g);
            if(sweep>0||fadeOut>0)
                using(SolidBrush b=new SolidBrush(Alpha(Ink,Math.Max(sweep,fadeOut)))) g.FillRectangle(b,-1,-1,w+2,h+2);
        }
    }
}
