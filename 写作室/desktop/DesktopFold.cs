using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace DeskWriter
{
    // Screen-sized coordinates follow the pet's physical client rectangle, including
    // negative multi-monitor origins. Only the strip that can lift is ever sampled.
    internal sealed class DesktopFold : IDisposable
    {
        private const int S=Sprites.Scale,W=Sprites.SourceWidth,H=Sprites.SourceHeight;
        private const int Opaque=unchecked((int)0xff000000);
        private readonly int[] frame=new int[W*H];
        private int[] screen;
        private bool held;
        private readonly float[] lip=new float[W];
        private float lift,mid,span,spread;
        private const int Y0=18;
        [DllImport("dwmapi.dll")] private static extern int DwmFlush();

        internal void Capture(Surface surface,IntPtr hwnd,Point location,Size size)
        {
            Rectangle bounds=new Rectangle(location,size);
            Rectangle area=Rectangle.FromLTRB(size.Width*9/256,size.Height*Y0/288,
                (size.Width*247+255)/256,(size.Height*236+287)/288);
            area.Offset(location);
            area.Intersect(Screen.FromRectangle(bounds).Bounds);
            if(area.Width<8 || area.Height<8)return;
            try
            {
                using(Bitmap patch=new Bitmap(area.Width,area.Height,PixelFormat.Format32bppRgb))
                using(Bitmap aligned=new Bitmap(W,H,PixelFormat.Format32bppRgb))
                {
                    using (Graphics g=Graphics.FromImage(patch))
                    {
                        // The menu is already closed. Never include the layered pet
                        // in its own sheet or leave the window invisible on error.
                        try
                        {
                            surface.Present(hwnd,location,0);
                            DwmFlush();
                            g.CopyFromScreen(area.Location,Point.Empty,area.Size,CopyPixelOperation.SourceCopy);
                        }
                        finally { surface.Present(hwnd,location); }
                    }
                    using(Graphics g=Graphics.FromImage(aligned))
                    using(ImageAttributes wrap=new ImageAttributes())
                    {
                        wrap.SetWrapMode(WrapMode.TileFlipXY);
                        g.InterpolationMode=InterpolationMode.HighQualityBilinear;
                        g.PixelOffsetMode=PixelOffsetMode.Half;
                        var rect=Rectangle.Round(new RectangleF((area.X-location.X)*W/(float)size.Width,
                            (area.Y-location.Y)*H/(float)size.Height,area.Width*W/(float)size.Width,area.Height*H/(float)size.Height));
                        g.DrawImage(patch,rect,0,0,area.Width,area.Height,GraphicsUnit.Pixel,wrap);
                    }
                    Read(aligned);
                }
            }
            catch(Exception) { Forget(); } // composition off / screen unavailable: shade only
        }
        internal void Read(Bitmap image)
        {
            if(image.Width!=W || image.Height!=H)throw new ArgumentException("Backdrop dimensions");
            Forget();
            BitmapData data=image.LockBits(new Rectangle(0,0,W,H),ImageLockMode.ReadOnly,PixelFormat.Format32bppRgb);
            try
            {
                screen=new int[W*H];
                for(int y=0;y<H;y++)Marshal.Copy(IntPtr.Add(data.Scan0,y*data.Stride),screen,y*W,W);
            }
            finally { image.UnlockBits(data); }
        }
        private void Forget()
        {
            held=false;
            if(screen==null)return;
            Array.Clear(screen,0,screen.Length);
            screen=null;
        }
        public void Dispose()
        {
            Forget();
            Array.Clear(frame,0,frame.Length);
        }
        private static float Ease(double time,double start,double end)
        {
            double x=Math.Max(0,Math.Min(1,(time-start)/(end-start)));
            return (float)(x*x*(3-2*x));
        }
        private float Curve(float x)
        {
            return Curve(x,mid,span);
        }
        private static float Curve(float x,float mid,float span)
        {
            if(span<=0)return 0;
            float a=(x-mid)/(x<mid?Math.Min(mid-11,span):Math.Min(245-mid,span));
            return a<=-1 || a>=1?0:(float)Math.Pow(1-a*a,.68);
        }
        internal float Origin=59;
        internal double LiftStart=.101;
        private void Phase(double t,out float spread,out float lift,out float mid)
        {
            spread=Ease(t,.091,.254)*(1-Ease(t,.905,1));
            lift=Ease(t,LiftStart,.316)*(1-Ease(t,.897,1));
            mid=Origin+(128-Origin)*Ease(t,.168,.32)+17*Ease(t,.91,.99);
        }
        internal float TopAt(float x,double t)
        {
            float width,rise,center;
            Phase(t,out width,out rise,out center);
            return 209+(22*width-153*rise)*Curve(x,center,116*width);
        }
        internal float Top(float x)
        {
            return 209+(22*spread-153*lift)*Curve(x);
        }
        internal void Clip(Graphics g,float cover)
        {
            if(cover<=0)return;
            using(GraphicsPath cut=new GraphicsPath())
            {
                float extra=(1-cover)*88;
                cut.AddLine(0,0,256,0);
                cut.AddLine(256,0,256,lip[W-1]+extra);
                for(int i=W-1;i>=1;i-=4)
                    cut.AddLine((i+.5f)/S,lip[i]+extra,(Math.Max(0,i-4)+.5f)/S,lip[Math.Max(0,i-4)]+extra);
                cut.AddLine(0,lip[0]+extra,0,0);
                cut.CloseFigure();
                g.SetClip(cut,CombineMode.Intersect);
            }
        }
        private static int Sat(int value){return value<0?0:value>255?255:value;}
        // Fixed-point vertical interpolation keeps the text on the fold legible.
        private int Sample(int x, float y,int gain,int light,int alpha)
        {
            int i=(int)y;
            int b=i*W+x;
            int a=screen[b],c=screen[b+W],f=(int)((y-i)*256);
            int rb=(((a&0xff00ff)*(256-f)+(c&0xff00ff)*f)>>8)&0xff00ff;
            int green=(((a&0xff00)*(256-f)+(c&0xff00)*f)>>16)&255;
            int red=Sat(((rb>>16)*gain>>8)+light);
            green=Sat((green*gain>>8)+light);
            int blue=Sat(((rb&255)*gain>>8)+light);
            return (alpha<<24)|(red*alpha/255<<16)|(green*alpha/255<<8)|(blue*alpha/255);
        }
        internal void Draw(Bitmap dest,double t)
        {
            // The paper is stationary while the hand waves. Copy just this
            // layer to a fresh destination before the next character pose.
            bool hold=t>=.32 && t<=.897;
            if(held && hold){Write(dest);return;}
            held=hold;
            Array.Clear(frame,0,frame.Length);
            Phase(t,out spread,out lift,out mid);
            span=116*spread;
            for(int i=0;i<W;i++)
            {
                float x=(i+.5f)/S, bow=Curve(x), power=bow*lift;
                float bottom=209+22*bow*spread;
                lip[i]=bottom;
                if(power<=.00001f)continue;
                float height=153*power,top=bottom-height;
                float roll=Math.Min(11*bow, height*.34f);
                float back=top-roll,extent=back-Y0;
                float softness=Math.Min(1,power*14);
                // Project the moving desktop onto a lifted sheet. Pixels far
                // from the curl remain untouched so the rest of the screen is live.
                for(int j=Y0*S;j<(bottom+5*power)*S;j++)
                {
                    float y=(j+.5f)/S;
                    int p=j*W+i;
                    if(y<back)
                    {
                        float u=(y-Y0)/extent, k=u*u;
                        float src=y+(bottom-back)*k*u;
                        float l=(1.9f-2.2f*u)*power;
                        int shine=(int)(60*k*power*(1-u)*4);
                        int gain=(int)(256+93*k*l);
                        if(screen!=null)
                            frame[p]=Sample(i,Math.Min(232*S,src*S-.5f),gain,shine,(int)(255*Math.Min(1,4*k)*softness));
                        else
                        {
                            int alpha=(int)(power*k*95);
                            frame[p]=(alpha<<24)|(alpha<<16)|(alpha<<8)|alpha;
                        }
                    }
                    else if(y<top)
                    {
                        // Thin turned underside, lit at the rolled crest. The
                        // end of the roll coincides with the pinched edge.
                        float u=(y-back)/roll;
                        int shine=(int)((1-u)*(1-u)*107+12*u);
                        if(screen!=null)
                            frame[p]=Sample(i,(bottom-u*roll*1.38f)*S-.5f,(int)(235-114*u),shine,(int)(255*softness));
                        else
                        {
                            int a=(int)(198*softness),v=(int)(a*(1-.54f*u));
                            frame[p]=(a<<24)|(v<<16)|(v<<8)|v;
                        }
                    }
                    else if(y<bottom)
                    {
                        float u=(y-top)/height;
                        float fade=Math.Min(1,(bottom-y)*.19f)*Math.Min(1,(y-top)*.055f);
                        float light=(.45f+u*.55f)*fade*(.5f+.5f*bow);
                        int r=(int)(16+41*light),g=(int)(16+39*light),b=(int)(28+51*light);
                        frame[p]=Opaque|(r<<16)|(g<<8)|b;
                    }
                    else
                    {
                        float u=(y-bottom)/(5*power);
                        if(u<.18f)
                        {
                            int a=(int)(power*104);
                            frame[p]=(a<<24)|(a<<16)|(a<<8)|a;
                        }
                        else if(u<1) frame[p]=((int)(power*64*(1-u))<<24);
                    }
                }
            }
            Write(dest);
        }
        private void Write(Bitmap dest)
        {
            var data=dest.LockBits(new Rectangle(0,0,W,H),ImageLockMode.WriteOnly,PixelFormat.Format32bppPArgb);
            try { Marshal.Copy(frame,0,data.Scan0,frame.Length); }
            finally { dest.UnlockBits(data); }
        }
    }
}
