using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

namespace DeskWriter
{
    // Blend *premultiplied* pixels, including alpha, to avoid dark fringes and the
    // transparent gaps produced by overlapping two partially opaque sprite layers.
    internal sealed class Motion : IDisposable
    {
        private const int S = Sprites.Scale, W = Sprites.SourceWidth, H = Sprites.SourceHeight, N = W*H;
        private readonly Bitmap bitmap = new Bitmap(W,H,PixelFormat.Format32bppPArgb);
        private int[] a = new int[N], b = new int[N];
        private readonly int[] pose = new int[N], snapshot = new int[N];
        private Bitmap one, two;
        private string clip, previous, blinkActor;
        private int[] blink;
        private readonly int[] fresh = new int[N];
        private PointF startEye, eye;
        private double span;
        internal PointF EyePosition { get { return eye; } }
        internal bool Standing { get { return eye.Y <= 104; } }
        private long changed, grabbed, lastMove, landed = -1000;
        private float lift, lean, speed, dropAngle;
        internal float Angle { get; private set; }
        internal float Offset { get; private set; }

        private static void Read(Bitmap image, int[] pixels)
        {
            if (image == null) { Array.Clear(pixels,0,N); return; }
            BitmapData bits = image.LockBits(new Rectangle(0,0,W,H),ImageLockMode.ReadOnly,PixelFormat.Format32bppPArgb);
            try { Marshal.Copy(bits.Scan0,pixels,0,N); }
            finally { image.UnlockBits(bits); }
        }
        private void ReadFrames(Bitmap first, Bitmap second)
        {
            if (two == first && first != one)
            {
                int[] tmp = a; a = b; b = tmp;
                two = one; one = first;
            }
            if (one != first) { Read(first,a); one = first; }
            if (two != second) { Read(second,b); two = second; }
        }
        private static int Mix(int first,int second,uint q)
        {
            if (first == second || q == 0) return first;
            if (q == 256) return second;
            const uint bands = 0x00FF00FFu;
            uint x=(uint)first,y=(uint)second,p=256u-q;
            uint rb = ((x & bands)*p + (y & bands)*q) >> 8;
            uint ag = ((x >> 8 & bands)*p + (y >> 8 & bands)*q);
            return (int)((rb & bands) | (ag & ~bands));
        }
        private static double Ease(double t)
        {
            if (t <= 0) return 0;
            if (t >= 1) return 1;
            return t*t*(3-2*t);
        }
        // Anchors stay in logical coordinates. Apply the source density once
        // during sampling, independently of the final display zoom.
        // Summon already contains the entire sit/stand animation. Track the
        // authored position so interrupting or reversing it doesn't add a hop.
        internal static PointF Anchor(string name,double desk)
        {
            // The neutral local-model icon is the same reading cat in all
            // standing gestures. It has no separate seated human body pose.
            if (name.StartsWith("Local/",StringComparison.Ordinal)) return new PointF(128,103);
            string action = name.Substring(name.LastIndexOf('/')+1);
            switch (action)
            {
                case "rest": return new PointF(125,162);
                case "snack": return new PointF(125,152);
                case "write": return new PointF(128,170);
                case "read": return new PointF(128,168);
                case "drag": return new PointF(128,102);
                case "summon": return new PointF(128,103+(float)(67*Ease((desk-.33)/.43)));
                default: return new PointF(128,103);
            }
        }

        // Pixel translation only. Bilinear sampling avoids stair-stepping by
        // whole pixels when a pose eases to rest or reverses part way through.
        private struct Shift
        {
            private readonly int x0, y0;
            private readonly uint fx, fy;
            private readonly bool exact;
            internal Shift(PointF here, PointF origin,double weight=1)
            {
                int dx = (int)Math.Round((origin.X-here.X)*weight*S*256);
                int dy = (int)Math.Round((origin.Y-here.Y)*weight*S*256);
                x0 = dx >> 8; y0 = dy >> 8;
                fx = (uint)(dx & 255); fy = (uint)(dy & 255);
                exact = dx == 0 && dy == 0;
            }
            private static int Row(int[] pixels,int x,int y,uint frac)
            {
                if (x < -1 || x >= W || y < 0 || y >= H) return 0;
                int i = y*W+x;
                int left = x < 0 ? 0 : pixels[i];
                return frac == 0 ? left : Mix(left,x+1 < W ? pixels[i+1] : 0,frac);
            }
            internal int Sample(int[] pixels,int x,int y)
            {
                if (exact) return pixels[y*W+x];
                int u = x+x0, v = y+y0;
                int p = Row(pixels,u,v,fx);
                return fy == 0 ? p : Mix(p,Row(pixels,u,v+1,fx),fy);
            }
        }

        private void LoadBlink(string name)
        {
            int slash = name.IndexOf('/');
            if (slash < 0) return;
            string actor = Studio.Actor(name.Substring(0,slash));
            if (actor == blinkActor) return;
            blinkActor = actor;
            blink = null;
            if (actor == "Local") return;
            string file = Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"frames",actor,"blink","000.png");
            if (!File.Exists(file)) return;
            try
            {
                using (Bitmap picture = new Bitmap(file))
                {
                    if (picture.Width != W || picture.Height != H) return;
                    if(actor=="GPT")Sprites.BalanceDragon(picture);
                    int[] pixels = new int[N];
                    Read(picture,pixels);
                    blink = pixels;
                }
            }
            catch (Exception) { /* Optional when using an older frame set. */ }
        }
        private void Transition(PointF destination,double t)
        {
            // Preserve the last *rendered* pose on interruption. A second
            // gesture can start before the first pose reaches its endpoint.
            double eased = Ease(t);
            eye = new PointF((float)(startEye.X + (destination.X-startEye.X)*eased),
                             (float)(startEye.Y + (destination.Y-startEye.Y)*eased));
            if (t >= 1) { Array.Copy(fresh,pose,N); return; }
            if (t <= 0) { Array.Copy(snapshot,pose,N); return; }
            // Each source is sampled once at a continuous coordinate. The
            // head and shoulders move together. The displacement tapers through
            // the skirt to zero at the shoes; no duplicate waist or floating feet.
            bool crouch = Math.Abs(destination.Y-startEye.Y)>40;
            bool airborne=clip.EndsWith("drag",StringComparison.Ordinal);
            bool wasHeld=previous!=null && previous.EndsWith("drag",StringComparison.Ordinal);
            double faceSpan = Math.Min(.68,70/span);
            double bodySpan = Math.Min(.80,(crouch ? 12 : 92)/span);
            uint body = (uint)Math.Round(Ease((t-.5)/bodySpan+.5)*256);
            uint face = crouch ? (t<.5 ? 0u : 256u) : (uint)Math.Round(Ease((t-.5)/faceSpan+.5)*256);
            // Stand-to-sleep changes expression during one blink. Limit the
            // borrowed pixels to the eye area so hair, clothes and hands remain
            // in their current pose. The reverse transition reopens the eyes.
            bool closing = previous!=null && previous.EndsWith("/idle",StringComparison.Ordinal) && t<.5;
            bool opening = clip.EndsWith("/idle",StringComparison.Ordinal) && t>=.5;
            double lid = blink!=null && crouch && ((closing && t>=.34) || (opening && t<.66)) ? 1 : 0;
            double waist = eye.Y+(crouch ? 53 : 35);
            double ground = crouch ? 260 : 235;
            for (int y=0; y<H; y++)
            {
                double row = y/(double)S;
                uint cross = (uint)Math.Round(face + ((double)body-face)*Ease((row-eye.Y-(crouch ? 42 : 25))/32));
                double weight = 1-Ease((row-waist)/(ground-waist));
                Shift outgoing = new Shift(eye,startEye,wasHeld ? 1 : weight);
                Shift incoming = new Shift(eye,destination,airborne ? 1 : weight);
                double lidY=lid==0 ? 0 : lid*(1-Ease((Math.Abs(row-eye.Y)-11)/6));
                for (int x=0; x<W; x++)
                {
                    int i=y*W+x;
                    int pixel = cross==0 ? outgoing.Sample(snapshot,x,y) :
                        cross==256 ? incoming.Sample(fresh,x,y) :
                        Mix(outgoing.Sample(snapshot,x,y),incoming.Sample(fresh,x,y),cross);
                    if (lidY>0 && Math.Abs(x-eye.X*S)<35*S)
                    {
                        double opacity=lidY*(1-Ease((Math.Abs(x/(double)S-eye.X)-25)/10));
                        int closed=closing ? outgoing.Sample(blink,x,y) : incoming.Sample(blink,x,y);
                        pixel=Mix(pixel,closed,(uint)Math.Round(opacity*256));
                    }
                    pose[i]=pixel;
                }
            }
        }
        internal void Resume(long delay)
        {
            changed += delay;
            grabbed += delay;
            lastMove += delay;
            leanedAt += delay;
            landed += delay;
        }
        internal void Grab(long now)
        {
            grabbed = lastMove = now;
            leanedAt = now;
            speed = 0;
            lean = Angle;
            liftAtPickup = Offset;
            landed = -1000;
        }
        internal void Swing(int dx,long now)
        {
            double impulse = dx * 1000.0 / Math.Max(12,now-lastMove);
            speed = speed*.48f + (float)Math.Max(-6.6,Math.Min(6.6,impulse*.009))*.52f;
            lastMove = now;
        }
        internal void Land(long now)
        {
            dropAngle = lean;
            landed = now;
        }
        private long leanedAt;
        private float liftAtPickup;
        private void Dynamics(bool dragging,long now)
        {
            // Only pointer physics may move an already composed image. A normal
            // change of gesture carries no extra bounce, zoom or head rotation.
            Offset = 0;
            Angle = 0;
            if (dragging)
            {
                float target = speed*(float)Math.Exp(-Math.Max(0,now-lastMove-25)/112.0);
                lean += (target-lean)*(float)(1-Math.Exp(-Math.Max(0,now-leanedAt)/70.0));
                leanedAt = now;
                lift = liftAtPickup-(float)((3.8+liftAtPickup)*Ease((now-grabbed)/160.0));
                Offset = lift;
                Angle = lean;
            }
            else if (now-landed < 260)
            {
                // One smooth settle to the floor. No oscillation through zero.
                float remaining = (float)(1-Ease((now-landed)/260.0));
                Offset = lift*remaining;
                Angle = dropAngle*remaining;
            }
        }
        // The authored desk handoff changes drawings between frames 19 and
        // 20. Keep the face a single exposure in both directions. Align the
        // moving head in neighboring frames, leaving stars and desk independent.
        private void SummonPose(PointF here,int source,int neighbor,double desk,uint part)
        {
            PointF from = Anchor(clip,source/35.0), to = Anchor(clip,neighbor/35.0);
            if (from == to || part == 0 || part == 256) return;
            Shift oldHead = new Shift(here,from), newHead = new Shift(here,to);
            bool cut = Math.Min(source,neighbor)==19 && Math.Max(source,neighbor)==20;
            uint head = cut ? ((desk*35 >= 19.5)==(source==20) ? 0u : 256u) : part;
            for (int y=0; y<(here.Y+52)*S; y++)
            {
                double vertical = 1-Ease((y/(double)S-here.Y-34)/18);
                for (int x=54*S; x<202*S; x++)
                {
                    uint mask = (uint)Math.Round(256*vertical*(1-Ease((Math.Abs(x/(double)S-128)-56)/18.0)));
                    int i = y*W+x;
                    int aligned = head==0 ? oldHead.Sample(a,x,y) :
                        head==256 ? newHead.Sample(b,x,y) :
                        Mix(oldHead.Sample(a,x,y),newHead.Sample(b,x,y),head);
                    fresh[i] = Mix(fresh[i],aligned,mask);
                }
            }
        }
        private static float JumpY(double frame)
        {
            // Same one-shot arc and export offset as animation/club.js.
            double t=(.03+frame/12-.245)/.51;
            if (t<=0 || t>=1) return 0;
            double arc=Math.Sin(Math.PI*t);
            return (float)(-7*arc*arc);
        }
        private void CheerPose(int frame,double fraction,uint part)
        {
            if (frame<2 || frame>8 || part==0 || part==256) return;
            PointF position=new PointF(0,JumpY(frame+fraction));
            Shift oldBody=new Shift(position,new PointF(0,JumpY(frame)));
            Shift newBody=new Shift(position,new PointF(0,JumpY(frame+1)));
            for (int y=0; y<271*S; y++)
            {
                double mask=1-Ease((y/(double)S-263)/8);
                for (int x=36*S; x<220*S; x++)
                {
                    int i=y*W+x;
                    uint weight=(uint)Math.Round(256*mask*(1-Ease((Math.Abs(x/(double)S-128)-68)/24)));
                    fresh[i]=Mix(fresh[i],Mix(oldBody.Sample(a,x,y),newBody.Sample(b,x,y),part),weight);
                }
            }
        }
        internal double Duration { get { return span; } }
        internal Bitmap Render(string name,Bitmap first,Bitmap second,double fraction,long now,bool dragging,double desk=0,
                               int source=-1,int neighbor=-1)
        {
            PointF destination = Anchor(name,desk);
            if (clip != name)
            {
                changed = clip == null ? now-1000 : now;
                startEye = clip == null ? destination : eye;
                double travel = Math.Abs(destination.Y-startEye.Y);
                bool deskBoundary = name.EndsWith("summon",StringComparison.Ordinal) ||
                    (clip!=null && clip.EndsWith("summon",StringComparison.Ordinal));
                span = travel>12 ? (dragging ? 285 : 310+travel*1.9) : deskBoundary ? 100 : dragging ? 145 : 205;
                Array.Copy(pose,snapshot,N);
                previous=clip;
                clip = name;
                LoadBlink(name);
            }
            ReadFrames(first,second);
            // The source already has easing. Linear time avoids stopping and
            // accelerating again on each individual 12 or 24 fps frame.
            uint part = (uint)Math.Round(Math.Max(0,Math.Min(1,fraction))*256);
            for (int i=0; i<N; i++) fresh[i] = Mix(a[i],b[i],part);
            if (source>=0 && neighbor>=0 && name.EndsWith("summon",StringComparison.Ordinal))
                SummonPose(destination,source,neighbor,desk,part);
            else if (name.EndsWith("/cheer",StringComparison.Ordinal) && neighbor==source+1)
                CheerPose(source,fraction,part);
            Transition(destination, Math.Min(1,Math.Max(0,(now-changed)/span)));
            Dynamics(dragging,now);
            BitmapData target = bitmap.LockBits(new Rectangle(0,0,W,H),ImageLockMode.WriteOnly,PixelFormat.Format32bppPArgb);
            try { Marshal.Copy(pose,0,target.Scan0,N); }
            finally { bitmap.UnlockBits(target); }
            return bitmap;
        }
        public void Dispose() { bitmap.Dispose(); }
    }
}
