using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;

namespace DeskWriter
{
    // The board and desktop reactions share the same resolution-independent motifs.
    internal sealed class PlayArt
    {
        internal readonly Graphics G;
        internal readonly Color Ink,Accent,Soft,Light,Paper,Dim;
        private readonly int game;
        internal static Color C(int rgb) {return Color.FromArgb(255,(rgb>>16)&255,(rgb>>8)&255,rgb&255);}
        internal static Color A(Color color,int opacity){return Color.FromArgb(Math.Max(0,Math.Min(255,opacity)),color);}
        internal PlayArt(Graphics g,int kind)
        {
            G=g; game=kind;
            Ink=C(kind==0?0x324567:kind==1?0x673E3E:0x4B3869);
            Accent=C(kind==0?0x416BAA:kind==1?0xB54D43:0x7954B2);
            Soft=C(kind==0?0xDBEEFF:kind==1?0xFCE6D6:0xEBE2FF);
            Light=C(kind==0?0xF1F8FF:kind==1?0xFFF5ED:0xF9F6FF);
            Paper=C(0xFFFEFC);Dim=C(kind==0?0x5D708D:kind==1?0x896459:0x79678C);
            G.SmoothingMode=SmoothingMode.AntiAlias;
            G.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            G.PixelOffsetMode=PixelOffsetMode.HighQuality;
        }
        internal static GraphicsPath Round(float x,float y,float w,float h,float r)
        {
            var p=new GraphicsPath();
            float d=Math.Min(Math.Min(w,h),r*2);
            if(d<=0){p.AddRectangle(new RectangleF(x,y,w,h));return p;}
            p.AddArc(x,y,d,d,180,90);p.AddArc(x+w-d,y,d,d,270,90);
            p.AddArc(x+w-d,y+h-d,d,d,0,90);p.AddArc(x,y+h-d,d,d,90,90);p.CloseFigure();return p;
        }
        internal void Box(Color color,float x,float y,float w,float h,float r)
        {
            if(w<=0||h<=0)return;
            using(var p=Round(x,y,w,h,r))using(var b=new SolidBrush(color))G.FillPath(b,p);
        }
        internal void Edge(Color color,float x,float y,float w,float h,float r,float line)
        {
            using(var p=Round(x,y,w,h,r))using(var pen=new Pen(color,line))G.DrawPath(pen,p);
        }
        internal void Oval(Color color,float x,float y,float rx,float ry)
        {
            using(var b=new SolidBrush(color))G.FillEllipse(b,x-rx,y-ry,rx*2,ry*2);
        }
        internal void Line(Color color,float thickness,params float[] coords)
        {
            var points=Points(coords);
            using(var p=new Pen(color,thickness){StartCap=LineCap.Round,EndCap=LineCap.Round,LineJoin=LineJoin.Round})G.DrawLines(p,points);
        }
        private static PointF[] Points(float[] coords)
        {
            PointF[] pts=new PointF[coords.Length/2];for(int i=0;i<pts.Length;i++)pts[i]=new PointF(coords[2*i],coords[2*i+1]);return pts;
        }
        internal void Shape(Color c,params float[] xy)
        {
            using(var b=new SolidBrush(c))G.FillPolygon(b,Points(xy));
        }
        private void Arc(Color c,float width,float x,float y,float w,float h,float start,float sweep)
        {
            using(Pen p=new Pen(c,width){StartCap=LineCap.Round,EndCap=LineCap.Round})G.DrawArc(p,x,y,w,h,start,sweep);
        }
        internal void Text(string text,Color color,float size,float x,float y,float w,float h,bool bold=false,bool center=true,bool wrap=false)
        {
            using(var brush=new SolidBrush(color))
            using(var f=new StringFormat{Alignment=center?StringAlignment.Center:StringAlignment.Near,LineAlignment=StringAlignment.Center,Trimming=StringTrimming.EllipsisCharacter})
            {
                if(!wrap)f.FormatFlags=StringFormatFlags.NoWrap;
                using(Font font=new Font("Microsoft YaHei UI",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
                    G.DrawString(text,font,brush,new RectangleF(x,y,w,h),f);
            }
        }
        internal void Spark(float x,float y,float s,Color color)
        {
            Shape(color,x,y-s,x+s*.24f,y-s*.21f,x+s*.82f,y,x+s*.24f,y+s*.21f,x,y+s,x-s*.24f,y+s*.21f,x-s*.82f,y,x-s*.24f,y-s*.21f);
        }
        internal void Heart(float x,float y,float s,Color c)
        {
            using(var p=new GraphicsPath())using(var b=new SolidBrush(c))
            {
                p.AddBezier(x,y+s*.8f,x-2*s,y-s*.4f,x-s*.48f,y-1.35f*s,x,y-s*.52f);
                p.AddBezier(x,y-s*.52f,x+s*.48f,y-1.35f*s,x+2*s,y-s*.4f,x,y+s*.8f);
                G.FillPath(b,p);
            }
        }
        internal void Tint(Color top,Color bottom,float x,float y,float w,float h,float radius,float direction=90)
        {
            if(w<=0||h<=0)return;
            using(var p=Round(x,y,w,h,radius))
            using(var brush=new LinearGradientBrush(new RectangleF(x-1,y-1,w+2,h+2),top,bottom,direction))
                G.FillPath(brush,p);
        }
        internal void Glow(float x,float y,float radius,Color c)
        {
            using(var p=new GraphicsPath()){
                p.AddEllipse(x-radius,y-radius,radius*2,radius*2);
                using(var b=new PathGradientBrush(p)){
                    b.CenterPoint=new PointF(x,y);b.CenterColor=c;b.SurroundColors=new Color[]{A(c,0)};
                    G.FillPath(b,p);
                }
            }
        }
        internal void Snow(float x,float y,float size,Color color,float angle)
        {
            var st=G.Save();G.TranslateTransform(x,y);G.RotateTransform(angle);
            for(int i=0;i<6;i++){
                Line(color,1,0,0,0,-size);
                Line(color,.78f,-size*.21f,-size*.81f,0,-size*.56f,size*.21f,-size*.81f);
                G.RotateTransform(60);
            }
            G.Restore(st);
        }
        private void Pine(float x,float y,float h)
        {
            for(int n=0;n<3;n++){
                float w=h*(.14f+.047f*n),t=y-h+h*n*.22f;
                Shape(C(0x6C96C3),x-w,t+h*.46f,x,t,x+w,t+h*.46f,x,t+h*.51f);
                Shape(C(0xACCFEA),x-w,t+h*.46f,x,t,x,t+h*.5f);
                Shape(C(0xF1FFFF),x-w*.74f,t+h*.33f,x,t,x+w*.74f,t+h*.33f,x+w*.28f,t+h*.28f,x,t+h*.36f,x-w*.22f,t+h*.26f);
            }
        }
        internal void Plate(float x,float y,int n,bool lit,bool hot,bool wrong,float scale)
        {
            var state=G.Save();G.TranslateTransform(x,y);G.ScaleTransform(scale,scale);
            Color edge=wrong?C(0xD75C62):lit?C(0xD58D31):C(0xB87956);
            Oval(A(C(0x8E3B40),51),0,4,69,49);
            Oval(edge,0,0,69,49);
            Oval(lit?C(0xFFE286):hot?C(0xFFE4DA):Paper,0,-1,67.4f,47);
            Arc(lit?Color.White:C(0xE8BC81),1,-63,-44,126,86,0,360);
            for(int i=0;i<20;i++){
                double a=Math.PI*i/10;
                float u=58*(float)Math.Cos(a),v=38*(float)Math.Sin(a)-1;
                if(i%5==0)Heart(u,v,3.6f,lit?C(0xE57F55):C(0xDC9992));
                else Oval(lit?Color.White:C(0xEECAB0),u,v,1.45f,1.45f);
            }
            Oval(lit?C(0xFFD071):C(0xFFF0DD),0,0,51,34);
            Oval(lit?C(0xFFDC81):C(0xFFF7EA),0,2,50,32);
            Oval(A(edge,46),0,23,30,5);
            if(lit){Glow(0,-8,45,A(Paper,159));Spark(-41,-11,9,Color.White);Spark(40,6,8,Color.White);}
            Oval(Paper,-51,-32,12,12);Oval(edge,-51,-32,10.6f,10.6f);
            Text((n+1).ToString(),Color.White,12,-62,-43,22,21,true);
            G.Restore(state);
        }
        internal void Orb(float x,float y,int index,bool lit,bool hot,bool wrong,float life)
        {
            Color rim=wrong?C(0xFF92BE):lit?C(0xFFE9B3):A(C(0xF1EDFF),hot?230:135);
            Oval(A(C(0x221551),60),x,y+3,40,37);
            Tint(A(C(0xF9EFFF),lit?171:86),A(C(0x3E2B72),lit?90:157),x-40,y-37,80,74,37);
            Edge(rim,x-40,y-37,80,74,37,lit?1.7f:1f);
            Arc(A(Paper,157),2.2f,x-34,y-32,68,63,227,44);
            Arc(A(Paper,98),1.2f,x-36,y-33,72,66,29,37);
            if(lit){
                Glow(x,y,33,A(C(0xFFF1B5),184));
                Arc(C(0xFFE69A),3,x-34,y-31,68,62,-90,Math.Max(.1f,360*life));
            }
            Oval(C(0x574389),x-30,y-24,10,10);
            Text((index+1).ToString(),Color.White,11,x-40,y-34,20,19,true);
        }
        internal void Medal(float cx,float y,int stars,double age)
        {
            for(int i=0;i<3;i++){
                float x=cx+(i-1)*43,yy=y+(i==1?-4:0);
                float f=(float)Math.Min(1,Math.Max(0,(age-i*.13)/.32));
                Oval(A(Accent,25),x,yy+1,19,19);Oval(Paper,x,yy,17,17);
                if(i<stars){
                    float p=(float)(1-Math.Pow(1-f,3)+.11*Math.Sin(Math.PI*f));
                    Glow(x,yy,24,A(C(0xFFDB60),135));
                    Icon("star",x,yy+6*(1-p),(i==1?38:34)*p,(i-1)*12-32*(1-p),true);
                    Burst(x,yy,age-i*.13-.12,8);
                }else Spark(x,yy,11,A(Accent,66));
            }
        }
        private void Eyes(float y,bool happy)
        {
            foreach(int side in new[]{-1,1})
            {
                if(happy)Arc(C(0x614658),1.65f,side*6-2.1f,y-1,4.2f,5,200,140);
                else{Oval(C(0x54405B),side*6,y,1.5f,2.1f);Oval(Color.White,side*6+.4f,y-.8f,.58f,.58f);}
                Oval(A(C(0xFA788A),145),side*10,y+3,2.7f,1.45f);
            }
            Arc(C(0x614658),1.3f,-2,y+.6f,4,3,12,156);
        }
        // All hand-drawn icons are centred in a logical 44 x 44 box.
        internal void Icon(string kind,float x,float y,float size,float angle=0,bool smile=false)
        {
            if(size<.25f)return;
            GraphicsState saved=G.Save();
            G.TranslateTransform(x,y);G.ScaleTransform(size/44,size/44);G.RotateTransform(angle);
            Color gold=C(0xECAB45), crust=C(0xAA6956),white=Color.White;
            switch(kind)
            {
                case "gem":
                    Shape(white,0,-23,18,-9,16,10,0,23,-16,10,-18,-9);
                    Shape(C(0x4D75BE),0,-21,16,-8,14,9,0,21,-14,9,-16,-8);
                    Shape(C(0xB8FDFF),0,-19,14,-7,0,0,-14,-7);
                    Shape(C(0x88E3FF),-14,-7,0,0,0,18,-12,8);
                    Shape(C(0x72A7F2),14,-7,0,0,0,18,12,8);
                    Shape(C(0x5F8ADA),14,-7,12,8,0,18,8,4);
                    Shape(C(0xD9FFFF),-14,-7,-7,-6,-7,6,-12,8);
                    Shape(white,0,-19,4,-8,0,0,-7,-6);
                    Shape(C(0xB5FCFA),-6,-2,0,0,5,-2,0,17);
                    Shape(C(0x708DE0),6,-2,12,-5,7,10,0,17);
                    Shape(A(white,177),-10,-4,-5,-2,0,17);
                    Line(A(white,163),.7f,-6,-2,0,17,5,-2);
                    Line(white,1.25f,-12,-6,0,0,12,-6);
                    Spark(8,-6,5,white);
                    break;
                case "star":
                    var stars=new PointF[10];
                    for(int i=0;i<10;i++){
                        double a=i*Math.PI/5-Math.PI/2;
                        int r=i%2==0?19:10;stars[i]=new PointF(r*(float)Math.Cos(a),r*(float)Math.Sin(a));
                    }
                    using(var p=new Pen(C(0xBF7735),5){LineJoin=LineJoin.Round})G.DrawPolygon(p,stars);
                    using(var p=new Pen(C(0xFFD26B),2.4f){LineJoin=LineJoin.Round})G.DrawPolygon(p,stars);
                    using(var b=new LinearGradientBrush(new RectangleF(-20,-20,40,40),C(0xFFF8B8),C(0xFFAB4A),90f))G.FillPolygon(b,stars);
                    Arc(C(0xFFF3A4),1,-4,-3,8,13,65,50);
                    Line(C(0xFFF5BF),2,-13,-4,-6,-5,-1,-13);
                    Eyes(1,smile);break;
                case "ink":
                    for(int i=0;i<9;i++){double a=i*2*Math.PI/9;Oval(C(0x504365),12*(float)Math.Sin(a),12*(float)Math.Cos(a),6,6);}
                    Oval(C(0x504365),0,0,15,15);Oval(C(0x77658B),-5,-9,4,2);
                    Oval(C(0xA090BD),-10,-6,1.2f,1.2f);
                    Oval(C(0xA376A0),-10,4,2.5f,1.7f);Oval(C(0xA376A0),10,4,2.5f,1.7f);
                    Oval(white,-6,0,2.4f,3);Oval(white,6,0,2.4f,3);
                    Line(white,1.2f,-3,7,0,5,3,7);break;
                case "basket":
                    Arc(C(0x987151),2.7f,-12,-14,24,27,180,180);
                    Box(C(0xBC723E),-17,-4,34,20,7);Box(C(0xFFD698),-15,-3,30,17,6);
                    for(int i=-9;i<=9;i+=6)Line(C(0xEAB573),1.3f,i,0,i,12);
                    Line(C(0xEAB573),1.4f,-14,6,14,6);
                    Box(C(0xB86C3F),-21,-8,42,8,4);Box(C(0xFFE5A6),-19,-6.5f,38,4.5f,2);
                    Line(C(0xFFFCDB),1,-17,-5,17,-5);
                    foreach(int sign in new[]{-1,1}){
                        Shape(C(0x5482C5),0,-4,10*sign,-10,11*sign,-4,9*sign,-1);
                        Shape(C(0xA6DDFF),0,-4,9*sign,-9,9*sign,-2);
                        Shape(C(0x85C9FA),0,-4,7*sign,-3,12*sign,6,8*sign,4,7*sign,8);
                    }
                    Oval(C(0x537DC2),0,-4,4,4);Spark(0,-4,3,white);
                    Heart(0,7,5,C(0xE97874));break;
                case "tea":
                    Arc(crust,5,7,-9,14,16,254,222);
                    Arc(white,2.4f,7,-9,14,16,254,222);
                    Oval(crust,-1,14,20,4);Oval(C(0xFFF0D8),-1,13,19,3);
                    Box(crust,-19,-10,34,24,11);Box(C(0xFFF8EA),-17,-9,30,21,10);
                    Oval(crust,-2,-9,17,6);Oval(white,-2,-9,15.6f,5);Oval(C(0xCB7842),-2,-8.6f,13.4f,3.7f);
                    Oval(C(0xF7B55E),-4,-7.7f,9,2.1f);
                    Arc(C(0xE2A667),1,-18,-9,32,8,35,122);
                    Box(C(0xE6AB6D),-12,10,20,1.2f,.6f);
                    Eyes(2,true);break;
                case "cake":
                    Box(crust,-18,-6,36,24,5);Box(C(0xFBC487),-16,-4,32,20,4);
                    Box(C(0xFFF7E5),-16,4,32,6,2);
                    for(int i=-11;i<14;i+=11)Oval(C(0xEB7574),i,7,3.5f,2.8f);
                    Box(C(0xFFF4DF),-17,-10,34,11,5);
                    for(int i=-12;i<=12;i+=8)Oval(white,i,-1,4.5f,4.5f);
                    Oval(C(0xE85166),0,-12,7.5f,8);
                    for(int i=-4;i<6;i+=4)Oval(C(0xFFE89E),i,-11,1,1.3f);
                    Line(C(0x599575),2.7f,-5,-19,0,-17,5,-20);break;
                case "mac":
                    Box(C(0x9A6561),-20,-13,40,27,12);
                    Box(C(0xFBA4B3),-18,-11,36,22,10);
                    Box(C(0xDA6B86),-19,-4,38,10,4);
                    Box(C(0xFFF1CA),-18,-2,36,6,3);
                    Line(C(0xFFE0D8),2.5f,-11,-7,-6,-9,1,-9);
                    Spark(10,-6,4,white);break;
                case "cookie":
                    Oval(crust,0,0,18,18);Oval(C(0xF4BA69),0,-1,16.3f,16.3f);
                    Arc(C(0xFFDE99),1.8f,-14,-15,28,28,193,104);
                    for(int i=0;i<16;i++){
                        double a=i*Math.PI/8;
                        Oval(C(0xD99049),11.9f*(float)Math.Cos(a),11.9f*(float)Math.Sin(a),.8f,.8f);
                    }
                    Oval(C(0x94523F),0,4,6,4.8f);
                    foreach(int i in new[]{-1,1}){
                        Oval(C(0x94523F),i*7,-1,2.1f,2.6f);
                        Oval(C(0x94523F),i*3,-6,2.3f,3);
                    }
                    break;
                case "paw":
                    Oval(white,0,6,15,12);Oval(C(0xFA9EAC),0,6,9,7);
                    foreach(int i in new[]{-1,1}){
                        Oval(white,i*6,-9,6,8);Oval(C(0xF6A4B0),i*6,-9,3.4f,4.6f);
                        Oval(white,i*15,-3,5,7);Oval(C(0xF6A4B0),i*15,-3,2.8f,3.8f);
                    }break;
                case "leaf":
                    Oval(C(0xAF7344),0,4,9,11);Line(gold,3,-7,8,7,8);break;
            }
            G.Restore(saved);
        }
        private void Cloud(float x,float y,float w,Color c)
        {
            Oval(c,x,y,w*.49f,w*.1f);Oval(c,x-w*.2f,y-w*.08f,w*.16f,w*.16f);
            Oval(c,x+.04f*w,y-w*.13f,w*.22f,w*.22f);Oval(c,x+w*.25f,y-w*.06f,w*.14f,w*.14f);
        }
        internal void Sky(float w,float h,double time)
        {
            Color top=C(game==0?0x74ABEA:game==1?0xF4BD9F:0x3F397E);
            Color end=C(game==0?0xF2FDFF:game==1?0xFFF3D6:0xD5A8E8);
            using(var brush=new LinearGradientBrush(new RectangleF(0,-1,w,h+2),top,end,90f))G.FillRectangle(brush,0,-1,w,h+2);
            if(game==0){
                Glow(w*.73f,h*.23f,88,A(Paper,141));Oval(A(Paper,143),w*.73f,h*.23f,32,32);
                for(int i=0;i<3;i++){
                    float shift=18*(float)Math.Sin(time*.54+i);
                    using(var p=new Pen(A(C(0xB2FFF3),42-i*8),17+i*6))
                        G.DrawBezier(p,-25,11+i*10,53,106+shift,174,-5+shift,w+25,51+i*14);
                }
                Cloud(52+(float)Math.Sin(time*.18)*14,h*.32f,77,A(Paper,120));
                Cloud(w-34,h*.43f,95,A(Paper,150));
                for(int i=0;i<6;i++){
                    float x=74*i-19,y=h*(i%2==0?.54f:.69f);
                    Shape(C(0x99C0E1),x-72,h,x,y,x+74,h);
                    Shape(C(0xB8DCF1),x-72,h,x,y,x+9,h);
                    Shape(C(0xEFFBFF),x-27,y+(h-y)*.375f,x,y,x+27,y+(h-y)*.375f,x+6,y+23,x-1,y+30,x-8,y+19);
                }
                for(int i=0;i<10;i++){
                    float x=(i<5?i*19:w-(i-5)*19),height=(float)(31+17*Math.Cos(5*i));
                    Pine(x,h-17,height);
                }
                Oval(C(0xD4EBFF),w*.23f,h+37,w*.82f,70);Oval(C(0xEFFBFF),w*.79f,h+30,w*.66f,63);
            }else if(game==1){
                for(int i=0;i<w;i+=25)Box(A(Paper,39),i,0,11,h,0);
                Box(C(0xE89C7D),w*.5f-102,12,204,h+40,92);
                Box(C(0xFFF6D9),w*.5f-98,16,196,h+40,88);
                Box(C(0xFFD79F),w*.5f-92,22,184,h+40,84);
                Oval(C(0xFFF3C4),w*.5f-30,h*.45f,40,40);
                Line(C(0xFFF3D4),7,w*.5f,22,w*.5f,h);Line(C(0xFFF3D4),6,w*.5f-91,108,w*.5f+91,108);
                for(int i=0;i<2;i++){
                    float x= i==0 ? 9 : w-9;
                    Oval(C(0xD78069),x,-7,94,117);Oval(C(0xED9E86),x,-10,82,112);
                    Oval(C(0xEC9985),x,h-39,44,83);Oval(C(0xF7AC8E),x,h-39,32,84);
                    Box(C(0xFFF0BB),x-33,101,66,12,6);
                }
                Box(C(0xFFEDCF),0,h*.77f,w,h*.24f,0);
                for(int i=0;i<w;i+=22)Box(A(C(0xEF9B8B),68),i,h*.77f,11,h*.24f,0);
                for(float y=h*.77f;y<h;y+=22)Box(A(C(0xEF9B8B),68),0,y,w,11,0);
            }else{
                for(int k=0;k<2;k++){
                    float x0=0,y0=0;
                    for(int n=0;n<7;n++){
                        float x=14+n*50,y=h*(k==0?.15f:.69f)+30*(float)Math.Sin(n*2.7+k);
                        if(n>0)Line(A(Paper,50),.86f,x0,y0,x,y);
                        Spark(x,y,3,A(Paper,189));x0=x;y0=y;
                    }
                }
                float mx=w*.82f,my=h*.23f;
                Glow(mx,my,55,A(C(0xFFCCE8),113));
                using(var path=new GraphicsPath())using(var b=new SolidBrush(C(0xFFF1B8))){
                    path.AddBezier(mx-10,my-25,mx-18,my+5,mx+7,my+16,mx+24,my+5);
                    path.AddBezier(mx+24,my+5,mx+7,my+42,mx-48,my+4,mx-10,my-25);
                    G.FillPath(b,path);
                }
                Spark(mx+7,my-8,7,C(0xFFF7D2));
                for(int i=0;i<6;i++)Cloud((i*.22f-.04f)*w,h-8+(float)Math.Sin(i*4+time*.62)*8,105,A(Color.White,110));
            }
            for(int i=0;i<27;i++){
                float x=i*123.71f%w,y=(float)((i*77.03+time*(game==0?12:2))%(h+14))-7;
                if(game==0&&i%5==0)Snow(x,y,5+i%3,A(Color.White,190),(float)time*12+i*3);
                else if(i%3==0)Spark(x,y,4+(float)Math.Sin(time*2+i)*2,A(Color.White,207));
                else Oval(A(Color.White,150),x,y,1.7f,1.7f);
            }
        }
        internal void Hero(float w,float h,double time)
        {
            float bob=(float)Math.Sin(time*2)*4;
            float x=w/2,y=h*.5f;
            if(game==0){
                Oval(A(Accent,55),x,h*.85f,61,8);
                Icon("gem",x-69,y-4-bob,37,-15);
                Icon("gem",x+76,y+5+bob,57,19);
                Icon("gem",x,y-31+bob,86,-6+bob);
                Icon("basket",x,y+43,107,0);
                Spark(x+46,y-48,12,Paper);Spark(x-40,y-24,7,Paper);
            }else if(game==1){
                Oval(A(Accent,47),x,h*.86f,112,9);
                Icon("tea",x-30,y+17,121);
                Icon("cake",x+57,y+27,76);
                for(int i=0;i<3;i++) {
                    float ax=x-53+i*18;
                    using(Pen pen=new Pen(A(Color.White,186),3))
                    G.DrawBezier(pen,ax,y-33,ax-11+bob,y-48,ax+8+bob,y-46,ax,y-65+i*3);
                }
                Heart(x+30+bob,y-29-bob,12,C(0xD56365));
            }else{
                for(int i=0;i<2;i++) {
                    float ax=x+(i==0?-104:111),ay=y+(i==0?-11:12)+bob*.6f;
                    Line(A(Paper,134),1.6f,ax,0,ax,ay);
                    Icon("star",ax,ay,37,9*bob/4,true);
                }
                Icon("star",x,y-13+bob,119,bob*2);
                Icon("paw",x-47,y+34-bob,63,-20+bob);
                Icon("paw",x+47,y+34-bob,63,20+bob);
                Spark(x-60,y-37,12,Paper);
            }
        }
        internal void Burst(float x,float y,double age,int count)
        {
            if(age<0||age>=.72)return;
            float f=(float)(age/.72),radius=10+45*f;
            for(int i=0;i<count;i++)
            {
                double angle=i*2*Math.PI/count+.16;
                float px=x+radius*(float)Math.Cos(angle),py=y+radius*(float)Math.Sin(angle)-16*f;
                Color c=A(i%3==0?C(0xFF9D9C):i%3==1?C(0xFFBF42):Color.White,(int)(244*(1-f*f)));
                if(i%3==0)Heart(px,py,6*(1-f),c);else Spark(px,py,7*(1-f),c);
            }
        }
    }
}
