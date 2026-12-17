// 《永城双城》 Windows launcher. No third-party runtime, installer or network calls.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyTitle("永城双城")]
[assembly: System.Reflection.AssemblyProduct("永城 · 老城与新城")]
[assembly: System.Reflection.AssemblyVersion("4.0.0.0")]
[assembly: System.Runtime.Versioning.TargetFramework(".NETFramework,Version=v4.8")]

namespace Yongcheng {
    enum Item { Start, Quality, Guide, Classic, Minimize, Quit, None }
    enum Cue { Focus, Change, Confirm, Back, Error, Open, Close }

    static class Program {
        // Only these fixed arguments ever reach a game executable.
        public static string Arguments(int preset, Size work) {
            int width = preset == 0 ? 1280 : preset == 1 ? 1600 : 1920;
            int height = width * 9 / 16;
            if (preset != 2 && work.Width > 0 && work.Height > 0) {
                int units = Math.Min((work.Width - 32) / 16, (work.Height - 64) / 9);
                units = Math.Max(32, units - units % 2);
                width = Math.Min(width, units * 16);
                height = width * 9 / 16;
            }
            string cmd = preset == 0 ? "67,r.Shadow.Virtual.ResolutionLodBiasDirectional 1,r.MotionBlurQuality 0" :
                preset == 1 ? "80" : "100";
            return String.Format(System.Globalization.CultureInfo.InvariantCulture,
                "-NoSplash -NoScreenMessages {0} -ResX={1} -ResY={2} -ExecCmds=\"r.ScreenPercentage {3}\"",
                preset == 2 ? "-fullscreen" : "-windowed", width, height, cmd);
        }

        [STAThread] static int Main(string[] args) {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            if (args.Length == 0) {
                using (Menu m = new Menu(null)) Application.Run(m);
                return 0;
            }
            // Headless rendering deliberately has no path to any launch or shell action.
            if (args.Length < 2 || args[0] != "-preview" || !Path.IsPathRooted(args[1])
                || !String.Equals(Path.GetExtension(args[1]), ".png", StringComparison.OrdinalIgnoreCase)) return 2;
            try {
                using (Menu m = new Menu(args)) m.Export(args[1]);
                return 0;
            } catch (Exception) { return 3; }
        }
    }

    // Original mono UI cues, generated at startup. Keep the memory pinned for asynchronous WinMM playback.
    sealed class Sound : IDisposable {
        [DllImport("winmm.dll", EntryPoint="PlaySoundW", SetLastError=false)]
        static extern bool PlaySound(IntPtr bytes, IntPtr module, uint flags);
        readonly GCHandle[] buffers = new GCHandle[7];
        readonly Stopwatch elapsed = Stopwatch.StartNew();
        public Sound() {
            for (int j=0; j<buffers.Length; ++j)
                buffers[j]=GCHandle.Alloc(Tone(j), GCHandleType.Pinned);
        }
        static byte[] Tone(int id) {
            int[] duration = { 30, 54, 102, 77, 104, 146, 116 };
            int[] hz = { 690, 536, 305, 386, 144, 184, 212 };
            int rate=22050, n=rate*duration[id]/1000;
            Random r=new Random(132+id);
            using (MemoryStream stream=new MemoryStream())
            using (BinaryWriter w=new BinaryWriter(stream)) {
                w.Write(0x46464952); w.Write(36+n*2); w.Write(0x45564157); w.Write(0x20746D66);
                w.Write(16); w.Write((short)1); w.Write((short)1); w.Write(rate); w.Write(rate*2);
                w.Write((short)2); w.Write((short)16); w.Write(0x61746164); w.Write(n*2);
                double noise=0, phase=0;
                for(int i=0;i<n;++i) {
                    double p=(double)i/n, k=(id == 3 || id == 6 || id == 4) ? 1-p*.56 : .84+p*.6;
                    phase+=6.283185*hz[id]*k/rate;
                    noise=.79*noise+.21*(r.NextDouble()*2-1);
                    double wave=Math.Sin(phase)+.28*Math.Sin(phase*1.51);
                    double env=Math.Min(1.0,p*12)*(1.0-p)*Math.Exp(-p*3.5);
                    if(id>=5) { wave=.32*wave+2.4*noise; env=Math.Sin(p*Math.PI); }
                    if(id==4) wave*=.7+.3*Math.Cos(p*18);
                    w.Write((short)((id==0?850:2050)*env*(wave+noise*.57)));
                }
                return stream.ToArray();
            }
        }
        public void Play(Cue cue) {
            if(cue==Cue.Focus && elapsed.ElapsedMilliseconds < 60) return;
            elapsed.Restart();
            try { PlaySound(buffers[(int)cue].AddrOfPinnedObject(),IntPtr.Zero,7); } catch (DllNotFoundException) {}
        }
        public void Dispose() {
            try { PlaySound(IntPtr.Zero,IntPtr.Zero,0); } catch (DllNotFoundException) {}
            foreach(GCHandle h in buffers) if(h.IsAllocated) h.Free();
        }
    }

    sealed partial class Menu : Form {
        readonly string root = AppDomain.CurrentDomain.BaseDirectory;
        readonly string game, doc, classic;
        readonly bool preview, hasClassic, hasGame, hasGuide;
        readonly Bitmap scene;
        readonly Sound audio;
        readonly Timer timer = new Timer();
        readonly Stopwatch time = Stopwatch.StartNew();
        readonly float[] focus = new float[(int)Item.None];
        readonly Size screenWork;
        Item current=Item.Start, pressed=Item.None, released=Item.None;
        int preset=1, lastPreset=1;
        long lastTick, closingAt=-1, releasedAt=-1000, changedAt=-1000, warningAt=-10000;
        bool launched, controller;
        float appear, fadeOut, change;
        string message="";
        static readonly string[] Names = { "流畅", "标准", "精细" };

        static string Find(string[] args,string opt,string fallback) {
            int i=Array.IndexOf(args,opt);
            return i<0 || i+1>=args.Length ? fallback : args[i+1];
        }
        static Bitmap LoadScene(string path) {
            if(!File.Exists(path)) return null;
            try {
                using(Image img = Image.FromFile(path)) {
                    if(img.Width<16 || img.Height<16) return null;
                    float scale=Math.Min(1f, Math.Min(2560f/img.Width,1600f/img.Height));
                    Bitmap b=new Bitmap((int)Math.Max(1,img.Width*scale),(int)Math.Max(1,img.Height*scale),PixelFormat.Format24bppRgb);
                    using(Graphics g=Graphics.FromImage(b)) {
                        g.InterpolationMode=InterpolationMode.HighQualityBicubic;
                        g.DrawImage(img,0,0,b.Width,b.Height);
                    }
                    return b;
                }
            } catch(Exception) { return null; }
        }
        public Menu(string[] args) {
            preview=args!=null;
            game=Path.Combine(root,"Yigao.exe");
            doc=Path.Combine(root,"玩法说明.txt");
            classic=Path.GetFullPath(Path.Combine(root,@"..\Windows_3.0.0\Yongcheng.exe"));
            string cover=Path.Combine(root,"封面.png");
            if(preview) cover=Find(args,"-cover",cover);
            scene=LoadScene(cover);
            hasGame=preview ? Array.IndexOf(args,"-disabled")<0 : File.Exists(game);
            hasGuide=preview ? Array.IndexOf(args,"-nodoc")<0 : File.Exists(doc);
            hasClassic=File.Exists(classic) || (preview && Array.IndexOf(args,"-classic")>=0);
            Text="永城双城";
            AutoScaleMode=AutoScaleMode.None;
            FormBorderStyle=FormBorderStyle.None;
            BackColor=Color.FromArgb(15,19,21);
            StartPosition=FormStartPosition.Manual;
            DoubleBuffered=true;
            SetStyle(ControlStyles.AllPaintingInWmPaint|ControlStyles.UserPaint|ControlStyles.OptimizedDoubleBuffer,true);
            if(preview) {
                screenWork=new Size(1920,1040);
                int width=1920,height=1080;
                string[] sz=Find(args,"-size","1920x1080").Split('x');
                if(sz.Length!=2||!int.TryParse(sz[0],out width)||!int.TryParse(sz[1],out height)||width<640||height<360||width>3840||height>2160)
                    throw new ArgumentException();
                ClientSize=new Size(width,height);
                Enum.TryParse<Item>(Find(args,"-focus","Start"),true,out current);
                if(current<Item.Start||current>=Item.None) current=Item.Start;
                if(Array.IndexOf(args,"-press")>=0) pressed=current;
                if(Array.IndexOf(args,"-pad")>=0) controller=true;
                preset=lastPreset=Math.Min(2,Math.Max(0,int.Parse(Find(args,"-preset","1"))));
                appear=Array.IndexOf(args,"-transition")>=0 ? .54f : 1;
                focus[(int)current]=1;
                return;
            }
            Rectangle r=Screen.FromPoint(Cursor.Position).WorkingArea;
            screenWork=r.Size;
            int unit=Math.Max(25, Math.Min(100, (int)Math.Min(r.Width*.85/16, r.Height*.86/9)));
            ClientSize=new Size(16*unit,9*unit);
            Location=new Point(r.X+(r.Width-Width)/2,r.Y+(r.Height-Height)/2);
            Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            audio=new Sound();
            timer.Tick+=Tick;
            Shown+=delegate {
                audio.Play(Cue.Open);
                time.Restart();
                timer.Interval=16;
                timer.Start();
            };
        }
        public void Export(string path) {
            if(!preview) throw new InvalidOperationException();
            using(Bitmap bitmap=new Bitmap(ClientSize.Width,ClientSize.Height,PixelFormat.Format24bppRgb)) {
                using(Graphics g=Graphics.FromImage(bitmap)) PaintScene(g);
                bitmap.Save(path,ImageFormat.Png);
            }
        }
        protected override void Dispose(bool disposing) {
            if(disposing) {
                timer.Dispose();
                if(audio!=null) audio.Dispose();
                if(scene!=null) scene.Dispose();
            }
            base.Dispose(disposing);
        }
        static float Sat(float v) {return Math.Max(0,Math.Min(1,v));}
        static float Ease(float v) {return 1-(1-v)*(1-v)*(1-v);}
        bool EnabledFor(Item m) {
            if(m==Item.Start||m==Item.Quality) return hasGame;
            if(m==Item.Guide) return hasGuide;
            if(m==Item.Classic) return hasClassic;
            return m!=Item.None;
        }
        void Tick(object sender, EventArgs e) {
            long now=time.ElapsedMilliseconds;
            if(closingAt>=0 && now-closingAt>=145) { timer.Stop(); Close(); return; }
            if(closingAt<0 && ContainsFocus) Poll(now);
            bool repaint=appear<1 || closingAt>=0 || now-releasedAt<120 || now-changedAt<210;
            if(now-releasedAt>90 && released!=Item.None) { released=Item.None; repaint=true; }
            if(message.Length>0 && now-warningAt>4500) { message=""; repaint=true; }
            appear=Sat(now/290f);
            fadeOut=closingAt<0 ? 0 : Sat((now-closingAt)/145f);
            change=1-Sat((now-changedAt)/150f);
            float dt=Math.Min(33,now-lastTick);
            lastTick=now;
            for(int i=0;i<focus.Length;i++) {
                float f=Sat(focus[i]+(i==(int)current ? dt/100f : -dt/80f));
                repaint|=f!=focus[i]; focus[i]=f;
            }
            if(repaint) Invalidate();
            int ms=repaint?16:hasPad?24:50;
            if(timer.Interval!=ms) timer.Interval=ms;
        }
        void SelectItem(Item id) {
            if(closingAt>=0||id==current||id==Item.None) return;
            current=id;
            audio.Play(Cue.Focus); Invalidate(); timer.Interval=16;
        }
        void Navigate(int d) {
            int n=hasClassic?4:3;
            int i=current>=Item.Minimize?(d>0?0:n-1):((int)current+d+n)%n;
            SelectItem((Item)i);
        }
        void Warn(string reason) {
            warningAt=time.ElapsedMilliseconds;
            message=reason; audio.Play(Cue.Error);
            Invalidate();
        }
        void Adjust(int direction) {
            if(!hasGame) { Warn("缺少 Yigao.exe，请完整解压游戏。"); return; }
            SelectItem(Item.Quality);
            changedAt=time.ElapsedMilliseconds;
            lastPreset=preset;
            preset=(preset+direction+3)%3;
            audio.Play(Cue.Change);
            Invalidate(); timer.Interval=16;
        }
        void Finish(bool success) {
            if(closingAt>=0) return;
            launched=success;
            closingAt=time.ElapsedMilliseconds;
            audio.Play(success?Cue.Confirm:Cue.Close);
            Invalidate(); timer.Interval=16;
        }
        void InvokeItem(Item id,int delta) {
            if(preview||closingAt>=0||id==Item.None) return;
            released=id; releasedAt=time.ElapsedMilliseconds;
            timer.Interval=16;
            if(!EnabledFor(id)) {
                Warn(id==Item.Guide ? "未找到同目录下的玩法说明.txt。" : "缺少游戏文件，请完整解压游戏。");
                return;
            }
            if(id==Item.Quality) { Adjust(delta); return; }
            if(id==Item.Minimize) { audio.Play(Cue.Back); WindowState=FormWindowState.Minimized; return; }
            if(id==Item.Quit) { Finish(false); return; }
            try {
                if(id==Item.Guide) {
                    using(Process text=Process.Start(new ProcessStartInfo(doc){WorkingDirectory=root,UseShellExecute=true})) {}
                    audio.Play(Cue.Confirm); return;
                }
                string exe=id==Item.Classic ? classic : game;
                string args=id==Item.Classic ? "" : Program.Arguments(preset, Screen.FromControl(this).WorkingArea.Size);
                using(Process proc=Process.Start(new ProcessStartInfo(exe,args) {
                    WorkingDirectory=Path.GetDirectoryName(exe),UseShellExecute=false
                })) {
                    if(proc==null) throw new InvalidOperationException();
                }
                Finish(true);
            } catch(Exception) {
                Warn(id==Item.Guide ? "无法打开玩法说明，请检查文本文件关联。" :
                    "无法启动 "+Path.GetFileName(id==Item.Classic?classic:game)+"，请检查游戏目录是否完整。");
            }
        }

        // Window and navigation. Inactive windows never consume controller input.
        [DllImport("user32.dll")] static extern bool ReleaseCapture();
        [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h,int msg,IntPtr w,IntPtr l);
        [StructLayout(LayoutKind.Sequential)]
        struct PadState {
            public uint Packet;
            public ushort Buttons;
            public byte TL,TR;
            public short LX,LY,RX,RY;
        }
        [DllImport("xinput1_4.dll")] static extern uint XInputGetState(uint n,out PadState state);
        int previous=0;
        bool hasPad,noApi;
        long nextProbe=0;
        void Poll(long now) {
            if(noApi || now<nextProbe) return;
            PadState p;
            try {
                if(XInputGetState(0,out p)!=0) {
                    if(hasPad) Invalidate();
                    hasPad=false; previous=0; nextProbe=now+1000; return;
                }
            } catch(DllNotFoundException) { noApi=true; return; }
              catch(EntryPointNotFoundException) { noApi=true; return; }
            hasPad=true;
            int nowKeys=p.Buttons | (p.LY>18200?1:p.LY< -18200?2:0) | (p.LX< -18200?4:p.LX>18200?8:0);
            int hit=nowKeys&~previous; previous=nowKeys;
            if(hit==0) return;
            controller=true;
            if((hit&0x2000)!=0) Finish(false);
            else if((hit&1)!=0) Navigate(-1);
            else if((hit&2)!=0) Navigate(1);
            else if((hit&4)!=0) Adjust(-1);
            else if((hit&8)!=0) Adjust(1);
            else if((hit&0x1000)!=0) InvokeItem(current,1);
            else if((hit&0x10)!=0) InvokeItem(Item.Start,1);
            Invalidate();
        }
        protected override bool ProcessCmdKey(ref Message m,Keys data) {
            if(closingAt>=0) return true;
            controller=false;
            bool repeat=(m.LParam.ToInt64() & (1L<<30))!=0;
            switch(data) {
                case Keys.Up: case Keys.W: case Keys.Tab | Keys.Shift: Navigate(-1); return true;
                case Keys.Down: case Keys.S: case Keys.Tab: Navigate(1); return true;
                case Keys.Left: case Keys.A: Adjust(-1); return true;
                case Keys.Right: case Keys.D: Adjust(1); return true;
                case Keys.Space: case Keys.Enter: if(!repeat) InvokeItem(current,1); return true;
                case Keys.Escape: case Keys.Alt | Keys.F4: Finish(false); return true;
                default: return base.ProcessCmdKey(ref m,data);
            }
        }
        float ScaleFactor { get { return Math.Min(ClientSize.Width/1920f,ClientSize.Height/1080f); } }
        float RightEdge { get {return ClientSize.Width/ScaleFactor;} }
        float BottomEdge { get {return ClientSize.Height/ScaleFactor;} }
        float Offset { get {return (BottomEdge-1080)*.42f;} }
        static readonly float[] Rows = {452,575,683,787};
        Item Hit(Point mouse) {
            float x=mouse.X/ScaleFactor, y=mouse.Y/ScaleFactor;
            if(y<96 && x>RightEdge-180) return x>RightEdge-97 ? Item.Quit:Item.Minimize;
            y-=Offset;
            if(x<51 || x>536) return Item.None;
            for(int i=0; i<(hasClassic?4:3); ++i)
                if(Math.Abs(y-Rows[i])<(i==0?60:51)) return (Item)i;
            return Item.None;
        }
        Point lastPoint=new Point(-1,-1);
        protected override void OnMouseMove(MouseEventArgs e) {
            base.OnMouseMove(e);
            if(e.Location==lastPoint||closingAt>=0) return;
            lastPoint=e.Location;
            Item target=Hit(e.Location);
            if(controller) { controller=false; Invalidate(); }
            if(target!=Item.None && pressed==Item.None) SelectItem(target);
            Cursor=target!=Item.None && EnabledFor(target)?Cursors.Hand:Cursors.Default;
        }
        protected override void OnMouseDown(MouseEventArgs e) {
            base.OnMouseDown(e);
            if(e.Button!=MouseButtons.Left||closingAt>=0) return;
            controller=false;
            pressed=Hit(e.Location);
            if(pressed==Item.None) {
                ReleaseCapture();
                SendMessage(Handle,0xA1,(IntPtr)2,IntPtr.Zero);
                return;
            }
            SelectItem(pressed); Invalidate();
        }
        protected override void OnMouseUp(MouseEventArgs e) {
            if(e.Button==MouseButtons.Left) {
                Item id=pressed; pressed=Item.None;
                if(id!=Item.None&&Hit(e.Location)==id) InvokeItem(id, e.X/ScaleFactor<349 && e.X/ScaleFactor>235 ? -1 : 1);
                Invalidate();
            }
            base.OnMouseUp(e);
        }
        protected override void OnDeactivate(EventArgs e) {
            pressed=Item.None;
            Invalidate(); base.OnDeactivate(e);
        }
        protected override void OnMouseWheel(MouseEventArgs e) {
            if(Hit(e.Location)==Item.Quality && closingAt<0) Adjust(e.Delta<0?1:-1);
            base.OnMouseWheel(e);
        }
        protected override void OnPaint(PaintEventArgs e) {PaintScene(e.Graphics);}
    }
}
