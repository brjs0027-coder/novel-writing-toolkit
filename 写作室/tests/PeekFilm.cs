// From the project root in PowerShell:
// $cc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
// & $cc /nologo /codepage:65001 /optimize+ /out:../work/PeekFilm.exe /main:DeskWriter.PeekFilm /r:System.Windows.Forms.dll /r:System.Web.Extensions.dll /r:System.Drawing.dll (Get-ChildItem desktop -Filter *.cs).FullName (Resolve-Path tests/PeekFilm.cs).Path
// & ../work/PeekFilm.exe (python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
// All scenery is drawn offscreen. No running pet, desktop or screen inputs.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.IO;
using System.Runtime.InteropServices;

namespace DeskWriter
{
    internal static class PeekFilm
    {
        const int W=1600,H=900,FPS=60,PerShot=204;
        static readonly Rectangle ScreenArea=new Rectangle(32,32,1536,836);
        static readonly string[] Names={"GPT","Claude","Gemini","GPT"};
        static readonly string[] Sides={"左侧","右侧","上方","下方"};
        static readonly Color Ink=Color.FromArgb(68,61,91);
        static Color Rgb(int rgb){return Color.FromArgb(unchecked((int)0xff000000)|rgb);}
        static GraphicsPath Round(Rectangle r,int radius)
        {
            int d=radius*2;
            var path=new GraphicsPath();
            path.AddArc(r.X,r.Y,d,d,180,90);path.AddArc(r.Right-d,r.Y,d,d,270,90);
            path.AddArc(r.Right-d,r.Bottom-d,d,d,0,90);path.AddArc(r.X,r.Bottom-d,d,d,90,90);
            path.CloseFigure();
            return path;
        }
        static void Caption(Graphics g,string s,float x,float y,int size,Color color,bool bold)
        {
            using(var f=new Font("Microsoft YaHei",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
            using(var b=new SolidBrush(color))g.DrawString(s,f,b,x,y,StringFormat.GenericTypographic);
        }
        static void Cloud(Graphics g,int x,int y,float k)
        {
            var save=g.Save();
            g.TranslateTransform(x,y);g.ScaleTransform(k,k);
            using(var path=new GraphicsPath())
            using(var white=new SolidBrush(Color.FromArgb(178,Color.White)))
            {
                path.AddBezier(0,0,-30,-30,20,-56,52,-45);
                path.AddBezier(52,-45,60,-130,193,-145,204,-42);
                path.AddBezier(204,-42,257,-73,290,-24,274,0);
                path.CloseFigure();g.FillPath(white,path);
            }
            g.Restore(save);
        }
        static Bitmap Wallpaper(int side)
        {
            var image=new Bitmap(W,H,PixelFormat.Format32bppPArgb);
            int[] sky={0xCFE7FD,0xFFE0CF,0xE3D7FB,0xD2EFE9};
            int[] hills={0xACC4E6,0xF0BEAF,0xC8B4E7,0x9BCDC5};
            using(Graphics g=Graphics.FromImage(image))
            using(var border=Round(ScreenArea,30))
            using(var gradient=new LinearGradientBrush(ScreenArea,Rgb(sky[side]),Rgb(0xFFF4E6),90f))
            {
                g.SmoothingMode=SmoothingMode.AntiAlias;
                g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
                g.Clear(Rgb(0xF8F6F3));
                using(var outline=new Pen(Rgb(0x514A63),13))g.DrawPath(outline,border);
                g.SetClip(border);
                g.FillRectangle(gradient,ScreenArea);
                int sunX=side==0?483:1107;
                using(var halo=new SolidBrush(Color.FromArgb(85,Color.White)))g.FillEllipse(halo,sunX-98,435,196,196);
                using(var sun=new SolidBrush(Rgb(0xFFFCDE)))g.FillEllipse(sun,sunX-82,451,164,164);
                Cloud(g,100,188,.79f);Cloud(g,1262,256,.66f);Cloud(g,572,122,.41f);
                Cloud(g,547,592,.49f);Cloud(g,1022,201,.37f);Cloud(g,1420,510,.85f);
                for(int k=0;k<3;k++)
                using(var path=new GraphicsPath())
                using(var brush=new SolidBrush(Color.FromArgb(117+k*32,Rgb(hills[side]))))
                {
                    int y=630+84*k;
                    path.AddBezier(0,y+18,270,y-135+(k%2)*196,530,y+70,802,y-17);
                    path.AddBezier(802,y-17,1140,y-107+(k%2)*184,1320,y-76,1600,y+41);
                    path.AddLine(1600,H,0,H);path.CloseFigure();g.FillPath(brush,path);
                }
                Random seed=new Random(2026);
                for(int i=0;i<58;i++)
                {
                    int x=seed.Next(42,1555),y=seed.Next(805,890),r=seed.Next(3,8);
                    for(int j=0;j<5;j++)
                    {
                        double a=j*Math.PI*.4;
                        g.FillEllipse(Brushes.FloralWhite,x-r*.5f+(float)Math.Cos(a)*r,y-r*.5f+(float)Math.Sin(a)*r,r,r);
                    }
                    g.FillEllipse(Brushes.Goldenrod,x-r*.5f,y-r*.5f,r,r);
                }
                int tx=side==0?840:184;
                Caption(g,"0"+(side+1)+"    /    "+Names[side]+"     ·     "+Sides[side],tx+4,278,27,Ink,true);
                Caption(g,"贴边隐藏",tx,330,86,Ink,true);
                Caption(g,"右键选择「隐藏桌宠」",tx+4,464,36,Ink,false);
                Caption(g,"点一下小脑袋，就回到原位",tx+4,526,36,Ink,false);
                for(int i=0;i<4;i++)
                using(var p=Round(new Rectangle(tx+6+i*58,622,48,8),4))
                using(var b=new SolidBrush(Color.FromArgb(i==side?228:56,Ink)))g.FillPath(b,p);
            }
            return image;
        }
        static double Ease(double v){v=Math.Min(1,Math.Max(0,v));return v*v*(3-2*v);}
        static void Click(Graphics g,Point tip,int t,int side)
        {
            if(t < -625 || t>360)return;
            float x=tip.X+(side==1?-1:1)*(float)(218*(1-Ease((t+625)/530.0)));
            float y=tip.Y+(side==3?-1:1)*(float)(115*(1-Ease((t+625)/530.0)));
            int a=(int)(255*Ease((t+625)/128.0)*Ease((360-t)/220.0));
            var save=g.Save();
            g.TranslateTransform(x,y);
            if(t>=0)
            {
                float r=15+(float)Ease(t/360.0)*47;
                using(var ripple=new Pen(Color.FromArgb(a,Color.White),6))g.DrawEllipse(ripple,-r,-r,2*r,2*r);
                using(var line=new Pen(Color.FromArgb(a,Ink),2))g.DrawEllipse(line,-r-3,-r-3,r*2+6,r*2+6);
            }
            float k=1.3f-(float)Math.Exp(-t*t/2500.0)*.23f;
            g.ScaleTransform(side==1?-k:k,side==3?-k:k);
            var points=new[]{new Point(0,0),new Point(4,35),new Point(12,26),new Point(20,42),
                new Point(27,38),new Point(19,23),new Point(31,23)};
            using(var edge=new Pen(Color.FromArgb(a,Ink),2.6f))
            using(var fill=new SolidBrush(Color.FromArgb(a,Color.White)))
            {
                edge.LineJoin=LineJoin.Round;
                g.FillPolygon(fill,points);g.DrawPolygon(edge,points);
            }
            g.Restore(save);
        }
        static void Shot(Stream output,Bitmap canvas,byte[] raw,int side,bool preview)
        {
            int x=side==0?172:side==1?980:890;
            int y=side==2?150:side==3?248:198;
            var home=new Rectangle(x,y,448,504);
            const int begin=400,click=2050;
            Point[] hits={new Point(77,y+218),new Point(1523,y+218),new Point(x+242,74),new Point(x+242,826)};
            using(var bg=Wallpaper(side))
            using(var pet=new Peek(Path.GetFullPath("desktop/frames"),Names[side],home,ScreenArea,begin,true))
            using(var motion=new Motion())
            using(var g=Graphics.FromImage(canvas))
            {
                if((int)pet.Edge!=side)throw new InvalidOperationException("wrong edge");
                g.InterpolationMode=InterpolationMode.HighQualityBilinear;
                g.SmoothingMode=SmoothingMode.AntiAlias;
                for(int i=0;i<PerShot;i++)
                {
                    int now=i*1000/FPS;
                    if(now==click)
                    {
                        if(!pet.Docked || !pet.Hit(new Point(hits[side].X-pet.Location.X,hits[side].Y-pet.Location.Y),home.Size))
                            throw new InvalidOperationException("bad click "+side);
                        pet.Direct(false,now);
                    }
                    Bitmap pose=pet.Step(Math.Max(begin,now),motion,false);
                    g.DrawImageUnscaled(bg,0,0);
                    g.DrawImage(pose,new Rectangle(pet.Location,home.Size));
                    Click(g,hits[side],now-click,side);
                    if(preview && (i==0 || now==click))canvas.Save("../work/peek-"+side+"-"+now+".png",ImageFormat.Png);
                    var data=canvas.LockBits(new Rectangle(0,0,W,H),ImageLockMode.ReadOnly,PixelFormat.Format32bppPArgb);
                    try {Marshal.Copy(data.Scan0,raw,0,raw.Length);}
                    finally {canvas.UnlockBits(data);}
                    output.Write(raw,0,raw.Length);
                }
                if(!pet.Returned || pet.Location!=home.Location)throw new InvalidOperationException("return");
                Console.WriteLine("PASS "+Names[side]+" "+pet.Edge+" click and return");
            }
        }
        static void Main(string[] args)
        {
            string movie=Path.GetFullPath("../work/peek-film.mp4");
            string options="-y -hide_banner -loglevel error -f rawvideo -pixel_format bgra -video_size 1600x900 -framerate 60 -i pipe:0 -an -vf scale=iw:ih:out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -threads 4 -crf 15 -movflags +faststart \""+movie+"\"";
            var start=new ProcessStartInfo(args[0],options){UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true};
            using(var encoder=Process.Start(start))
            using(var canvas=new Bitmap(W,H,PixelFormat.Format32bppPArgb))
            {
                var raw=new byte[W*H*4];
                using(var output=encoder.StandardInput.BaseStream)
                    for(int side=0;side<4;side++)Shot(output,canvas,raw,side,args.Length>1);
                encoder.WaitForExit();
                if(encoder.ExitCode!=0)throw new IOException("ffmpeg");
            }
            File.Copy(movie,"docs/贴边隐藏.mp4",true);
        }
    }
}
