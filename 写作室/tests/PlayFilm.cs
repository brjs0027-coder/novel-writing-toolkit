// Test-only capture: run the actual player with an offscreen clock and scripted gestures.
// Streams raw frames directly to the encoder. Never reads a desktop or a user record.
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
namespace DeskWriter
{
    internal sealed partial class Surface
    {
        internal void Composite(Graphics g,int x,int y){g.DrawImageUnscaled(buffer,x,y);}
    }
    internal sealed partial class PlayWindow
    {
        [STAThread]
        public static void Main(string[] args)
        {
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            string root=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"frames");
            using(Stream output=Console.OpenStandardOutput())
            using(var shot=new Bitmap(1080,810,PixelFormat.Format32bppArgb))
            using(var g=Graphics.FromImage(shot)){
                byte[] line=new byte[1080*810*4];
                for(int i=0;i<3;i++){
                    string who=new[]{"GPT","Claude","Gemini"}[i];
                    double now=0,anim=0,shine=-10;
                    string action="idle";
                    Action<string> react=delegate(string kind){action=kind;anim=shine=now;};
                    var scores=new PlayBook(null);
                    using(var p=new PlayWindow(who,"zh",scores,react,new Rectangle(0,0,384,432)))
                    using(var sprites=new Sprites(root))
                    using(var motion=new Motion())
                    using(var surface=new Surface(new Size(384,432))){
                        var a=new PlayArt(g,i);
                        double nextTap=0;
                        int cue=-1;
                        for(int n=0;n<24*7;n++){
                            now=n/24.0;
                            if(n==23){
                                p.StartGame();p.round=new PlayRound(i,531);
                                if(i==0){
                                    // Start midway through the round for the basket sequence.
                                    for(int k=0;k<100;k++){
                                        var drop=p.round.Drops[0];
                                        p.round.Move(drop.Ink?1-drop.X:drop.X);
                                        p.Step(.04);
                                    }
                                }
                                if(i==2){
                                    for(int k=0;k<639;k++){
                                        int star=Array.IndexOf(p.round.Cells,1);
                                        if(star>=0)p.Press(30+star);
                                        p.Step(.04);
                                    }
                                }
                                p.nextCheer=p.time+1;
                                action="idle";anim=now;shine=-10;
                            }
                            if(p.page==Playing){
                                var r=p.round;
                                if(i==0&&r.Drops.Count>0){
                                    PlayDrop d=r.Drops[0];double dest=d.Ink?(d.X>.5?.22:.79):d.X;
                                    r.Move(r.Basket+Math.Max(-.064,Math.Min(.064,(dest-r.Basket)*.3)));
                                }else if(i==1&&!r.Showing&&now>=nextTap){
                                    cue=r.Sequence[r.Progress];p.Press(30+cue);nextTap=now+.49;
                                }else if(i==2){
                                    for(int j=0;j<9;j++)if(r.Cells[j]==1&&r.Life[j]<.57){
                                        cue=j;p.Press(30+j);
                                    }
                                }
                            }
                            p.Step(1.0/24);
                            if(p.page==Result)p.saveOk=true; // film uses volatile scores
                            if(action!="idle"&&now-anim>=sprites.Count/12.0){action="idle";anim=now;}
                            sprites.Select(who,action,true);
                            int k0=(int)((now-anim)*12)%sprites.Count,k1=(k0+1)%sprites.Count;
                            double f=(now-anim)*12-Math.Floor((now-anim)*12);
                            var pose=motion.Render(who+"/"+action,sprites[k0],sprites[k1],f,(long)(now*1000),false,0,k0,k1);
                            surface.Paint(pose,motion.Angle,motion.Offset);
                            surface.Sprinkle(who,now-shine,action=="cheer",scores.Total(who)>=3);
                            using(var bg=new LinearGradientBrush(new Rectangle(0,0,1080,810),a.Light,a.Soft,65f))g.FillRectangle(bg,0,0,1080,810);
                            a.Box(PlayArt.A(a.Accent,27),48,50,564,732,32);
                            var st=g.Save();g.TranslateTransform(45,39);
                            using(var clip=PlayArt.Round(0,0,564,732,32))g.SetClip(clip);
                            g.FillRectangle(Brushes.White,-1,-1,570,735);
                            p.DrawCard(g,1.5f);
                            if(p.page==Playing&&i!=0&&cue>=0&&p.round.EventAge<.25){
                                var b=p.Field(cue);
                                float j=(float)(p.round.EventAge*4);
                                float x=(b.Left+b.Width*.72f)*1.5f,y=(b.Top+b.Height*.71f)*1.5f;
                                a.Edge(PlayArt.A(a.Accent,(int)(250*(1-j))),x-15-15*j,y-15-15*j,30+30*j,30+30*j,30,4);
                            }
                            g.Restore(st);
                            a.Text("0"+(i+1)+"  /  03     "+p.OwnerName,a.Accent,22,613,83,457,48,true);
                            a.Text(p.NameOf(i),a.Ink,40,613,131,457,70,true);
                            a.Text(new[]{"移动小篮，躲开墨团","看清顺序，点回茶点","点亮星星，攒起连击"}[i],a.Dim,23,613,199,457,44);
                            a.Oval(PlayArt.A(a.Accent,29),841,650,112,12);
                            surface.Composite(g,649,247);
                            a.Text("右键桌宠   ›   玩一会儿",a.Accent,23,613,689,457,49,true);
                            g.Flush();
                            if(i==2&&n==146&&args.Length>0)shot.Save(Path.Combine(args[0],"桌宠流星雨.png"),ImageFormat.Png);
                            if(n==107&&args.Length>0)shot.Save(Path.Combine(args[0],who+"-桌宠小游戏.png"),ImageFormat.Png);
                            var bits=shot.LockBits(new Rectangle(0,0,1080,810),ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
                            try{Marshal.Copy(bits.Scan0,line,0,line.Length);}
                            finally{shot.UnlockBits(bits);}
                            output.Write(line,0,line.Length);
                        }
                    }
                }
            }
        }
    }
}
