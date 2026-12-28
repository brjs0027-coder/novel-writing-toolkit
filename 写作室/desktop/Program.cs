using System;
using System.IO;
using System.Drawing;
using System.Threading;
using System.Windows.Forms;

namespace DeskWriter
{
    internal static class Program
    {
        private static readonly string Root = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "frames");
        private const int Scale = Sprites.Scale;
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern bool SetProcessDpiAwarenessContext(IntPtr context);
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern bool SetProcessDPIAware();
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern IntPtr GetThreadDpiAwarenessContext();
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern int GetAwarenessFromDpiAwarenessContext(IntPtr context);
        // Process only. No compatibility flags, manifest installer or registry
        // edits. The layered surface is already rendered in physical pixels.
        private static void UseNativePixels()
        {
            try
            {
                if (SetProcessDpiAwarenessContext(new IntPtr(-4))) return;
                if (SetProcessDpiAwarenessContext(new IntPtr(-3))) return;
            }
            catch (EntryPointNotFoundException) { }
            try { SetProcessDPIAware(); } catch (EntryPointNotFoundException) { }
        }
        private static void Require(bool value, string check)
        {
            if (!value) throw new InvalidDataException(check);
        }
        private static void TestLogic()
        {
            try
            {
                int dpi=GetAwarenessFromDpiAwarenessContext(GetThreadDpiAwarenessContext());
                Require(dpi>=1,"native DPI awareness");
                Console.WriteLine("PASS process DPI context: " + (dpi==2 ? "per monitor" : "system"));
            }
            catch (EntryPointNotFoundException) { /* Legacy Windows lacks awareness queries. */ }
            Require(Studio.LegacyActor("codex", "") == "GPT", "codex");
            Require(Studio.LegacyActor("claude", "") == "Claude", "claude");
            Require(Studio.LegacyActor("antigravity", "") == "Gemini", "antigravity");
            Require(Studio.LegacyActor("antigravity", "claude-3") == "Claude", "antigravity+claude");
            Require(Studio.LegacyActor("ollama", "openai/gpt-oss:20b") == "GPT", "ollama gpt");
            Require(Studio.LegacyActor("ollama", "claude/qwen3:gpt") == "Local", "unknown ollama");
            Require(Studio.Actor("../anything") == "Local", "unknown actor");
            Status now = new Status { Actor = "GPT", Online = true, State = "running", Stage = "draft", JobId = 1 };
            Require(now.Motion == "write", "draft");
            now.Stage = "review";
            Require(now.Motion == "read", "review");
            now.State = "paused";
            Require(now.Motion == "idle", "pause");
            now.State = "done";
            Require(!now.Celebrate(new Status()), "no startup celebration");
            Require(!now.Celebrate(now), "no repeated celebration");
            Require(now.Celebrate(new Status { Actor = "GPT", Online = true, State = "running", JobId = 1 }),
                "finish celebration");
            using (Bitmap probe=new Bitmap(5,1))
            {
                Color warm=Color.FromArgb(255,243,198,175),iris=Color.FromArgb(255,146,62,192);
                probe.SetPixel(0,0,warm);
                probe.SetPixel(1,0,iris);
                probe.SetPixel(2,0,Color.FromArgb(255,229,194,217));
                probe.SetPixel(3,0,Color.FromArgb(255,249,227,241));
                probe.SetPixel(4,0,Color.FromArgb(138,166,127,159));
                Sprites.BalanceDragon(probe);
                Color white=probe.GetPixel(2,0);
                Require(probe.GetPixel(0,0).ToArgb()==warm.ToArgb() && probe.GetPixel(1,0).ToArgb()==iris.ToArgb(),"skin and eye palette");
                Color light=probe.GetPixel(3,0),shade=probe.GetPixel(4,0);
                Require(white.G>=224 && white.R-white.G<=6 && white.B-white.R<=7,"pearl midtones");
                Require(light.G>=242 && light.R>=light.B-2 && light.R-light.G<=4,"porcelain highlights");
                Require(shade.A==138 && shade.B>shade.R && shade.R>shade.G && shade.B-shade.G<=22,"lilac shadows and alpha");
            }
            using (Surface surface = new Surface(new Size(Sprites.Width, Sprites.Height)))
            {
                surface.Paint(null);
                Require(!surface.HasAlphaSilhouette(), "empty alpha");
            }
            Console.WriteLine("PASS host, motion, completion, offscreen alpha buffer");
        }
        private static long Sample(Bitmap bitmap)
        {
            long stamp = 19;
            for (int y = 0; y < bitmap.Height; y += 4)
                for (int x = 0; x < bitmap.Width; x += 4)
                    stamp = unchecked(stamp * 31 + bitmap.GetPixel(x,y).ToArgb());
            return stamp;
        }
        private static void TestMotion()
        {
            using (Motion motion = new Motion())
            using (Sprites sprites = new Sprites(Root))
            using (Surface surface = new Surface(new Size(Sprites.Width, Sprites.Height)))
            {
                long previous = 0, now = 1000;
                foreach (string clip in new string[] { "idle", "pet", "snack", "cheer", "rest", "idle", "summon", "write", "read", "drag", "pet" })
                {
                    if (!sprites.Available("GPT",clip)) continue;
                    sprites.Select("GPT",clip,false);
                    Bitmap a = sprites[0], b = sprites[1];
                    bool drag = clip == "drag";
                    if (drag) { motion.Grab(now); motion.Swing(90,now+10); }
                    Bitmap current = motion.Render(clip,a,b,0,now,drag);
                    if (previous != 0) Require(Sample(current)==previous,"transition snapshot " + clip);
                    for (int k=1; k<=30; k++)
                    {
                        now += 16;
                        current = motion.Render(clip,a,b,.5,now,drag);
                        surface.Paint(current,motion.Angle,motion.Offset);
                        Require(surface.HasAlphaSilhouette(),"no blank handoff " + clip);
                        if (drag && k==5) Require(motion.Angle>0 && motion.Offset<0,"pickup");
                        if (drag && k==7) motion.Swing(-120,now);
                        if (drag && k==14) Require(motion.Angle<0,"direction reversal");
                    }
                    if (drag) motion.Land(now);
                    if (clip=="idle")
                    {
                        long mixed = Sample(current);
                        Require(mixed!=Sample(a) && mixed!=Sample(b),"between-frame pose");
                        current = motion.Render(clip,sprites[sprites.Count-1],a,1,now+1,false);
                        long wrapped = Sample(current);
                        current = motion.Render(clip,a,b,0,now+2,false);
                        Require(Sample(current)==wrapped,"loop continuity");
                    }
                    previous = Sample(current);
                    now += 16;
                }
            }
            Console.WriteLine("PASS 16-ms samples, transition snapshots, midpoint blending, loop seam and drag velocity");
        }
        private static void CheckFace(Bitmap output, Bitmap expected,PointF here,PointF source)
        {
            int hits=0;
            for (int y=-10; y<12; y+=2)
                for (int x=-23; x<=23; x+=2)
                {
                    int u=(int)Math.Round((here.X+x)*Scale), v=(int)Math.Round((here.Y+y)*Scale);
                    double a=u+(source.X-here.X)*Scale, b=v+(source.Y-here.Y)*Scale;
                    int left=(int)Math.Floor(a), top=(int)Math.Floor(b);
                    Color current=output.GetPixel(u,v);
                    double red=0,green=0,blue=0,alpha=0;
                    for (int i=0; i<2; i++)
                        for (int j=0; j<2; j++)
                        {
                            Color c=expected.GetPixel(left+i,top+j);
                            double w=(i==0?1-(a-left):a-left)*(j==0?1-(b-top):b-top);
                            double premul=w*c.A/255.0;
                            red+=premul*c.R; green+=premul*c.G; blue+=premul*c.B; alpha+=w*c.A;
                        }
                    if(alpha<240) continue;
                    double opacity=current.A/255.0;
                    Require(Math.Abs(current.R*opacity-red)<4 && Math.Abs(current.G*opacity-green)<4 &&
                        Math.Abs(current.B*opacity-blue)<4,"single face exposure");
                    hits++;
                }
            Require(hits>40,"visible face");
        }
        private static int Ground(Bitmap img)
        {
            int alpha=0;
            for (int y=246; y<278; y+=4)
                for (int x=40; x<216; x+=5) alpha+=img.GetPixel(x*Scale,y*Scale).A;
            return alpha;
        }
        private static Bitmap DragonReference(string action)
        {
            var image=new Bitmap(Path.Combine(Root,"GPT",action,"000.png"));
            Sprites.BalanceDragon(image);
            return image;
        }
        private static void TestAnchors()
        {
            using (Motion pose = new Motion())
            using (Sprites frames = new Sprites(Root))
            {
                long now=1000;
                int previousFloor=0;
                foreach (string name in new string[] { "idle", "rest", "snack", "idle", "pet", "cheer", "rest", "drag", "idle" })
                {
                    if (!frames.Available("GPT",name)) continue;
                    frames.Select("GPT",name,false);
                    Bitmap still = frames[0];
                    int floor = Ground(still);
                    PointF target = Motion.Anchor(name,0);
                    PointF prev = pose.EyePosition;
                    for (int k=0; k<=30; k++)
                    {
                        Bitmap image=pose.Render(name,still,still,0,now,false);
                        PointF here=pose.EyePosition;
                        if (previousFloor!=0)
                        {
                            Require(Math.Abs(here.Y-prev.Y)<4.2 && Math.Abs(here.X-prev.X)<.35,"continuous eye line " + name);
                            Require(Math.Abs(target.Y-here.Y)<=Math.Abs(target.Y-prev.Y)+.001,"no overshoot " + name);
                            Require(Ground(image)>=Math.Min(previousFloor,floor)-300,"ground contact " + name);
                            Require(pose.Angle==0 && pose.Offset==0,"no extra jump " + name);
                        }
                        if (k==30) Require(here==target && Sample(image)==Sample(still),"exact pose " + name);
                        prev=here; now+=16;
                    }
                    previousFloor=floor;
                }
                using (Bitmap standing=DragonReference("idle"))
                using (Bitmap asleep=DragonReference("rest"))
                {
                    pose.Render("rest",asleep,asleep,0,now,false);
                    Bitmap early=pose.Render("rest",asleep,asleep,0,now+205,false);
                    CheckFace(early,standing,pose.EyePosition,Motion.Anchor("idle",0));
                    Bitmap late=pose.Render("rest",asleep,asleep,0,now+218,false);
                    CheckFace(late,asleep,pose.EyePosition,Motion.Anchor("rest",0));
                    now += 560;
                    pose.Render("idle",standing,standing,0,now,false);
                    now += 500;
                    pose.Render("idle",standing,standing,0,now,false);
                    now += 32;
                }
                using (Motion lids = new Motion())
                using (Bitmap standing = DragonReference("idle"))
                using (Bitmap asleep = DragonReference("rest"))
                using (Bitmap blink = DragonReference("blink"))
                {
                    lids.Render("GPT/idle",standing,standing,0,1000,false);
                    lids.Render("GPT/rest",asleep,asleep,0,1100,false);
                    Bitmap midClose=lids.Render("GPT/rest",asleep,asleep,0,1305,false);
                    CheckFace(midClose,blink,lids.EyePosition,Motion.Anchor("idle",0));
                    lids.Render("GPT/rest",asleep,asleep,0,1600,false);
                    lids.Render("GPT/idle",standing,standing,0,1700,false);
                    Bitmap midOpen=lids.Render("GPT/idle",standing,standing,0,1918,false);
                    CheckFace(midOpen,blink,lids.EyePosition,Motion.Anchor("idle",0));
                    Console.WriteLine("PASS closing and reopening eyes at the seated handoff");
                }
                frames.Select("GPT","summon",false);
                // Use one pose as a reference to prove that tracking a moving
                // eye line never adds a second translation to authored frames.
                Bitmap desk = frames[0];
                pose.Render("summon",desk,desk,0,now,false,0);
                now += 150;
                for (int k=0; k<=70; k++)
                {
                    int n = k<=35 ? k : 70-k;
                    double u = n/35.0;
                    Bitmap image=pose.Render("summon",desk,desk,0,now,false,u);
                    Require(Sample(image)==Sample(desk),"authored desk translation");
                    Require(pose.EyePosition==Motion.Anchor("summon",u),"summon eye line");
                    long elapsed=(long)Math.Round(n*1000.0/24);
                    long reverse=Companion.ReverseAt(elapsed,36,24);
                    Require(Math.Abs(reverse*24/1000.0-(35-n))<.03,"same frame after reversal");
                    now+=42;
                }
                foreach (double p in new double[] {.16,.45,.49,.50,.51,.55,.84})
                {
                    double level=(19+p)/35;
                    PointF here=Motion.Anchor("summon",level);
                    int key=p<.5 ? 19 : 20;
                    PointF selected=Motion.Anchor("summon",key/35.0);
                    Bitmap forward=pose.Render("summon",frames[19],frames[20],p,now,false,level,19,20);
                    CheckFace(forward,frames[key],here,selected);
                    long f=Sample(forward);
                    Bitmap backward=pose.Render("summon",frames[20],frames[19],1-p,now+1,false,level,20,19);
                    CheckFace(backward,frames[key],here,selected);
                    Require(Sample(backward)==f,"single exposure reverse of frame 19/20");
                    now+=16;
                }
                Console.WriteLine("PASS single exposure on crouch and frame 19/20 in both directions");
                pose.Render("summon",desk,desk,0,now,false,0);
                // Switch again before crouching ends. The first new frame must
                // exactly match the last actual intermediate pose and position.
                pose.Render("rest",desk,desk,0,now,false);
                Bitmap mid=pose.Render("rest",desk,desk,0,now+190,false);
                long hash=Sample(mid);
                PointF oldEye=pose.EyePosition;
                Require(oldEye.Y>108 && oldEye.Y<156,"partial crouch");
                Bitmap grabbed=pose.Render("drag",desk,desk,0,now+191,true);
                Require(hash==Sample(grabbed) && pose.EyePosition==oldEye,"interrupted crouch");
            }
            Console.WriteLine("PASS ground contact, fixed scale, continuous eye lines, interrupted crouch and both desk directions");
        }
        // Offscreen contact sheet for reviewing the handoff at 49% and 51%.
        private static void InspectPoses()
        {
            string[] from = { "idle", "rest", "idle", "rest", "write" };
            string[] to = { "rest", "idle", "snack", "drag", "read" };
            double[] samples = { 0,.22,.36,.445,.49,.51,.555,.65,.80,1 };
            const int w=Sprites.SourceWidth,h=Sprites.SourceHeight;
            using (Bitmap output = new Bitmap(w*samples.Length,h*(from.Length+1)))
            using (Graphics g = Graphics.FromImage(output))
            using (Sprites frames = new Sprites(Root))
            {
                g.Clear(Color.FromArgb(255,250,243));
                for (int row=0; row<from.Length; row++)
                using (Motion run = new Motion())
                {
                    string actor = row==2 ? "Claude" : row==3 ? "Gemini" : "GPT";
                    frames.Select(actor,from[row],false);
                    run.Render(actor+"/"+from[row],frames[0],frames[1],0,1000,false);
                    frames.Select(actor,to[row],false);
                    bool drag=to[row]=="drag";
                    if (drag) run.Grab(1500);
                    for (int col=0; col<samples.Length; col++)
                    {
                        long dt=(long)Math.Round(samples[col]*run.Duration);
                        double f=dt*Sprites.Rate(to[row])/1000.0;
                        Bitmap pose=run.Render(actor+"/"+to[row],frames[(int)f],frames[(int)f+1],f-(int)f,1500+dt,drag);
                        g.DrawImageUnscaled(pose,col*w,row*h+(int)Math.Round(run.Offset*Scale));
                    }
                }
                frames.Select("GPT","summon",false);
                using (Motion run = new Motion())
                {
                    double[] moments={17.2,18,18.5,19.2,19.49,19.51,19.95,20.2,20.8,21.6};
                    for (int col=0; col<moments.Length; col++)
                    {
                        double f=moments[col];
                        int n=(int)f;
                        Bitmap pose=run.Render("GPT/summon",frames[n],frames[n+1],f-n,1000+col*16,false,f/35,n,n+1);
                        g.DrawImageUnscaled(pose,col*w,from.Length*h);
                    }
                }
                string folder=Path.GetFullPath(Path.Combine(Root,"..","..","..","outputs"));
                Directory.CreateDirectory(folder);
                output.Save(Path.Combine(folder,"pose-check.png"),System.Drawing.Imaging.ImageFormat.Png);
                Console.WriteLine("PASS offscreen contact sheet");
            }
        }
        // A synthetic desktop crop under each companion. The preview harness
        // renders every pixel itself and has no screen capture or user input.
        private static class SampleDesk
        {
            private static Color Ink(int rgb,int alpha=255)
            {
                return Color.FromArgb(alpha,rgb>>16,(rgb>>8)&255,rgb&255);
            }
            private static void Panel(Graphics g,int rgb,int x,int y,int w,int h,int radius=0,int alpha=255)
            {
                using (SolidBrush brush=new SolidBrush(Ink(rgb,alpha)))
                using (var path=new System.Drawing.Drawing2D.GraphicsPath())
                {
                    if(radius<1) { g.FillRectangle(brush,x,y,w,h); return; }
                    int d=radius*2;
                    path.AddArc(x,y,d,d,180,90);
                    path.AddArc(x+w-d,y,d,d,270,90);
                    path.AddArc(x+w-d,y+h-d,d,d,0,90);
                    path.AddArc(x,y+h-d,d,d,90,90);
                    path.CloseFigure();
                    g.FillPath(brush,path);
                }
            }
            private static void Label(Graphics g,string caption,int x,int y,int rgb,int size=16,bool bold=false)
            {
                using (Font font=new Font("Microsoft YaHei UI",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
                using (SolidBrush brush=new SolidBrush(Ink(rgb)))
                    g.DrawString(caption,font,brush,x,y,StringFormat.GenericTypographic);
            }
            private static void Folder(Graphics g,int x,int y,string caption,int rgb)
            {
                Panel(g,0x282c47,x+1,y+3,51,38,5,38);
                Panel(g,0xe6a34d,x,y,24,18,5);
                Panel(g,0xf6b956,x,y+5,51,34,5);
                Panel(g,0xfff3d8,x+4,y+9,43,18,2);
                Panel(g,0xffd47a,x,y+13,51,26,4);
                Label(g,caption,x+1,y+46,rgb,16);
            }
            private static void Landscape(Graphics g,int n)
            {
                int[] sky={0x283767,0xf2a486,0x83baba}, glow={0xb4a8d9,0xffedbd,0xdff3d3};
                Point sun=n==0?new Point(394,85):n==1?new Point(126,96):new Point(389,91);
                using(var brush=new System.Drawing.Drawing2D.LinearGradientBrush(
                    new Rectangle(0,0,512,576),Ink(sky[n]),Ink(glow[n]),88f))
                    g.FillRectangle(brush,0,0,512,576);
                for(int i=6;i>=0;i--)
                {
                    int r=45+i*11;
                    using (SolidBrush brush=new SolidBrush(Ink(0xfff4ce,i==0?245:12)))
                        g.FillEllipse(brush,sun.X-r,sun.Y-r,r*2,r*2);
                }
                Random random=new Random(735);
                if(n==0)
                {
                    for(int i=0;i<88;i++)
                    {
                        int x=random.Next(512),y=random.Next(250),r=i%8==1 ? 3 : 1;
                        Panel(g,0xfff8e3,x-r,y,r*2+1,1,0,205);
                        Panel(g,0xfff8e3,x,y-r,1,r*2+1,0,205);
                    }
                    using (Pen orbit=new Pen(Ink(0xe7dfff,125),1.8f))
                        g.DrawArc(orbit,-160,-333,746,515,17,175);
                }
                else for(int i=0;i<10;i++)
                {
                    int x=random.Next(-80,470),y=random.Next(30,220);
                    Panel(g,0xfff9e4,x,y,random.Next(55,165),random.Next(4,9),2,95);
                }
                int[,] hills={{0x736fa2,0x515483,0x353f68},{0xec9c80,0xcc756e,0x965c6b},{0x78b19c,0x4f938a,0x387379}};
                for(int layer=0;layer<3;layer++)
                {
                    PointF[] pts=new PointF[68];
                    for(int j=0;j<66;j++)
                        pts[j]=new PointF(j*8, (float)(277+layer*81+51*Math.Sin(j*.093+n+layer*2.4)+19*Math.Sin(j*.22+layer)));
                    pts[66]=new PointF(520,576);pts[67]=new PointF(0,576);
                    using(SolidBrush brush=new SolidBrush(Ink(hills[n,layer])))g.FillPolygon(brush,pts);
                }
                // Curves and contrasting horizontal strokes reveal changes in
                // the warp even in a region without a window or an icon.
                for(int i=0;i<10;i++)
                using(Pen line=new Pen(Ink(0xfff9e5,48),1.7f))
                    g.DrawBezier(line,-10,426+i*11,162,298+i*21,339,557+i*2,528,354+i*16);
            }
            private static void Window(Graphics g,int x,int y,int width,int height,int body,int chrome,int text,string title)
            {
                for(int i=5;i>0;i--)Panel(g,0x112139,x-2*i,y-i,width+4*i,height+3*i,10+2*i,10);
                Panel(g,body,x,y,width,height,11);
                Panel(g,chrome,x,y,width,43,11);
                Panel(g,chrome,x,y+23,width,20);
                Panel(g,0xdf8393,x+13,y+13,16,18,4);
                Label(g,title,x+39,y+11,text,15,true);
                int right=x+width;
                Panel(g,text,right-108,y+21,12,1);
                using(Pen pen=new Pen(Ink(text),1.3f))
                {
                    g.DrawRectangle(pen,right-71,y+16,10,10);
                    g.DrawLine(pen,right-32,y+16,right-22,y+26);
                    g.DrawLine(pen,right-22,y+16,right-32,y+26);
                }
            }
            private static void Manuscript(Graphics g)
            {
                Folder(g,29,31,"新章节",0xf0f1ff);
                Folder(g,436,257,"资料夹",0xfffaf1);
                Window(g,-12,144,411,339,0x232e4c,0x303c60,0xe9ecff,"草稿  /  桥下的灯");
                Label(g,"第七章    一盏灯的距离",26,209,0xf7d6ac,19,true);
                string[] lines={"天色暗下来，码头亮起了第一盏灯。","阿岚把船票夹进笔记本，抬头看钟。","最后一班渡船已经离岸。","她没有追，只是靠着栏杆，","听着浪头一遍遍拍在桥墩上。"};
                for(int i=0;i<lines.Length;i++)
                {
                    Label(g,lines[i],26,259+35*i,0xdce6f4,16);
                    Panel(g,0x414d6b,26,286+35*i,342,1);
                }
                Label(g,"草稿已保存",28,450,0xa4dfd0,14);
                Label(g,"第 7 章    1,209 字",247,450,0xaebbd4,14);
            }
            private static void Memo(Graphics g)
            {
                Folder(g,399,39,"灵感簿",0x633c47);
                Folder(g,43,326,"归档",0xfff8e3);
                Window(g,138,147,345,343,0xfff4ce,0xffdf98,0x69473c,"便笺");
                Label(g,"周五的写作清单",162,215,0x664133,22,true);
                string[] items={"记录今早的梦","补一段渡口的对话","校对上一章","整理人物关系","明天记得看晚霞"};
                for(int i=0;i<items.Length;i++)
                {
                    int y=265+i*42;
                    Panel(g,0xe7c789,162,y+29,296,1);
                    Panel(g,0xd79268,164,y+3,17,17,4);
                    if(i<2)Label(g,"✓",166,y,0xfff8dc,14,true);
                    else Panel(g,0xfff4ce,166,y+5,13,13,3);
                    Label(g,items[i],196,y,0x755145,17);
                }
            }
            private static void Library(Graphics g)
            {
                Folder(g,41,37,"旅行记",0x204e58);
                Window(g,-16,153,438,338,0xf9fcf6,0xe0eeeb,0x345958,"写作资料");
                Panel(g,0xeff6f1,9,208,389,32,7);
                Label(g,"我的文档   /   海岸线   /   第三卷",22,214,0x457777,15);
                string[] files={"章节草稿","人物小传","旧照片","小镇地图","潮汐表","校对笔记"};
                for(int i=0;i<files.Length;i++)
                {
                    int y=251+37*i;
                    if(i==3)Panel(g,0xd3e9ef,8,y-4,390,35,6);
                    Panel(g,i<3?0xf2c26c:0x7db5b4,23,y+1,20,20,3);
                    Panel(g,0xffffff,28,y+7,11,2);
                    Label(g,files[i],55,y,0x395362,16);
                    Label(g,i<3?"文件夹":"文档",223,y,0x66828a,14);
                    Label(g,"04 / "+(21+i),327,y,0x66828a,14);
                }
            }
            internal static Bitmap Create(int index)
            {
                Bitmap image=new Bitmap(Sprites.SourceWidth,Sprites.SourceHeight,System.Drawing.Imaging.PixelFormat.Format32bppPArgb);
                using(Graphics g=Graphics.FromImage(image))
                {
                    int n=index%3;
                    g.SmoothingMode=System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
                    g.TextRenderingHint=System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;
                    Landscape(g,n);
                    if(n==0)Manuscript(g); else if(n==1)Memo(g); else Library(g);
                    bool dark=n==0;
                    Panel(g,dark?0x192443:0xfffaf3,0,532,512,44,0,238);
                    int[] colors={0x509edc,0xe5aa5e,0xb58cd1,0x73b4a5};
                    for(int i=0;i<4;i++)
                    {
                        int x=23+43*i;
                        Panel(g,colors[i],x,542,25,25,6);
                        Panel(g,0xffffff,x+6,548,13,2);
                        Panel(g,0xffffff,x+6,554,9,2);
                    }
                    int fg=dark?0xe7ecff:0x3d535b;
                    for(int i=0;i<4;i++)Panel(g,fg,364+i*5,559-i*3,3,3+i*3);
                    Panel(g,fg,395,549,22,12,3);
                    Panel(g,dark?0x192443:0xfffaf3,398,552,7,6,1);
                    Label(g,n==0?"21:18":n==1?"17:26":"09:42",439,543,fg,16);
                }
                return image;
            }
        }

        private static void PortalFilm()
        {
            const int w=Sprites.SourceWidth,h=Sprites.SourceHeight,fps=60,stagger=8;
            int count=(int)Math.Ceiling(Portal.Duration*fps/1000.0)+18+stagger*2+27;
            using (Portal a=new Portal(Root,"GPT",true,0,true))
            using (Portal b=new Portal(Root,"Claude",true,0,true))
            using (Portal c=new Portal(Root,"Gemini",true,0,true))
            using (Bitmap night=SampleDesk.Create(0))
            using (Bitmap sunset=SampleDesk.Create(1))
            using (Bitmap lake=SampleDesk.Create(2))
            using (Bitmap strip=new Bitmap(3*w,h,System.Drawing.Imaging.PixelFormat.Format32bppPArgb))
            using (Graphics g=Graphics.FromImage(strip))
            using (Stream output=Console.OpenStandardOutput())
            {
                Bitmap[] walls={night,sunset,lake};
                Portal[] actors={a,b,c};
                for(int j=0;j<actors.Length;j++)actors[j].UseBackdrop(walls[j]);
                byte[] bytes=new byte[3*w*h*4];
                for(int i=0;i<count;i++)
                {
                    for(int j=0;j<actors.Length;j++)
                    {
                        double t=Math.Min(1,Math.Max(0,(i-18-j*stagger)*1000.0/(fps*Portal.Duration)));
                        g.DrawImageUnscaled(walls[j],j*w,0);
                        g.DrawImageUnscaled(actors[j].Draw(t),j*w,0);
                    }
                    g.Flush();
                    var data=strip.LockBits(new Rectangle(0,0,3*w,h),System.Drawing.Imaging.ImageLockMode.ReadOnly,strip.PixelFormat);
                    try { System.Runtime.InteropServices.Marshal.Copy(data.Scan0,bytes,0,bytes.Length); }
                    finally { strip.UnlockBits(data); }
                    output.Write(bytes,0,bytes.Length);
                }
            }
        }
        private static void FoldSheet(string folder)
        {
            double[] moments={0,.098,.185,.231,.38,.5,.5615,.842};
            const int w=Sprites.SourceWidth,h=Sprites.SourceHeight;
            using (Portal portal=new Portal(Root,"GPT",true,0,true))
            using (Bitmap background=SampleDesk.Create(0))
            using (Bitmap panel=new Bitmap(Sprites.SourceWidth,Sprites.SourceHeight))
            using (Bitmap sheet=new Bitmap(w*4,h*2))
            using (Graphics layer=Graphics.FromImage(panel))
            using (Graphics g=Graphics.FromImage(sheet))
            {
                portal.UseBackdrop(background);
                g.InterpolationMode=System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode=System.Drawing.Drawing2D.PixelOffsetMode.Half;
                for(int i=0;i<moments.Length;i++)
                {
                    layer.DrawImageUnscaled(background,0,0);
                    layer.DrawImageUnscaled(portal.Draw(moments[i]),0,0);
                    layer.Flush();
                    g.DrawImage(panel,new Rectangle(i%4*w,i/4*h,w,h),0,0,panel.Width,panel.Height,GraphicsUnit.Pixel);
                }
                sheet.Save(Path.Combine(folder,"fold-check.png"),System.Drawing.Imaging.ImageFormat.Png);
                using(Bitmap motions=new Bitmap(230*5,234*4))
                using(Graphics shot=Graphics.FromImage(motions))
                {
                    for(int i=0;i<20;i++)
                    {
                        layer.DrawImageUnscaled(background,0,0);
                        layer.DrawImageUnscaled(portal.Draw(i*4/232.8),0,0);
                        layer.Flush();
                        shot.DrawImage(panel,new Rectangle(i%5*230,i/5*234,230,234),95,214,230,234,GraphicsUnit.Pixel);
                    }
                    motions.Save(Path.Combine(folder,"grip-check.png"),System.Drawing.Imaging.ImageFormat.Png);
                }

            }
        }
        private static float Distance(PointF x,PointF y)
        {
            float dx=x.X-y.X,dy=x.Y-y.Y;
            return (float)Math.Sqrt(dx*dx+dy*dy);
        }
        private static void TestReach()
        {
            using(var portal=new Portal(Root,"GPT",true,0,true))
            using(var sheet=new DesktopFold{Origin=87,LiftStart=.113})
            {
                float minSpan=100,maxStep=0,minArm=100,maxArm=0;
                Portal.ReachPose prior=portal.ReachAt(0);
                for(int i=1;i<=304;i++)
                {
                    double t=i/1000.0;
                    var p=portal.ReachAt(t);
                    float link=Distance(p.elbow,p.wrist);
                    minSpan=Math.Min(minSpan,Distance(p.shoulder,p.wrist));
                    maxStep=Math.Max(maxStep,Distance(prior.wrist,p.wrist));
                    minArm=Math.Min(minArm,link);maxArm=Math.Max(maxArm,link);
                    if(t>=.109 && t<=.189)
                        Require(Math.Abs(p.finger.Y-sheet.TopAt(p.finger.X,t))<1,"index on the desktop fold");
                    if(t>.220)
                        Require(p.finger.Y-sheet.TopAt(p.finger.X,t)>8,"hand released before dive");
                    prior=p;
                }
                Console.WriteLine("Reach: shoulder-wrist minimum {0:F1}, forearm {1:F1}..{2:F1}, max wrist step {3:F2}",minSpan,minArm,maxArm,maxStep);
                Require(minSpan>=20 && minArm>13 && maxArm<25 && maxStep<1.6f,"no shoulder collapse or wrist snap");
                Require(prior.weight==0,"rest before dive");
            }
            Console.WriteLine("PASS reach, contact and independent arc after release");
        }
        private static void TestCurtain(bool preview)
        {
            TestReach();
            // A marked strip on a synthetic desktop must actually travel up
            // the flap. This runs without a visible window or any screen read.
            using(var synthetic=new Bitmap(Sprites.SourceWidth,Sprites.SourceHeight))
            using(var plane=new Bitmap(synthetic.Width,synthetic.Height,System.Drawing.Imaging.PixelFormat.Format32bppPArgb))
            using(var fold=new DesktopFold())
            {
                using(Graphics g=Graphics.FromImage(synthetic))
                {
                    g.Clear(Color.Navy);
                    g.FillRectangle(Brushes.Lime,0,160*Scale,synthetic.Width,32*Scale);
                }
                fold.Read(synthetic);
                fold.Draw(plane,.5);
                int lifted=0;
                for(int y=25*Scale;y<80*Scale;y++)
                {
                    Color p=plane.GetPixel(128*Scale,y);
                    if(p.G>p.B+80 && p.A>200)lifted++;
                }
                Require(lifted>=3 && plane.GetPixel(1,80*Scale).A==0,"desktop pixels travel up the fold");
                fold.Draw(plane,1);
                Require(plane.GetPixel(128*Scale,65*Scale).A==0 && plane.GetPixel(128*Scale,184*Scale).A==0,
                    "no desktop sample left after closing");
            }
            Console.WriteLine("PASS synthetic desktop curl, marked pixels and complete closure");
            const int w=Sprites.Width,h=Sprites.Height;
            double[] positions={0,.08,.145,.18,.26,.33,.42,.47,.50,.5615,.623,.6845,.746,.794,.838,.893,.948,.981,1};
            string[] actors={"GPT","Claude","Gemini","Local"};
            using (Bitmap sheet = preview ? new Bitmap(w*positions.Length,h*actors.Length) : null)
            using (Graphics g = preview ? Graphics.FromImage(sheet) : null)
            using (Surface small = new Surface(new Size(166,187)))
            using (Surface large = new Surface(new Size(448,504)))
            {
                for (int row=0;row<actors.Length;row++)
                using (Portal portal=new Portal(Root,actors[row],true,0,true))
                using (Motion run=new Motion())
                using (Bitmap background=preview ? SampleDesk.Create(row) : null)
                {
                    if(preview)portal.UseBackdrop(background);
                    // Probe only the palm area. Two visible excursions must return
                    // to the starting position before the hand is withdrawn.
                    int[][] waves=new int[5][];
                    for(int i=0;i<positions.Length;i++)
                    {
                        Bitmap image=portal.Draw(positions[i]);
                        if(row==0 && (i==2 || i==8))
                        {
                            // Probe the forearm, away from both the hand and face.
                            int bare=0;
                            int x0=(i==2?82:74)*Scale,y0=(i==2?183:209)*Scale;
                            for(int y=y0;y<y0+14*Scale;y++)
                                for(int x=x0;x<x0+14*Scale;x++)
                                {
                                    Color p=image.GetPixel(x,y);
                                    if(p.A>220 && p.R>230 && p.R>p.G+12 && p.G>p.B+5)bare++;
                                }
                            Require(bare>42*Scale*Scale,"uncovered dragon forearm "+i+" "+bare);
                        }
                        if(i>=8 && i<=12)
                        {
                            int[] ink=new int[38*50];
                            int k=0;
                            for(int y=186*Scale;y<224*Scale;y+=Scale)
                                for(int x=66*Scale;x<116*Scale;x+=Scale)
                                {
                                    Color pixel=image.GetPixel(x,y);
                                    ink[k++]=pixel.R+pixel.G+pixel.B;
                                }
                            waves[i-8]=ink;
                        }
                        if(preview)
                        {
                            Rectangle cell=new Rectangle(i*w,row*h,w,h);
                            g.DrawImage(background,cell);
                            g.DrawImage(image,cell);
                        }
                        for(int y=0;y<image.Height;y+=4)
                            Require(image.GetPixel(0,y).A<10 && image.GetPixel(image.Width-1,y).A<10,"portal left/right edge "+row+" "+i);
                        for(int x=0;x<image.Width;x+=4)
                            Require(image.GetPixel(x,0).A<10 && image.GetPixel(x,image.Height-1).A<10,"portal top/bottom edge "+row+" "+i);
                        small.Paint(image);
                        large.Paint(image);
                        bool visible=i+1<positions.Length;
                        Require(small.HasAlphaSilhouette()==visible && large.HasAlphaSilhouette()==visible,
                            "portal alpha at 65 and 175 percent "+row+" "+i);
                    }
                    for(int i=1;i<waves.Length;i++)
                    {
                        int changed=0,drift=0;
                        for(int j=0;j<waves[i].Length;j++)
                        {
                            if (Math.Abs(waves[i][j]-waves[i-1][j])>80) changed++;
                            if (i>1 && Math.Abs(waves[i][j]-waves[i-2][j])>80) drift++;
                        }
                        Require(changed>120 && drift<changed/4,"two visible wrist cycles "+actors[row]+" "+changed+"/"+drift);
                    }
                    portal.Step(0,run);
                    long midway=Sample(portal.Step(1080,run));
                    portal.Direct(false,1080);
                    Require(Sample(portal.Step(1080,run))==midway,"no jump during reversal");
                    portal.Step(2100,run);
                    Require(portal.Done && !portal.Closing,"restored");
                }
                if(preview)
                {
                    string folder=Path.GetFullPath(Path.Combine(Root,"..","..","..","outputs"));
                    Directory.CreateDirectory(folder);
                    sheet.Save(Path.Combine(folder,"portal-check.png"),System.Drawing.Imaging.ImageFormat.Png);
                    FoldSheet(folder);
                }
            }
            Console.WriteLine("PASS four paper entrances, two wrist waves each, transparent edges, reverse and small/large surfaces");
        }
        private static void TestFrames()
        {
            int count = 0;
            using (Sprites sprites = new Sprites(Root))
            using (Surface full = new Surface(new Size(Sprites.SourceWidth, Sprites.SourceHeight)))
            using (Surface small = new Surface(new Size(166,187)))
            {
                foreach (string actor in new string[] { "GPT", "Claude", "Gemini", "Local" })
                {
                    int n = 0;
                    foreach (string clip in new string[] { "idle", "write", "read", "pet", "rest", "cheer", "snack", "drag", "summon", "blink", "wonder", "savor" })
                    {
                        bool required = clip == "idle" || (actor != "Local" && (clip=="blink" || Array.IndexOf(Sprites.Primary, clip) >= 0));
                        if (!required && !sprites.Available(actor, clip)) continue;
                        string label = actor + "/" + clip;
                        sprites.Select(actor, clip, false);
                        Require(sprites.Count > 0, "no frames " + label);
                        if (clip == "summon" || clip=="wonder" || clip=="savor") Require(sprites.Count == 36, "incomplete " + label);
                        if (clip == "blink") Require(sprites.Count == 1, "blink " + label);
                        for (int frame = 0; frame < sprites.Count; frame++)
                        {
                            Require(sprites[frame].Size==new Size(Sprites.SourceWidth,Sprites.SourceHeight),
                                "native resolution " + label);
                            full.Paint(sprites[frame]);
                            Require(full.HasAlphaSilhouette(), "bad alpha " + label + " " + frame);
                            count++; n++;
                        }
                        small.Paint(sprites[0]);
                        Require(small.HasAlphaSilhouette(), "scaled buffer " + label);
                    }
                    sprites.Select(actor, "unavailable", true);
                    Require(sprites.Count > 0, "missing idle fallback " + actor);
                    Console.WriteLine("PASS " + actor + ", " + n + " frames");
                }
                Require(sprites.BrokenFrames == 0, "broken PNG files");
            }
            Console.WriteLine("PASS " + count + " decoded frames, transparent composition and resize");
        }

        // No test shows a window or tray icon. Only the explicit protocol test
        // accepts a port, and it is restricted to a local disposable listener.
        private static int RunCheck(string[] args)
        {
            try
            {
                if (args[0] == "--logic-only" || args[0] == "--self-test")
                {
                    TestLogic();
                    PlayRound.SelfTest();
                    if (args[0] == "--self-test") { TestFrames(); TestMotion(); TestAnchors(); TestCurtain(false); }
                    return 0;
                }
                if (args[0] == "--play-preview" && args.Length==2) {
                    Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
                    PlayWindow.SelfTest(Path.GetFullPath(args[1])); return 0;
                }
                if (args[0] == "--pose-preview") { InspectPoses(); return 0; }
                if (args[0] == "--portal-preview") { TestCurtain(true); return 0; }
                if (args[0] == "--portal-film") { PortalFilm(); return 0; }
                if (args[0] == "--window-test" || args[0] == "--menu-preview")
                {
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    Companion.TestWindow(Root, args[0] == "--menu-preview");
                    PlayWindow.SelfTest(null);
                    return 0;
                }
                if (args[0] == "--service-test" && (args.Length == 6 || args.Length == 7))
                {
                    int port = Int32.Parse(args[1]);
                    Require(port > 19000 && port <= 65535, "test port");
                    Status item = new Studio(port).Poll();
                    // Leave the writing-room service and its data unchanged.
                    Require(item.Online && item.Actor == args[2] && item.Motion == args[3] &&
                        item.State == args[4] && item.JobId == Int32.Parse(args[5]), "service contract");
                    Require(item.Disabled == (args.Length==7 && args[6]=="disabled"),"service visibility");
                    Console.WriteLine("PASS " + item.Actor + " " + item.Motion + " " + item.State +
                        (item.Disabled ? " hidden" : ""));
                    return 0;
                }
                return 2;
            }
            catch (Exception e)
            {
                Console.Error.WriteLine("FAILED " + e.ToString());
                return 1;
            }
        }

        [STAThread]
        private static int Main(string[] args)
        {
            UseNativePixels();
            bool demo = args.Length == 1 && (args[0] == "--demo" || args[0] == "--replay");
            if(args.Length>0 && args[0]=="--agy-event"){AgEvent.Run(args);return 0;}
            if(args.Length==2 && args[0]=="--photo")return Companion.PhotoWindow(Root,args[1]);
            if(args.Length==1 && args[0]=="--end-photos"){Companion.EndPhotos();return 0;}
            bool carry=args.Length==1 && args[0]=="--detach";
            bool desktop=args.Length==1 && args[0]=="--show-desktop";
            bool returning=args.Length==1 && args[0]=="--return";
            bool park = args.Length==1 && args[0]=="--peek";
            if (!demo && !park && !carry && !returning && !desktop && args.Length > 0) return RunCheck(args);
            bool initial;
            using (EventWaitHandle rescue = new EventWaitHandle(false, EventResetMode.AutoReset, @"Local\WritersRoom.DesktopCompanion.Rescue.v1"))
            using (EventWaitHandle replay = new EventWaitHandle(false, EventResetMode.AutoReset, @"Local\WritersRoom.DesktopCompanion.Replay.v1"))
            using (EventWaitHandle transfer = new EventWaitHandle(false, EventResetMode.AutoReset, @"Local\WritersRoom.DesktopCompanion.Transfer.v1"))
            using (EventWaitHandle recall = new EventWaitHandle(false, EventResetMode.AutoReset, @"Local\WritersRoom.DesktopCompanion.Recall.v1"))
            using (Mutex instance = new Mutex(true, @"Local\WritersRoom.DesktopCompanion.v1", out initial))
            {
                if (!initial)
                {
                    if (demo) replay.Set();
                    if (carry) transfer.Set();
                    if (returning) recall.Set();
                    if (desktop || args.Length==0) rescue.Set();
                    return 0;
                }
                try
                {
                    if(returning)return 0;
                    if(carry)transfer.Set();
                    if (!Directory.Exists(Root))
                    {
                        MessageBox.Show("未找到 frames 素材目录，请完整解压写作室。", "写作室桌宠");
                        return 1;
                    }
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    using (Companion form = new Companion(Root, false, replay, demo, park, transfer, recall))
                    {
                        form.AllowRescue(rescue);
                        Application.Run(form);
                    }
                    return 0;
                }
                finally { instance.ReleaseMutex(); }
            }
        }
    }
}
