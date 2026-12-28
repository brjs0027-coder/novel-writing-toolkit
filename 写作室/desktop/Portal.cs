using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

namespace DeskWriter
{
    // The layered window only borrows a patch of its backdrop during an explicit exit.
    internal sealed class Portal : IDisposable
    {
        internal const int Duration = 3880;
        private const int W = Sprites.Width, H = Sprites.Height;
        private readonly Bitmap picture = new Bitmap(Sprites.SourceWidth,Sprites.SourceHeight,PixelFormat.Format32bppPArgb);
        private readonly Sprites waving, lids, stand;
        private readonly bool local;
        internal readonly string Actor;
        internal bool Closing { get; private set; }
        internal int Position { get; private set; }
        internal bool Done { get { return Closing ? Position >= Duration : Position <= 0; } }
        private long last;
        private readonly int prepare;

        internal Portal(string root, string actor, bool closing, long now, bool upright)
        {
            Actor = Studio.Actor(actor);
            local = Actor=="Local";
            if(Actor=="GPT")
            {
                sheet.Origin=87;
                sheet.LiftStart=.113;
                shoulderArt=new Sprites(root);
                handArt=new Sprites(root);
                shoulderArt.Select(Actor,"drag",true);
                handArt.Select(Actor,"write",true);
                edgeLayer=new Bitmap(60*Sprites.Scale,100*Sprites.Scale,PixelFormat.Format32bppPArgb);
                armLayer=new Bitmap(95*Sprites.Scale,110*Sprites.Scale,PixelFormat.Format32bppPArgb);
            }
            waving = new Sprites(root);
            lids = new Sprites(root);
            stand = new Sprites(root);
            stand.Select(Actor,"idle",true);
            waving.Select(Actor,"pet",true);
            if (!local) lids.Select(Actor,"blink",false);
            Closing=closing;
            // The goodbye takes place after the dive, never before it.
            prepare=upright?220:470;
            Position=closing ? -prepare : Duration;
            last=now;
        }
        internal void Direct(bool close,long now)
        {
            if (Closing==close) return;
            Closing=close;
            last=now;
        }
        internal Bitmap Step(long now,Motion motion)
        {
            int dt=(int)Math.Min(5000,Math.Max(0,now-last));
            last=now;
            Position=Math.Min(Duration,Position+(Closing ? dt : -dt));
            if (Position<=0)
            {
                // Transition through the same eye-anchored compositor used by
                // the other gestures, including while leaving a reading pose.
                return motion.Render(Actor+"/idle",stand[0],stand[1],0,now,false);
            }
            return Draw((double)Position/Duration);
        }
        private static float Ramp(double v,double a,double b)
        {
            double t=Math.Max(0,Math.Min(1,(v-a)/(b-a)));
            return (float)(t*t*(3-2*t));
        }
        private static Color C(int rgb, int a=255)
        {
            return Color.FromArgb(Math.Min(255,Math.Max(0,a)),(rgb>>16)&255,(rgb>>8)&255,rgb&255);
        }
        // The original white dress stays on the torso. Only the exposed arm
        // travels to the fold. Both poses use the same wrist and skin tones.
        private static void DragonArm(Graphics g,float sx,float sy,float ex,float ey,
                                      float wx,float wy,bool reaching=false)
        {
            // Shape the arm around its centre line. The bend is limited by
            // wrist distance so the inside never loops as the hand returns.
            float vx=wx-sx,vy=wy-sy;
            float len=Math.Max(.01f,(float)Math.Sqrt(vx*vx+vy*vy));
            float nx=-vy/len,ny=vx/len;
            float bow=Math.Min(len*.28f,Math.Max(-len*.28f,(ex-sx)*nx+(ey-sy)*ny));
            const int a=255;
            float shoulder=reaching?5.65f:6.1f;
            float factor=reaching?.80f:1f;
            nx*=factor;ny*=factor;
            var a0=new PointF(sx,sy);
            var b0=new PointF(sx+vx*.32f+bow*nx,sy+vy*.32f+bow*ny);
            var c0=new PointF(sx+vx*.66f+bow*nx,sy+vy*.66f+bow*ny);
            var d0=new PointF(wx,wy);
            Func<PointF,float,PointF> side=(p,r)=>new PointF(p.X+nx*r,p.Y+ny*r);
            PointF end=new PointF(sx-vx*7/len,sy-vy*7/len);
            using(var limb=new GraphicsPath())
            using(var shade=new LinearGradientBrush(side(b0,8),side(b0,-8),C(0xffc2b1,a),C(0xffebdd,a)))
            using(var edge=new Pen(C(0x9f5a56,(int)(a*.84f)),.70f))
            {
                shade.WrapMode=WrapMode.TileFlipXY;
                shade.InterpolationColors=new ColorBlend{
                    Positions=new float[]{0,.19f,.62f,.86f,1},
                    Colors=new Color[]{C(0xffb7a7,a),C(0xffcfbd,a),C(0xffe8d9,a),C(0xffeee3,a),C(0xffc6b5,a)}
                };
                edge.LineJoin=LineJoin.Round;
                limb.AddBezier(side(a0,shoulder),side(b0,6.6f),side(c0,5.8f),side(d0,4.15f));
                if(reaching)
                {
                    PointF tip=new PointF(wx+vx*4/len,wy+vy*4/len);
                    limb.AddBezier(side(d0,4.15f),side(tip,4.15f),side(tip,-4.15f),side(d0,-4.15f));
                }
                else limb.AddLine(side(d0,4.15f),side(d0,-4.15f));
                limb.AddBezier(side(d0,-4.15f),side(c0,-5.8f),side(b0,-6.6f),side(a0,-shoulder));
                limb.AddBezier(side(a0,-shoulder),side(end,-shoulder),side(end,shoulder),side(a0,shoulder));
                g.FillPath(shade,limb);
                g.DrawPath(edge,limb);
            }
        }
        // A clean palm mask keeps the sleeve on the body when she waves.
        private void Arm(Graphics g, float x, float y, float angle)
        {
            GraphicsState old=g.Save();
            g.TranslateTransform(x,y);
            g.RotateTransform(angle);
            if(local)
            {
                using (Brush fur=new SolidBrush(C(0xffdd9a)))
                using (Brush pad=new SolidBrush(C(0xf19086)))
                using (Pen line=new Pen(C(0x724f42),2))
                {
                    g.FillEllipse(fur,-9,-29,18,37);
                    g.DrawEllipse(line,-9,-29,18,37);
                    g.FillEllipse(pad,-5,-19,10,7);
                    for(int j=-1;j<=1;j++) g.FillEllipse(pad,4*j-1.7f,-25+Math.Abs(j)*2,3.4f,4);
                }
            }
            else if(waving.Count>0)
            {
                bool c=Actor=="Claude",d=Actor=="GPT";
                if(d)DragonArm(g,-1,14,0,0,1,-19);
                g.TranslateTransform(c?-101:-106,-164);
                using (GraphicsPath cut=new GraphicsPath())
                {
                    if(c)
                    {
                        cut.AddPolygon(new Point[]{new Point(93,144),new Point(88,136),new Point(92,135),
                            new Point(90,130),new Point(96,131),new Point(97,127),new Point(104,130),
                            new Point(106,136),new Point(111,135),new Point(108,145),new Point(113,153),
                            new Point(111,167),new Point(104,173),new Point(94,171),new Point(90,162)});
                    }
                    else if(d)
                    {
                        cut.AddPolygon(new Point[]{new Point(103,146),new Point(96,138),new Point(97,137),
                            new Point(101,138),new Point(97,132),new Point(99,131),new Point(104,136),
                            new Point(101,129),new Point(103,128),new Point(107,135),new Point(106,129),
                            new Point(109,128),new Point(111,133),new Point(112,139),new Point(114,134),
                            new Point(115,135),new Point(114,143),new Point(111,148),new Point(104,148)});
                    }
                    else
                    {
                        cut.AddPolygon(new Point[]{new Point(101,146),new Point(95,138),new Point(97,135),
                            new Point(94,131),new Point(100,132),new Point(98,127),new Point(104,130),
                            new Point(106,126),new Point(111,132),new Point(112,137),new Point(116,134),
                            new Point(116,143),new Point(113,146),new Point(118,153),new Point(116,166),
                            new Point(109,170),new Point(98,171),new Point(94,165),
                            new Point(94,154)});
                    }
                    g.SetClip(cut,CombineMode.Intersect);
                    g.DrawImage(waving[0],0,0,W,H);
                }
            }
            g.Restore(old);
        }
        private static float Wave(double t)
        {
            double phase=Ramp(t,.46,.5)*(1-Ramp(t,.746,.79));
            double f=Math.Max(0,Math.Min(1,(t-.5)/.246));
            // Two complete left/right cycles with zero speed on each reversal.
            return (float)(phase*(8-39*Math.Cos(f*4*Math.PI)));
        }
        private static void Flick(Graphics g,double t)
        {
            // Two short flourishes follow the visible wrist, never the face.
            if(t<.50 || t>.746)return;
            double sweep=(t-.50)/.123;
            float pulse=(float)Math.Sin(Math.PI*(sweep-Math.Floor(sweep)));
            int opacity=(int)(230*pulse);
            using (Pen pen=new Pen(C(0xffdb94,opacity),2.15f))
            {
                pen.StartCap=pen.EndCap=LineCap.Round;
                g.DrawBezier(pen,53,196,47,192,46,187,46,184);
                g.DrawBezier(pen,57,191,53,187,53,184,53,182);
            }
        }
        // All positions in the same logical space as the edge of the desktop.
        // The third point is the contact point under the index finger.
        internal struct ReachPose
        {
            internal PointF shoulder,elbow,wrist,finger;
            internal float roll,curl,weight,dx,dy,lean;
        }
        private const double Release=.189;
        private static float FingerX(double t)
        {
            return 87-10*Ramp(t,.113,Release);
        }
        internal ReachPose ReachAt(double t)
        {
            float bend=Ramp(t,.003,.105)*(1-Ramp(t,.126,.234)),dip=Ramp(t,.291,.463);
            float lean=-3.8f*bend+3*dip,dx=-8.5f*bend+5*dip,dy=2.8f*bend+84*dip;
            float rad=(float)(lean*Math.PI/180), cs=(float)Math.Cos(rad), sn=(float)Math.Sin(rad);
            PointF s=new PointF(128+dx-16*cs-9*sn,145+dy-16*sn+9*cs);
            float restX=128+dx-cs-43*sn, restY=145+dy-sn+43*cs;
            float outwards=Ramp(t,.024,.107);
            float relax=Ramp(t,.204,.301);
            float curl=Ramp(t,.094,.126)*(1-Ramp(t,Release,.221));
            float x=FingerX(t),y;
            if(t<=Release) y=sheet.TopAt(x,t)+.65f;
            else
            {
                // The page springs open independently after release. Continue
                // at the release velocity, then coast to a stop over 75 ms.
                const double brake=.016;
                float u=(float)Math.Min(1,(t-Release)/brake);
                float top=sheet.TopAt(x,Release);
                float speed=(top-sheet.TopAt(x,Release-.001))*1000;
                y=top+.65f+speed*(float)brake*u*(1-u*.5f);
            }
            // Reach slightly out before going down. Come back below the
            // elbow in an arc rather than crossing the shoulder on the way.
            x=restX+(x-restX)*outwards-5*(float)Math.Sin(Math.PI*outwards);
            y=restY+(y-restY)*outwards-2*(float)Math.Sin(Math.PI*outwards);
            x+=(restX-x)*relax-6*(float)Math.Sin(Math.PI*relax);
            y+=(restY-y)*relax+19*(float)Math.Sin(Math.PI*relax);
            float roll=-111+77*Ramp(t,.037,.096)+59*Ramp(t,.133,.208)
                       -136*Ramp(t,.213,.289);
            rad=(float)(roll*Math.PI/180);
            cs=(float)Math.Cos(rad);sn=(float)Math.Sin(rad);
            // From the pivot of the hand in the writing pose to the pad.
            float fx=-8.65f+curl*.89f,fy=3.5f+.35f*curl;
            PointF w=new PointF(x-cs*fx+sn*fy,y-sn*fx-cs*fy);
            float vx=w.X-s.X,vy=w.Y-s.Y;
            float d=(float)Math.Sqrt(vx*vx+vy*vy);
            // Project two equal links. The elbow turns through depth as the
            // forearm turns palm-down, without swapping sides in one frame.
            float turn=.64f-1.52f*Ramp(t,.031,.148)+1.52f*Ramp(t,.220,.293);
            float offset=turn*(float)Math.Sqrt(Math.Max(0,23.85f*23.85f-.25f*d*d))/Math.Max(1,d);
            PointF e=new PointF(s.X+.5f*vx-vy*offset,s.Y+.5f*vy+vx*offset);
            return new ReachPose{shoulder=s,elbow=e,wrist=w,finger=new PointF(x,y),
                roll=roll,curl=curl,dx=dx,dy=dy,lean=lean,weight=Ramp(t,.012,.040)*(1-Ramp(t,.275,.304))};
        }
        private readonly Sprites shoulderArt,handArt;
        private readonly Bitmap armLayer;
        private static void CutTexture(Graphics g,GraphicsPath region,Bitmap art)
        {
            using(TextureBrush brush=new TextureBrush(art))
            {
                brush.ScaleTransform(.5f,.5f);
                g.FillPath(brush,region);
            }
        }
        private void LiftCorner(Graphics target,ReachPose pose)
        {
            PointF s=pose.shoulder,e=pose.elbow,w=pose.wrist;
            float degrees=180f/(float)Math.PI;
            float ax=e.X-s.X,ay=e.Y-s.Y;
            float angle=degrees*(float)Math.Atan2(ay,ax);
            float d=(float)Math.Sqrt(ax*ax+ay*ay);
            using(Graphics g=Graphics.FromImage(armLayer))
            {
                g.Clear(Color.Transparent);
                g.ScaleTransform(Sprites.Scale,Sprites.Scale);
                g.TranslateTransform(-54,-119);
                g.SmoothingMode=SmoothingMode.AntiAlias;
                g.InterpolationMode=InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode=PixelOffsetMode.HighQuality;
                GraphicsState old=g.Save();
                // The elbow and wrist are independent pivots. Keep the edge
                // of the original white dress on the upper arm only.
                DragonArm(g,e.X,e.Y,(e.X+w.X)*.5f,(e.Y+w.Y)*.5f+1.1f,w.X,w.Y,true);
                g.TranslateTransform(s.X,s.Y);
                g.RotateTransform(angle-140+11*pose.curl);
                g.ScaleTransform(d/25f,d/25f);
                g.TranslateTransform(-100,-145);
                using(var shape=new GraphicsPath())
                {
                    shape.AddBezier(99,141,92,145,80,151,73.5f,155.8f);
                    shape.AddBezier(73.5f,155.8f,81,154.6f,91,178.4f,88.6f,180.7f);
                    shape.AddBezier(88.6f,180.7f,93,177,98,164,105.8f,156.5f);
                    shape.AddBezier(105.8f,156.5f,99,154,101,148,103,142);
                    shape.AddBezier(103,142,103,140,102,139,99,141);
                    CutTexture(g,shape,shoulderArt[0]);
                }
                g.Restore(old);
                g.TranslateTransform(w.X,w.Y);
                g.RotateTransform(pose.roll);
                g.ScaleTransform(.78f-.08f*pose.curl,.80f+.05f*pose.curl);
                g.TranslateTransform(-153.3f,-224.8f);
                using(var hand=new GraphicsPath())
                {
                    hand.AddBezier(157.4f,226,155.6f,228.5f,150,228.6f,147.7f,230.2f);
                    hand.AddBezier(147.7f,230.2f,146.9f,230.6f,145.8f,230.2f,145,229.7f);
                    hand.AddBezier(145,229.7f,144,230.2f,142.8f,229.8f,142,229.1f);
                    hand.AddBezier(142,229.1f,141,229.2f,140.3f,228.6f,140,228);
                    hand.AddBezier(140,228,138.9f,228,138.6f,227,139.2f,226);
                    hand.AddBezier(139.2f,226,141,222.5f,144.4f,219.3f,148.3f,219.7f);
                    hand.AddBezier(148.3f,219.7f,152,219.6f,155.3f,222.7f,157.4f,226);
                    CutTexture(g,hand,handArt[0]);
                }
            }
            using(var fade=new ImageAttributes())
            {
                fade.SetColorMatrix(new ColorMatrix{Matrix33=pose.weight});
                target.DrawImage(armLayer,new Rectangle(54,119,95,110),0,0,armLayer.Width,armLayer.Height,GraphicsUnit.Pixel,fade);
            }
        }
        // Where the fingers pinch the fold it passes in front of the hair.
        // Keep the curled pixels from this rendered frame, never re-capture.
        private readonly Bitmap edgeLayer;
        private void PinchEdge(Graphics g,double t)
        {
            float weight=Ramp(t,.101,.131)*(1-Ramp(t,Release,.213));
            if(weight<=0)return;
            float x1=FingerX(t)+6-14*Ramp(t,Release,.213),x0=42;
            float tx=sheet.Top(x1);
            GraphicsState saved=g.Save();
            using(var ridge=new GraphicsPath())
            using(var edge=new GraphicsPath())
            using(var glint=new Pen(C(0xfff8e6,(int)(weight*200)),.88f))
            using(var shadow=new Pen(C(0x251a3e,(int)(weight*95)),1.8f))
            {
                // Follow the same curved crest as the bitmap. Taper at
                // the hair, with a contact shadow just under the fingers.
                float thick=(1.35f+5.75f*Ramp(t,.11,.186))*weight;
                for(int i=0;i<=40;i++)
                {
                    float u=i/40f,x=x0+(x1-x0)*u,y=sheet.Top(x);
                    PointF p=new PointF(x,y);
                    if(i>0)edge.AddLine(edge.GetLastPoint(),p);
                    else edge.AddLine(p,p);
                }
                ridge.AddPath(edge,false);
                for(int i=40;i>=0;i--)
                {
                    float u=i/40f,x=x0+(x1-x0)*u;
                    float y=sheet.Top(x)-thick*(float)Math.Sin(Math.PI*Math.Pow(u,1.55));
                    ridge.AddLine(ridge.GetLastPoint(),new PointF(x,y));
                }
                ridge.CloseFigure();
                g.TranslateTransform(0,1.3f);
                g.DrawPath(shadow,edge);
                g.TranslateTransform(0,-1.3f);
                using(var shade=new LinearGradientBrush(new PointF(x0,tx),new PointF(x1,tx),
                      C(0x756581,0),C(0x342b50,(int)(weight*247))))
                    g.FillPath(shade,ridge);
                using(var opacity=new ImageAttributes())
                {
                    opacity.SetColorMatrix(new ColorMatrix{Matrix33=weight});
                    g.SetClip(ridge,CombineMode.Intersect);
                    g.DrawImage(edgeLayer,new Rectangle(40,120,60,100),0,0,edgeLayer.Width,edgeLayer.Height,GraphicsUnit.Pixel,opacity);
                }
                g.Restore(saved);
                g.DrawPath(glint,edge);
            }
        }
        private Bitmap gown;
        // Reveal the folds hidden under the folded arm from the matching
        // greeting pose. Feather the patch once at source resolution.
        private void Unfold(Graphics g,float reach)
        {
            const int s=Sprites.Scale;
            if(gown==null)
            {
                gown=new Bitmap(42*s,61*s,PixelFormat.Format32bppArgb);
                Bitmap dress=waving[0];
                for(int j=0;j<gown.Height;j++)
                for(int i=0;i<gown.Width;i++)
                {
                    float x=94+i/(float)s,y=155+j/(float)s;
                    float top=179-(x-102)*1.48f;
                    float w=Ramp(y,top-6,top+4)*Ramp(y,157,168)*(1-Ramp(y,198,215))
                        *Ramp(x,95,103)*(1-Ramp(x,128,132));
                    if(w<=0)continue;
                    Color cloth=dress.GetPixel(94*s+i,155*s+j);
                    gown.SetPixel(i,j,Color.FromArgb((int)(w*cloth.A),cloth));
                }
            }
            using(var fade=new ImageAttributes())
            {
                fade.SetColorMatrix(new ColorMatrix{Matrix33=reach});
                g.DrawImage(gown,new Rectangle(94,155,42,61),0,0,gown.Width,gown.Height,GraphicsUnit.Pixel,fade);
            }
        }
        private void Stand(Graphics g, bool blink, float reach)
        {
            // One unbroken silhouette: no shorter pickup cel and no waist swap.
            if(stand.Count>0)g.DrawImage(stand[0],0,0,W,H);
            if(blink && lids.Count>0)
            {
                GraphicsState old=g.Save();
                g.SetClip(new Rectangle(93,87,70,31),CombineMode.Intersect);
                g.DrawImage(lids[0],0,0,W,H);
                g.Restore(old);
            }
            if(Actor=="GPT" && reach>0 && waving.Count>0)Unfold(g,reach);
            else if(reach>.44f && !local && waving.Count>0)
            {
                // Cover only the hand at rest while its independent sleeve
                // reaches up. Keep the hem, belt and skirt on the same cel.
                GraphicsState old=g.Save();
                using(GraphicsPath palm=new GraphicsPath())
                {
                    if(Actor=="Gemini")palm.AddEllipse(77,183,27,24);
                    else palm.AddEllipse(117,181,29,23);
                    g.SetClip(palm,CombineMode.Intersect);
                    g.DrawImage(waving[0],0,0,W,H);
                }
                g.Restore(old);
            }
        }
        private readonly DesktopFold sheet=new DesktopFold();
        internal void TakeSheet(Surface surface,IntPtr hwnd,Point location,Size size)
        {
            sheet.Capture(surface,hwnd,location,size);
        }
        internal void UseBackdrop(Bitmap source){sheet.Read(source);}

        // Elbow stays on the same side of the body. The fingers follow the
        // moving lip in screen space instead of being carried by head rotation.
        private void Grip(Graphics g,float dx,float dy,float lean,float amount,float contact,float lift)
        {
            bool cat=Actor=="Gemini";
            float x0=cat?91:local?94:127,y0=cat?198:local?192:190;
            float angle=(float)(Math.PI*lean/180);
            float x1=x0+dx-(y0-145)*angle,y1=y0+dy+(x0-128)*angle;
            float x=x1+(sheet.Origin-4*lift-x1)*contact;
            float y=y1+(sheet.Top(x)+1-y1)*contact;
            float ex=(cat?99:local?102:111)+dx-16*contact;
            float ey=(cat?181:local?186:171)+dy-11*lift;
            float distance=(float)Math.Sqrt((x-ex)*(x-ex)+(y-ey)*(y-ey));
            float direction=(float)(Math.Atan2(y-ey,x-ex)*180/Math.PI-90);
            GraphicsState old=g.Save();
            int alpha=(int)(amount*255);
            int edge=local?0x825442:cat?0x623e76:0xa45848;
            int top=local?0xffe3a8:cat?0xd8afe8:0xffc5aa;
            int hem=local?0xe3af65:cat?0xa674bb:0xe88b79;
            // Round upper arm and a flared cuff; both rotate about fixed
            // joints. The highlights follow the seams rather than the screen.
            float shoulderX=(cat?108:local?108:114)+dx,shoulderY=(cat?153:local?174:149)+dy;
            using(var path=new GraphicsPath())
            using(var fill=new LinearGradientBrush(new PointF(ex-10,ey),new PointF(shoulderX+6,shoulderY),C(hem,alpha),C(top,alpha)))
            using(var border=new Pen(C(edge,(int)(alpha*.73f)),.85f))
            {
                path.AddBezier(shoulderX-7,shoulderY-4,shoulderX-12,shoulderY-2,ex-12,ey-8,ex-10,ey+1);
                path.AddBezier(ex-10,ey+1,ex-8,ey+16,ex+7,ey+11,ex+10,ey+4);
                path.AddBezier(ex+10,ey+4,shoulderX+8,shoulderY+9,shoulderX+10,shoulderY+7,shoulderX+8,shoulderY);
                path.AddBezier(shoulderX+8,shoulderY,shoulderX+6,shoulderY-7,shoulderX-1,shoulderY-8,shoulderX-7,shoulderY-4);
                g.FillPath(fill,path);g.DrawPath(border,path);
            }
            g.TranslateTransform(ex,ey);
            g.RotateTransform(direction);
            float cuff=Math.Max(6,distance-6);
            using(GraphicsPath sleeve=new GraphicsPath())
            using(Pen ink=new Pen(C(edge,alpha),.94f))
            using(Brush fabric=new LinearGradientBrush(new Point(-13,0),new Point(13,0),C(top,alpha),C(hem,alpha)))
            using(Pen trim=new Pen(C(top,alpha),1.6f))
            using(Pen seam=new Pen(C(edge,(int)(alpha*.44f)),.74f))
            using(Brush skin=new SolidBrush(C(local?0xffdd94:0xffdfcc,alpha)))
            {
                sleeve.AddBezier(-10,0,-11,-11,11,-11,10,0);
                sleeve.AddBezier(10,0,14,cuff*.68f,12,cuff-4,10,cuff);
                sleeve.AddBezier(10,cuff,5,cuff+4,-4,cuff+3,-10,cuff);
                sleeve.AddBezier(-10,cuff,-12,cuff-3,-14,cuff*.6f,-10,0);
                g.FillPath(fabric,sleeve);
                g.DrawPath(ink,sleeve);
                g.DrawBezier(trim,-10,cuff-3,-3,cuff,4,cuff,10,cuff-3);
                g.DrawBezier(seam,-10,cuff-5,-3,cuff-2,4,cuff-2,10,cuff-5);
                g.DrawBezier(seam,-8,-1,-2,1,-3,3,-7,cuff*.46f);
                g.DrawBezier(seam,10,1,8,2,8,5,3,cuff*.47f);
                g.TranslateTransform(0,distance);
                g.RotateTransform(-direction*lift);
                g.FillEllipse(skin,-7,-6,14,12);
                g.DrawEllipse(ink,-7,-6,14,12);
                ink.Width=.68f;
                g.DrawLine(ink,-2,5,-2,1);
                g.DrawLine(ink,2,5,2,1);
            }
            g.Restore(old);
        }
        internal Bitmap Draw(double t)
        {
            sheet.Draw(picture,t);
            if(t>=1)return picture;
            if(edgeLayer!=null && t>.101 && t<.213)
                using(Graphics localEdge=Graphics.FromImage(edgeLayer))
                {
                    localEdge.CompositingMode=CompositingMode.SourceCopy;
                    localEdge.DrawImageUnscaled(picture,-40*Sprites.Scale,-120*Sprites.Scale);
                }
            using (Graphics g=Graphics.FromImage(picture))
            {
                g.ScaleTransform(Sprites.Scale,Sprites.Scale);
                g.SmoothingMode=SmoothingMode.AntiAlias;
                g.InterpolationMode=InterpolationMode.HighQualityBilinear;
                g.PixelOffsetMode=PixelOffsetMode.HighQuality;
                float reach=Ramp(t,.012,.068)*(1-Ramp(t,.243,.283));
                float grip=Ramp(t,.02,.106)*(1-Ramp(t,.202,.268));
                float lift=Ramp(t,.108,.225);
                float bend=Ramp(t,.008,.113)*(1-Ramp(t,.116,.24));
                float dip=Ramp(t,.291,.463);
                float hide=Ramp(t,.788,.899);
                float peek=Ramp(t,.41,.47)*(1-Ramp(t,.776,.86));
                float lean=-5*bend+3*dip-4*peek+4*hide;
                float dx=-7*bend+5*dip-1*peek+7*hide;
                float dy=8*bend+(local?21:84)*dip+145*hide;
                float cover=Ramp(t,.274,.37);
                bool pulling=Actor=="GPT" && t<.307;
                ReachPose path=new ReachPose();
                if(pulling)
                {
                    path=ReachAt(t);
                    dx=path.dx;dy=path.dy;lean=path.lean;reach=path.weight;
                }
                if(t<.902)
                {
                    GraphicsState old=g.Save();
                    sheet.Clip(g,cover);
                    g.TranslateTransform(128+dx,145+dy);
                    g.RotateTransform(lean);
                    g.TranslateTransform(-128,-145);
                    Stand(g,t>.091 && t<.114 || t>=.396 && t<.418 || t>.827,reach);
                    g.Restore(old);
                }
                if(pulling && reach>0){PinchEdge(g,t);LiftCorner(g,path);}
                else if(reach>0)Grip(g,dx,dy,lean,reach,grip,lift);
                if(t>.409 && t<.802)
                {
                    GraphicsState old=g.Save();
                    sheet.Clip(g,1);
                    float raised=Ramp(t,.409,.465)*(1-Ramp(t,.747,.800));
                    Arm(g,86+2*peek,264-41*raised,Wave(t)*.91f-16);
                    g.Restore(old);
                    Flick(g,t);
                }
            }
            return picture;
        }
        public void Dispose()
        {
            if(armLayer!=null)armLayer.Dispose();
            if(edgeLayer!=null)edgeLayer.Dispose();
            if(shoulderArt!=null)shoulderArt.Dispose();
            if(handArt!=null)handArt.Dispose();
            if(gown!=null)gown.Dispose();
            sheet.Dispose();
            waving.Dispose();
            lids.Dispose();
            stand.Dispose();
            picture.Dispose();
        }
    }
}
