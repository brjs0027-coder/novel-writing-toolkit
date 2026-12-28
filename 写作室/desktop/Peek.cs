using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;

namespace DeskWriter
{
    // Move the layered window up to, never past, its own working area.
    // Artwork beyond that edge is clipped inside the transparent DIB so it
    // cannot appear on, or claim mouse clicks from, the adjacent monitor.
    internal sealed class Peek : IDisposable
    {
        internal enum Side { Left, Right, Top, Bottom }
        private const int W=Sprites.Width,H=Sprites.Height,S=Sprites.Scale;
        private readonly Bitmap canvas=new Bitmap(W*S,H*S,PixelFormat.Format32bppPArgb);
        private readonly Sprites idle, eyelids;
        internal Point Home {get;private set;}
        internal Rectangle Area {get;private set;}
        private Point dock;
        internal Side Edge {get;private set;}
        internal readonly int Duration;
        internal string Actor { get; private set; }
        private bool cat { get { return Actor=="Local"; } }
        internal int Position { get; private set; }
        internal bool ToEdge { get; private set; }
        internal bool Docked { get { return ToEdge && Position==Duration; } }
        internal bool Returned { get { return !ToEdge && Position<=0; } }
        internal Point Location { get; private set; }
        private long last, parkedAt;

        internal Peek(string path,string actor,Rectangle window,Rectangle area,long now,bool upright)
        {
            idle=new Sprites(path);
            eyelids=new Sprites(path);
            SetActor(actor);
            Location=window.Location;
            Duration=690+Math.Min(410,Math.Max(0,Anchor(window,area))/2);
            Position=upright?0:-445;
            ToEdge=true;
            last=now;
        }
        // Work area may change when the taskbar moves or a display disconnects.
        // Re-anchor both the head and its return point on the remaining monitor.
        internal int Anchor(Rectangle window,Rectangle area)
        {
            Area=area;
            Home=window.Location;
            int[] gaps={window.Left-area.Left,area.Right-window.Right,
                window.Top-area.Top,area.Bottom-window.Bottom};
            int nearest=0;
            for(int i=1;i<4;i++) if(gaps[i]<gaps[nearest])nearest=i;
            Edge=(Side)nearest;
            int x=Edge==Side.Left?area.Left:Edge==Side.Right?area.Right-window.Width:window.Left;
            int y=Edge==Side.Top?area.Top:Edge==Side.Bottom?area.Bottom-window.Height:window.Top;
            dock=new Point(Math.Max(area.Left,Math.Min(x,area.Right-window.Width)),
                           Math.Max(area.Top,Math.Min(y,area.Bottom-window.Height)));
            return gaps[nearest];
        }
        internal void SetActor(string actor)
        {
            Actor=Studio.Actor(actor);
            idle.Select(Actor,"idle",false);
            eyelids.Select(Actor,"blink",false);

        }
        internal void Direct(bool toEdge,long now)
        {
            if(ToEdge==toEdge)return;
            ToEdge=toEdge;
            last=now;
        }
        private static float Ease(double t)
        {
            t=Math.Max(0,Math.Min(1,t));
            return (float)(t*t*(3-2*t));
        }
        private static float Lerp(float a,float b,float t){return a+(b-a)*t;}
        internal Bitmap Step(long now,Motion motion,bool paused)
        {
            int dt=(int)Math.Min(3000,Math.Max(0,now-last));
            last=now;
            Position=Math.Min(Duration,Position+(ToEdge?dt:-dt));
            if(!Docked)parkedAt=0;
            else if(parkedAt==0)parkedAt=now;
            if(Position<=0)
            {
                Location=Home;
                return motion.Render(Actor+"/idle",idle[0],idle[1],0,now,false);
            }
            Bitmap source=Position<210?motion.Render(Actor+"/idle",idle[0],idle[1],0,now,false):idle[0];
            return Paint(source,Position/(double)Duration,Docked && !paused?now-parkedAt:0);
        }
        internal bool Hit(Point client,Size size)
        {
            if(!new Rectangle(Point.Empty,size).Contains(client))return false;
            int x=client.X*canvas.Width/size.Width,y=client.Y*canvas.Height/size.Height;
            return canvas.GetPixel(x,y).A>=18;
        }
        // The standing drawings have a natural head cock. Level their original
        // pupil lines once, separately from the four exact frame rotations.
        private float EyeLevel()
        {
            return Actor=="GPT"?10.4f:Actor=="Claude"?7.4f:Actor=="Gemini"?6.2f:0;
        }
        private Bitmap Paint(Bitmap source,double t,long clock)
        {
            const double turn=.65;
            bool peek=t>=turn;
            bool side=Edge==Side.Left || Edge==Side.Right;
            float direction=Edge==Side.Left ? 90f : Edge==Side.Right ? -90f : Edge==Side.Top ? 180f : 0f;
            float shift=Ease(t/turn);
            Location=new Point(Home.X+(int)Math.Round((dock.X-Home.X)*shift),
                               Home.Y+(int)Math.Round((dock.Y-Home.Y)*shift));
            float x=128,y=cat?157:103,rotation=0;
            float eyeY=y;
            if(!peek)
            {
                // Pass behind the boundary at speed. Turn out of view so the
                // head never spins through the room or flips over the torso.
                float glide=(float)Math.Pow(t/turn,1.7);
                if(side)x=Lerp(x,Edge==Side.Left?-107:W+107,glide);
                else y=Lerp(y,Edge==Side.Top?-194:H+95,glide);

            }
            else
            {
                double u=(t-turn)/(1-turn);
                float rise=(float)(1-Math.Pow(1-u,3));
                // Rotate once behind the boundary. The local upward direction
                // is the inward screen normal. No time-dependent head tilt.
                float inset=Lerp(-100,cat?11:21,rise)+.85f*(float)Math.Sin(clock*.0019);
                if(side){x=Edge==Side.Left?inset:W-inset;y=128;}
                else y=Edge==Side.Top?inset:H-inset;
                rotation=direction;
            }
            using(Graphics g=Graphics.FromImage(canvas))
            {
                g.Clear(Color.Transparent);
                g.ScaleTransform(S,S);
                g.InterpolationMode=InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode=PixelOffsetMode.Half;
                g.SmoothingMode=SmoothingMode.AntiAlias;
                GraphicsState save=g.Save();
                g.TranslateTransform(x,y);
                g.RotateTransform(rotation);
                g.TranslateTransform(-128,-eyeY);
                if(peek)
                {
                    // Retain the whole face and hair around the cheeks while
                    // hiding the body and floor shadow behind the screen edge.
                    using(GraphicsPath mask=new GraphicsPath())
                    {
                        float lower=eyeY+(cat?16:24);
                        mask.AddLine(27,0,229,0);
                        mask.AddLine(229,0,229,eyeY-8);
                        mask.AddBezier(229,eyeY-8,210,lower+10,172,lower+10,155,lower-2);
                        mask.AddBezier(155,lower-2,142,lower+4,113,lower+4,100,lower-2);
                        mask.AddBezier(100,lower-2,84,lower+10,46,lower+10,27,eyeY-8);
                        mask.CloseFigure();
                        g.SetClip(mask,CombineMode.Intersect);
                    }
                    g.TranslateTransform(128,eyeY);
                    g.RotateTransform(EyeLevel());
                    g.TranslateTransform(-128,-eyeY);
                }
                if(source!=null)g.DrawImage(source,0,0,W,H);
                if(peek && eyelids.Count>0 && clock%4650>4490)
                {
                    g.SetClip(new Rectangle(93,87,70,31),CombineMode.Intersect);
                    g.DrawImage(eyelids[0],0,0,W,H);
                }
                g.Restore(save);
                if(peek)
                {
                    // The two hands share the edge normal but are independent
                    // of the breathing head. Curl them over the rim just before
                    // the face appears and keep both contact points planted.
                    g.TranslateTransform(side ? (Edge==Side.Left?0:W) : 128,
                                         side ? 128 : (Edge==Side.Top?0:H));
                    g.RotateTransform(direction);
                    for(int i=-1;i<=1;i+=2)
                    {
                        GraphicsState grip=g.Save();
                        float palm=19*(1-Ease((t-.676-(i+1)*.012)/.147));
                        g.TranslateTransform(i*(cat?46:39),palm);
                        g.ScaleTransform(i,1);
                        DrawGrip(g);
                        g.Restore(grip);
                    }
                }
            }
            return canvas;
        }
        private void DrawGrip(Graphics g)
        {
            if(cat)
            {
                using(Brush fur=new SolidBrush(Color.FromArgb(255,225,174)))
                using(Brush pad=new SolidBrush(Color.FromArgb(242,141,131)))
                using(Pen edge=new Pen(Color.FromArgb(112,72,58),2))
                {
                    g.FillEllipse(fur,-11,-16,22,24);
                    g.DrawEllipse(edge,-11,-16,22,24);
                    g.FillEllipse(pad,-5,-7,10,7);
                    for(int j=-1;j<=1;j++)g.FillEllipse(pad,j*5-2,-12+Math.Abs(j)*2,4,4);
                }
                return;
            }
            Color cuff=Actor=="GPT"?Color.FromArgb(249,247,249):
                Actor=="Claude"?Color.FromArgb(244,164,139):Color.FromArgb(180,147,220);
            using(Brush shadow=new SolidBrush(Color.FromArgb(65,72,27,42)))
            using(Brush cloth=new SolidBrush(cuff))
            using(Pen seam=new Pen(Color.FromArgb(150,108,58,73),.9f))
            using(Pen skinLine=new Pen(Color.FromArgb(189,150,79,70),.95f))
            using(Pen crease=new Pen(Color.FromArgb(183,192,110,94),.86f))
            using(Pen shine=new Pen(Color.FromArgb(192,255,253,248),1.3f))
            using(var skin=new LinearGradientBrush(new Point(0,-16),new Point(0,2),
                    Color.FromArgb(255,248,236),Color.FromArgb(255,188,167)))
            using(GraphicsPath fingers=new GraphicsPath())
            {
                g.FillEllipse(shadow,-13,-16,29,26);
                g.FillEllipse(cloth,-10,-14,24,21);
                g.DrawEllipse(seam,-10,-14,24,21);
                g.DrawArc(shine,-8,-12,20,18,-66,74);
                // Four rounded knuckles and short creases read as a closed
                // grip at small sizes. The lower fingertips wrap out of view.
                fingers.AddBezier(-11,3,-12,-2,-13,-12,-7,-12);
                fingers.AddBezier(-7,-12,-6,-16,-3,-16,-1,-14);
                fingers.AddBezier(-1,-14,0,-17,5,-16,5,-12);
                fingers.AddBezier(5,-12,11,-13,11,-5,10,3);
                fingers.CloseFigure();
                g.FillPath(skin,fingers);
                g.DrawPath(skinLine,fingers);
                crease.StartCap=crease.EndCap=LineCap.Round;
                shine.StartCap=shine.EndCap=LineCap.Round;
                for(int j=0;j<3;j++)
                {
                    float x=j*5.3f-6;
                    g.DrawBezier(crease,x,-7,x-.75f,-4,x+.18f,-2,x+.55f,.6f);
                    g.DrawLine(shine,x+1.2f,-10.3f,x+2.5f,-11);
                }
            }
        }

        private Point Project(int offset,int inward)
        {
            if(Edge==Side.Left)return new Point(inward,128+offset);
            if(Edge==Side.Right)return new Point(W-inward,128-offset);
            if(Edge==Side.Top)return new Point(128-offset,inward);
            return new Point(128+offset,H-inward);
        }
        private void VerifyGrip(Bitmap image)
        {
            foreach(int d in new int[]{-1,1})
            {
                Point p=Project((cat?46:39)*d,6);
                Color tip=image.GetPixel(p.X*S,p.Y*S);
                if(tip.A<220 || tip.R<190 || tip.G<110 || !Hit(p,new Size(W,H)))
                    throw new InvalidDataException("missing edge grip "+Actor+" "+Edge);
            }
            // The same three source points must face the inward normal on
            // every edge. An accidental mirror or diagonal tilt fails here.
            foreach(Point a in new Point[]{new Point(-17,0),new Point(17,0),new Point(0,-36)})
            {
                Point p=Project(0,cat?11:21);
                var source=idle[0].GetPixel((128+a.X)*S,(cat?157:103)*S+a.Y*S);
                double angle=(EyeLevel()+new int[]{90,-90,180,0}[(int)Edge])*Math.PI/180;
                double u=a.X*S+.5, v=a.Y*S+.5;
                int px=(int)Math.Floor(p.X*S+u*Math.Cos(angle)-v*Math.Sin(angle));
                int py=(int)Math.Floor(p.Y*S+u*Math.Sin(angle)+v*Math.Cos(angle));
                var target=image.GetPixel(px,py);
                if(Math.Abs(source.R-target.R)+Math.Abs(source.G-target.G)+Math.Abs(source.B-target.B)>120)
                    throw new InvalidDataException("edge orientation "+Actor+" "+Edge);
            }
        }
        internal static void Check(string root,bool preview)
        {
            string[] names={"GPT","Claude","Gemini","Local"};
            double[] times={0,.22,.42,.53,.59,.75,.83,1,.81,.54,.33,0};
            Rectangle area=new Rectangle(-2150,-600,1920,1080);
            using(Bitmap poses=preview?new Bitmap(4*(W+10),4*(H+10)):null)
            using(Bitmap strip=preview?new Bitmap(times.Length*(W+4),4*(H+4)):null)
            using(Graphics tiles=preview?Graphics.FromImage(poses):null)
            using(Graphics film=preview?Graphics.FromImage(strip):null)
            {
                if(preview){tiles.Clear(Color.FromArgb(209,178,169));film.Clear(Color.FromArgb(209,178,169));}
                for(int side=0;side<4;side++)
                for(int row=0;row<4;row++)
                {
                    Size size=new Size(W*150/100,H*150/100);
                    Rectangle home=new Rectangle(area.Left+(side==0?112:side==1?area.Width-size.Width-112:710),
                        area.Top+(side==2?83:side==3?area.Height-size.Height-83:291),size.Width,size.Height);
                    using(Peek pet=new Peek(root,names[row],home,area,0,true))
                    using(Motion motion=new Motion())
                    {
                        if((int)pet.Edge!=side)throw new InvalidDataException("nearest side");
                        Bitmap picture=pet.Step(1800,motion,false);
                        pet.VerifyGrip(picture);
                        Rectangle placed=new Rectangle(pet.Location,size);
                        if(!pet.Docked || !area.Contains(placed) ||
                           (side==0?placed.Left!=area.Left:side==1?placed.Right!=area.Right:
                            side==2?placed.Top!=area.Top:placed.Bottom!=area.Bottom))
                            throw new InvalidDataException("peek monitor bounds");
                        int visible=0;
                        for(int y=0;y<H;y+=2)
                        for(int x=0;x<W;x+=2)
                        {
                            if(picture.GetPixel(x*S,y*S).A<18)continue;
                            visible++;
                            int depth=side==0?x:side==1?W-x:side==2?y:H-y;
                            if(depth>114)throw new InvalidDataException("body or shadow leaked through edge");
                        }
                        if(visible<600 || visible>4600)throw new InvalidDataException("peek silhouette "+visible);
                        if(preview)
                        {
                            Brush fill=(row+side)%2==0?Brushes.FloralWhite:Brushes.MidnightBlue;
                            Rectangle box=new Rectangle(side*(W+10)+5,row*(H+10)+5,W,H);
                            tiles.FillRectangle(fill,box); tiles.DrawImage(picture,box);
                            if(row==0)for(int i=0;i<times.Length;i++)
                            {
                                box=new Rectangle(i*(W+4)+2,side*(H+4)+2,W,H);
                                film.FillRectangle(Brushes.FloralWhite,box);
                                film.DrawImage(pet.Paint(pet.idle[0],times[i],0),box);
                            }
                        }
                        if(side==0)
                        {
                            Point replacement=new Point(0,120);
                            var primary=new Rectangle(0,0,1440,900);
                            pet.Anchor(new Rectangle(replacement,size),primary);
                            pet.Step(1800,motion,false);
                            if(!primary.Contains(new Rectangle(pet.Location,size)) || pet.Home!=replacement)
                                throw new InvalidDataException("peek moved monitor");
                            pet.Anchor(home,area);
                        }
                        pet.Direct(false,1800);
                        pet.Step(2900,motion,true);
                        if(!pet.Returned || pet.Location!=home.Location)throw new InvalidDataException("peek return");
                    }
                }
                if(preview)
                {
                    string folder=Path.GetFullPath(Path.Combine(root,"..","..","..","outputs"));
                    Directory.CreateDirectory(folder);
                    poses.Save(Path.Combine(folder,"peek-check.png"),ImageFormat.Png);
                    strip.Save(Path.Combine(folder,"peek-motion.png"),ImageFormat.Png);
                }
            }
            Console.WriteLine("PASS cardinal peeks, paired grips, transparent edges, monitor bounds and exact return x4");
        }
        public void Dispose()
        {
            canvas.Dispose();idle.Dispose();eyelids.Dispose();
        }
    }
}
