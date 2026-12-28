using System;
using System.Diagnostics;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;
using System.Runtime.InteropServices;

namespace DeskWriter
{
    internal sealed partial class Companion
    {
        private PlayWindow games;
        private PlayBook playbook;
        private long lastPat=-10000,glitter=-10000;
        private int pats;
        private bool specialPat;

        private void OpenPlay(bool fortune)
        {
            if(quitting||blocked||hidden||portal!=null||peek!=null)return;
            if(games!=null&&!games.IsDisposed){
                games.BringToFront();games.Activate();
                if(fortune)games.DrawSlip();
                else games.BackFromSlip();
                return;
            }
            EnsurePlayBook();
            games=new PlayWindow(state.Actor,state.Language,playbook,PlayAnswer,Bounds);
            games.TopMost=TopMost;
            if(fortune)games.DrawSlip();
            if(!hiddenCheck)games.Show(this);
        }
        private void EnsurePlayBook()
        {
            if(playbook==null){
                string local=Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                playbook=new PlayBook(hiddenCheck||String.IsNullOrWhiteSpace(local)?null:
                    Path.Combine(local,"WritingRoom","pet-play-v1.json"));
            }
        }
        private void ClosePlay()
        {
            if(games==null)return;
            var card=games; games=null;
            if(!card.IsDisposed){card.Close();card.Dispose();}
        }
        private void PlayAnswer(string action)
        {
            if(blocked||quitting||hidden||paused||moving||captured||peek!=null||portal!=null)return;
            glitter=clock.ElapsedMilliseconds;
            specialPat=action=="cheer";
            if(!state.Busy&&(!AtDesk(manual)||until<=glitter)&&rounds==0&&sprites.Available(state.Actor,action))Preview(action);
        }
        private void Pat()
        {
            if(paused||blocked||hidden||quitting)return;
            long now=clock.ElapsedMilliseconds;
            pats=now-lastPat<1200?pats+1:1;
            lastPat=now;
            specialPat=pats>=3;
            if(specialPat){pats=0;EnsurePlayBook();}
            glitter=now;
            if(state.Busy||rounds>0||AtDesk(manual)&&now<until)return;
            if(specialPat)Preview("cheer");
            else if(pats==1)Preview("pet");
        }
    }

    internal sealed partial class Surface
    {
        internal void Sprinkle(string actor,double age,bool special,bool unlocked)
        {
            if(age<0||age>=(special&&unlocked?1.65:1.12))return;
            using(Graphics g=Graphics.FromImage(buffer)){
                int game=PlayWindow.Favorite(actor);
                var art=new PlayArt(g,game);
                g.ScaleTransform(size.Width/256f,size.Height/288f);
                if(unlocked&&special)for(int i=0;i<12;i++){
                    double part=(age-i*.064)/.92;
                    if(part<=.001||part>=.999)continue;
                    float side=(i%2==0?1:-1),p=(float)part;
                    float x=128+side*(44+i%3*14+38*(float)Math.Sin(p*1.9));
                    float y=14+214*p*p;
                    float diameter=18*(float)Math.Sin(p*Math.PI);
                    art.Line(PlayArt.A(PlayArt.C(0xFFD87F),(int)(diameter*8)),2,x,y,x-side*4,y-diameter);
                    art.Icon("star",x,y,diameter,180*p);
                }
                int n=special?10:5;
                for(int i=0;i<n;i++){
                    double f=(age-i*.033)/.81;
                    if(f<.001||f>.999)continue;
                    float h=(float)Math.Sin(Math.PI*f);
                    float x=128+(i%2==0?1:-1)*(58+i%3*9+20*h);
                    float y=104+ i%4*22-(float)f*90;
                    float r=(special?22:17)*h;
                    if(i%3==0||actor=="Claude"&&i%2==0)art.Heart(x,y,r*.5f,PlayArt.C(0xF3939C));
                    else if(i%3==1)art.Icon(actor=="Local"?"paw":game==0?"gem":game==1?"mac":"star",x,y,r,(float)(f*32-16));
                    else art.Spark(x,y,r*.45f,PlayArt.C(0xF3B856));
                }
            }
        }
    }

    // An independent, movable tool window. It never owns the writing task timer.
    internal sealed partial class PlayWindow:Form
    {
        internal static int Favorite(string actor){return actor=="Claude"?1:actor=="Gemini"?2:0;}
        private const int W=376,H=488;
        private const int Home=0,Playing=1,Result=2,Slip=3,Album=4;
        private const float X=16,Y=106,Board=344,High=278;
        private readonly string actor;
        private string lang;
        internal void SetLanguage(string language){
            lang=language;
            Text=OwnerName+" · "+L("玩一会儿","Play break","ミニゲーム");
            Invalidate();
        }
        private readonly PlayBook book;
        private readonly Action<string> answer;
        private readonly Timer timer=new Timer();
        private readonly Stopwatch clock=Stopwatch.StartNew();
        private readonly Random random=new Random();
        private PlayRound round;
        private readonly float[] lift=new float[4];
        private int game,page,lastEvent,slip=-1,hover=-1;
        private double lastTime,time,entered,nextCheer,copied;
        private float factor;
        private bool returnToGame;
        private readonly System.Collections.Generic.HashSet<Keys> keysDown=new System.Collections.Generic.HashSet<Keys>();
        private bool paused,dragging,left,right,record,saveOk=true;
        private Point anchor,origin;
        private string L(string zh,string en,string ja){return lang=="en"?en:lang=="ja"?ja:zh;}
        private string NameOf(int n){return n==0?L("白龙拾晶","Ice crystals","白竜の結晶"):n==1?L("大小姐的茶会","Tea party","お嬢様の茶会"):L("猫爪追星","Star paws","星追い猫");}
        private string OwnerName{get{return actor=="GPT"?L("GPT 龙娘","GPT","GPT 竜娘"):actor=="Claude"?L("Claude 大小姐","Claude","Claude お嬢様"):actor=="Gemini"?"Gemini":L("奶油小猫","Cream cat","クリーム猫");}}
        private static readonly string[] artNames={"gem","tea","star"};
        private static readonly string[] tea={"tea","cake","mac","cookie"};
        private static readonly string[] tales={
            "白龙的宝库里只剩一枚铜币。每到满月，总有人来赎它。|One copper coin remains in the dragon’s vault. Someone tries to redeem it every full moon.|白竜の宝物庫に残る銅貨は一枚。満月ごとに誰かが買い戻しに来る。",
            "她封住了整座湖，唯独给倒映在水里的那扇窗留了灯。|She froze the lake, leaving a light in the window reflected in its depths.|彼女は湖を凍らせた。水に映るあの窓にだけ明かりを残して。",
            "龙每年蜕下一片鳞，鳞片上刻着一个尚未发生的日期。|Each year the dragon sheds a scale engraved with a date yet to come.|竜が毎年落とす鱗には、まだ来ぬ日付が刻まれている。",
            "女王把王冠押在了小酒馆，只换走一张去往北方的船票。|The queen pawned her crown at a tavern for a single ticket north.|女王は酒場で王冠を質に入れ、北へ向かう船の切符を一枚だけ手にした。",
            "初雪落下的那天，城外的石龙第一次缩起了爪子。|On the day of the first snow, the stone dragon curled its claws for the first time.|初雪の日、城外の石竜が初めて爪を引っ込めた。",
            "客人走后，大小姐从糖罐里夹出了第十三封辞职信。|After the guests left, she fished a thirteenth letter of resignation out of the sugar bowl.|客が帰ると、お嬢様は砂糖壺から十三通目の辞表をつまみ出した。",
            "茶凉了三次，她始终没问，对面的人为何还戴着婚礼上的手套。|The tea went cold three times. She never asked why her guest still wore the wedding gloves.|紅茶が三度冷めても、彼女は客が婚礼の手袋を外さない訳を聞かなかった。",
            "舞会请柬的背面，印着一场葬礼的座位表。|On the back of the invitation to the ball was a seating plan for a funeral.|舞踏会の招待状の裏には、葬儀の席次表が印刷されていた。",
            "把这场告别重写一遍。两个人都只能谈餐桌上那块没分完的蛋糕。|Rewrite the goodbye. Both characters can only discuss the last slice of cake.|別れの場面を書き直そう。二人が話せるのは、取り分けずに残ったケーキのことだけ。",
            "家里最守规矩的那个人，今天把主位留给了一把空椅子。|The family’s strictest traditionalist left an empty chair at the head of the table.|家で一番作法に厳しい人が、今日は上座を空席にしておいた。",
            "小猫拍掉了天上的一颗星。第二天，整条街的人都忘了同一个名字。|A kitten batted down a star. The next day the whole street forgot the same name.|子猫が星を一つ叩き落とした。翌朝、通りの皆が同じ名前を忘れていた。",
            "妹妹说月亮跟了她一路。走进屋里，窗外果然少了一个月亮。|My sister said a moon had followed her home. Outside, one of the moons was missing.|妹は月がついてきたと言った。窓の外を見ると、なるほど月が一つ足りなかった。",
            "两条时间线的我，在失物招领处同时伸手去拿同一把伞。|Two versions of me reached for the same umbrella at the lost-and-found.|別々の時間を生きる私たちが、忘れ物窓口で同じ傘に手を伸ばした。",
            "写一场捉迷藏。躲起来的人先发现，找他的人已经长大了。|Write a game of hide-and-seek. The one hiding notices the seeker has grown up.|かくれんぼを書こう。隠れた子が先に、鬼が大人になっていることに気づく。",
            "她把梦寄错了地址。收件人画了一张地图，问她要不要一起去。|She mailed a dream to the wrong address. The recipient drew a map and asked her along.|夢の宛先を間違えた。届いた先から地図と「一緒に行く？」という返事が来た。",
            "面包店打烊时，门口的猫把最后一位顾客送回了十年前。|At closing time the bakery cat walked the last customer home, ten years into the past.|閉店の頃、パン屋の猫は最後のお客を十年前の家まで送った。",
            "别写谁先道歉。只写早餐桌上又多了一双筷子。|Skip the apology. Write about the extra pair of chopsticks at breakfast.|謝る場面は書かず、朝食の卓に戻った一膳の箸を描こう。",
            "邻居家的猫每天借走一支铅笔，今天还了一本小说。|The cat next door borrowed a pencil every day. Today it returned a novel.|隣の猫は毎日鉛筆を借りに来た。今日、返しに来たのは一冊の小説だった。",
            "雨声停了，屋檐下还有两个人在等。写出他们都不愿先走的理由。|The rain stopped. Two people still wait under the eaves. Why won’t either leave first?|雨はやんだのに、軒下にはまだ二人。どちらも先に帰らない理由を書こう。",
            "猫把旧钥匙推到他脚边。可那扇门，去年就连着老屋一起拆了。|The cat nudged an old key to his feet. The door had gone with the house last year.|猫が古い鍵を足元に押しやった。その扉は去年、家と一緒に取り壊されたはずだった。"
        };
        private string Tale{get{return tales[slip].Split('|')[lang=="en"?1:lang=="ja"?2:0];}}
        [DllImport("user32.dll")]private static extern IntPtr MonitorFromPoint(Point pt,uint flags);
        [DllImport("shcore.dll")]private static extern int GetDpiForMonitor(IntPtr mon,int kind,out uint dx,out uint dy);
        internal PlayWindow(string who,string language,PlayBook scores,Action<string> react,Rectangle pet)
        {
            book=scores;actor=who;lang=language;game=Favorite(actor);answer=react;
            SetStyle(ControlStyles.AllPaintingInWmPaint|ControlStyles.UserPaint|ControlStyles.OptimizedDoubleBuffer,true);
            StartPosition=FormStartPosition.Manual;FormBorderStyle=FormBorderStyle.None;ShowInTaskbar=false;
            AutoScaleMode=AutoScaleMode.None;KeyPreview=true;Text=OwnerName+" · "+L("玩一会儿","Play break","ミニゲーム");
            Rectangle area=Screen.FromRectangle(pet).WorkingArea;
            uint dpi=96,dy;
            try{if(GetDpiForMonitor(MonitorFromPoint(new Point(pet.Left+pet.Width/2,pet.Top+pet.Height/2),2),0,out dpi,out dy)!=0)dpi=96;}
            catch(DllNotFoundException){}catch(EntryPointNotFoundException){}
            factor=Math.Min(Math.Max(1.2f,dpi/96f),Math.Min((area.Width-14f)/W,(area.Height-14f)/H));
            ClientSize=new Size((int)Math.Round(W*factor),(int)Math.Round(H*factor));
            int x=pet.Left-area.Left>=Width+9?pet.Left-Width-6:pet.Right+6;
            if(x+Width>area.Right-6)x=pet.Left-area.Left>area.Right-pet.Right?area.Left+6:area.Right-Width-6;
            Location=Clamp(area,x,pet.Bottom-Height);
            using(var path=PlayArt.Round(0,0,Width,Height,21*factor))Region=new Region(path);
            timer.Interval=33;timer.Tick+=UpdatePlay;
        }
        protected override CreateParams CreateParams {get{var cp=base.CreateParams;cp.ExStyle|=0x80;return cp;}}
        private Point Clamp(Rectangle area,int x,int y)
        {
            return new Point(Math.Max(area.Left+4,Math.Min(x,area.Right-Width-4)),Math.Max(area.Top+4,Math.Min(y,area.Bottom-Height-4)));
        }
        private void Change(int mode)
        {
            page=mode;entered=time;hover=-1;left=right=paused=false;
            timer.Interval=page==Playing?16:page==Home?42:55;
            lastTime=clock.Elapsed.TotalSeconds;Invalidate();
        }
        internal void BackFromSlip(){if(page==Slip)Press(3);}
        internal void DrawSlip()
        {
            if(page==Playing)returnToGame=true;
            int index=actor=="Local"?3:Favorite(actor);
            int last=slip;
            do{slip=index*5+random.Next(5);}while(slip==last);
            game=Favorite(actor);copied=0;
            Change(Slip);answer("pet");
        }
        private void StartGame()
        {
            Array.Clear(lift,0,lift.Length);round=new PlayRound(game);lastEvent=0;nextCheer=time+1;
            Change(Playing);
        }
        private void Finish()
        {
            record=round.Score>book.Best(actor,game);
            saveOk=book.Finish(actor,round); Change(Result);
            answer(round.Stars==0?"pet":game==1?"snack":"cheer");
        }
        private void UpdatePlay(object s,EventArgs e)
        {
            double now=clock.Elapsed.TotalSeconds,dt=now-lastTime;lastTime=now;
            if(dt>1.5&&page==Playing)Pause(true);
            if(paused||dt<0)return;
            Step(Math.Min(dt,.3));
            if(page==Home||page==Playing||time-entered<1.25||Math.Abs(copied)>time-.25&&copied!=0)Invalidate();
        }
        private void Step(double dt)
        {
            if(paused)return;time+=dt;
            if(page!=Playing)return;
            if(left!=right)round.Move(round.Basket+(right?1:-1)*dt*1.28);
            round.Tick(dt);
            if(game==1)for(int i=0;i<4;i++)
                lift[i]+=((round.Flash==i?1:0)-lift[i])*(float)(1-Math.Exp(-dt*17));
            CheckEvent();
        }
        private void CheckEvent()
        {
            if(page!=Playing)return;
            if(round.Done){Finish();return;}
            if(lastEvent==round.EventId)return;
            lastEvent=round.EventId;
            if(round.LastGood&&round.Combo>=3&&time>nextCheer){
                nextCheer=time+4.2;answer(round.Combo>=6?"cheer":"pet");
            }
        }
        private void Pause(bool value)
        {
            if(page!=Playing)return;
            paused=value;left=right=false;hover=-1;lastTime=clock.Elapsed.TotalSeconds;
            timer.Interval=paused?220:16;Invalidate();
        }
        protected override void OnShown(EventArgs e){base.OnShown(e);lastTime=clock.Elapsed.TotalSeconds;timer.Start();}
        protected override void OnDeactivate(EventArgs e){base.OnDeactivate(e);keysDown.Clear();Pause(true);}
        protected override void Dispose(bool disposing){if(disposing){timer.Stop();timer.Dispose();}base.Dispose(disposing);}
        private RectangleF Field(int i)
        {
            if(game==1)return new RectangleF(35+i%2*159,126+i/2*121,147,109);
            return new RectangleF(48+i%3*96,115+i/3*89,88,81);
        }
        private int Hit(float x,float y)
        {
            if(x<0||x>W||y<0||y>H)return -1;
            if(y<54)return x>324?9:-2;
            if(page==Home){
                if(y>=57&&y<98&&x>=14&&x<362)return 20+Math.Min(2,(int)((x-14)/116));
                if(y>=397&&y<444&&x>=18&&x<=358)return 1;
                if(y>=446&&y<=482&&x>=18&&x<358)return x<188?4:5;
            }
            if(page==Playing){
                if(y>=54&&y<100&&x>=307)return 2;
                if(y>426&&y<480){
                    if(paused)return x<180?3:2;
                    if(x<124)return 3;
                    if(game==1&&x<246&&round.CanReplay)return 6;
                    if(x>248)return 1;
                }
                if(!paused&&game!=0&&!(game==1&&round.Showing)){
                    for(int i=0;i<(game==1?4:9);i++)if(Field(i).Contains(x,y))return 30+i;
                }
            }
            if(page==Album&&y>=105&&y<396&&x>17&&x<359)return 20+Math.Min(2,(int)((y-105)/97));
            if(page==Result||page==Slip||page==Album){
                if(y>=394&&y<441&&x>17&&x<359)return page==Result?1:page==Slip?4:3;
                if(y>=442&&y<=482&&x>17&&x<359&&page!=Album)return x<188?3:page==Slip?7:5;
            }
            return -1;
        }
        private void Press(int id)
        {
            if(id==9){Close();return;}
            if(id==1)StartGame();
            if(id==2)Pause(!paused);
            if(id==3){
                if(page==Slip&&returnToGame){game=round.Game;returnToGame=false;Change(Playing);Pause(true);}
                else Change(Home);
            }
            if(id==4)DrawSlip();
            if(id==5)Change(Album);
            if(id==6&&page==Playing&&!paused)round.Replay();
            if(id==7&&page==Slip){
                try{Clipboard.SetText(Tale);copied=time+1.5;}
                catch(ExternalException){copied=-time-1.5;}
            }
            if(id>=20&&id<23){game=id-20;Change(Home);}
            if(id>=30&&page==Playing&&!paused){round.Tap(id-30);CheckEvent();}
            Invalidate();
        }
        protected override void OnMouseDown(MouseEventArgs e)
        {
            base.OnMouseDown(e);if(e.Button!=MouseButtons.Left)return;
            float x=e.X/factor,y=e.Y/factor;
            int id=Hit(x,y);
            if(id==-2){dragging=Capture=true;origin=Location;anchor=Cursor.Position;return;}
            if(page==Playing&&!paused&&game==0&&y>=Y&&y<=Y+High)round.Move((x-X)/Board);
            if(id>=0)Press(id);
        }
        protected override void OnMouseMove(MouseEventArgs e)
        {
            base.OnMouseMove(e);
            if(dragging){
                Point p=Cursor.Position;
                Location=Clamp(Screen.FromPoint(p).WorkingArea,origin.X+p.X-anchor.X,origin.Y+p.Y-anchor.Y);return;
            }
            float x=e.X/factor,y=e.Y/factor;
            if(page==Playing&&!paused&&game==0&&y>=Y-8&&y<=Y+High+18)round.Move((x-X)/Board);
            int id=Hit(x,y);if(id!=hover){hover=id;Invalidate();}
            Cursor=id==-2?Cursors.SizeAll:id>=0?Cursors.Hand:Cursors.Default;
        }
        protected override void OnMouseUp(MouseEventArgs e){base.OnMouseUp(e);dragging=Capture=false;}
        protected override void OnMouseCaptureChanged(EventArgs e){base.OnMouseCaptureChanged(e);if(!Capture)dragging=false;}
        protected override void OnMouseLeave(EventArgs e){base.OnMouseLeave(e);hover=-1;Invalidate();}
        protected override bool IsInputKey(Keys keyData)
        {
            Keys k=keyData&Keys.KeyCode;
            return k==Keys.Left||k==Keys.Right||base.IsInputKey(keyData);
        }
        protected override void OnKeyDown(KeyEventArgs e)
        {
            base.OnKeyDown(e);
            if(e.Alt||e.Control)return;
            Keys k=e.KeyCode;
            if(!keysDown.Add(k))return;
            if(k==Keys.Escape){if(page==Playing&&!paused)Pause(true);else if(page!=Home)Press(3);else Close();return;}
            if(k==Keys.Space||k==Keys.Enter){Press(page==Playing?2:page==Slip?4:page==Album?3:1);e.Handled=true;return;}
            int number=(int)k-(int)Keys.D1;
            if(k>=Keys.NumPad1&&k<=Keys.NumPad9)number=(int)k-(int)Keys.NumPad1;
            if(page==Home||page==Album){
                if(k==Keys.Left||k==Keys.Right)Press(20+(game+(k==Keys.Left?2:1))%3);
                if(number>=0&&number<3)Press(20+number);
                if(k==Keys.I)DrawSlip();
            }else if(page==Playing&&!paused){
                if(k==Keys.Left)left=true;
                if(k==Keys.Right)right=true;
                if(k==Keys.R)round.Replay();
                if(number>=0&&number<(game==1?4:9)&&game!=0)Press(30+number);
            }
        }
        protected override void OnKeyUp(KeyEventArgs e)
        {
            base.OnKeyUp(e);keysDown.Remove(e.KeyCode);if(e.KeyCode==Keys.Left)left=false;if(e.KeyCode==Keys.Right)right=false;
        }
        private void Button(PlayArt a,int id,string label,float x,float y,float w,float h,bool primary=false,bool active=true)
        {
            Color fg=primary?Color.White:a.Accent;
            if(primary)a.Box(PlayArt.A(a.Accent,38),x,y+3,w,h,13);
            if(primary){
                a.Tint(hover==id?a.Accent:PlayArt.C(game==0?0x5487C5:game==1?0xCA6654:0x926ABC),hover==id?a.Ink:a.Accent,x,y,w,h,13,62);
                a.Edge(PlayArt.A(Color.White,77),x+2,y+2,w-4,h-4,11,1);
                if(w>220)a.Spark(x+21,y+h/2,6,PlayArt.A(Color.White,190));
                if(w>220)a.Spark(x+w-21,y+h/2,6,PlayArt.A(Color.White,190));
            }else{
                a.Box(hover==id&&active?a.Soft:a.Light,x,y,w,h,13);
                a.Edge(a.Soft,x,y,w,h,13,1);
            }
            a.Text(label,active?fg:PlayArt.A(fg,108),primary?15:13,x+3,y-1,w-6,h,true);
        }
        private void Stars(PlayArt a,float center,float y,int n,float size)
        {
            for(int i=0;i<3;i++){
                float x=center+(i-1)*size*1.14f;
                if(i<n)a.Icon("star",x,y,size,(i-1)*9,true);
                else a.Spark(x,y,size*.45f,PlayArt.A(a.Accent,66));
            }
        }
        private void DrawScene(PlayArt a,float top,float height,bool hero)
        {
            Graphics g=a.G;var old=g.Save();
            g.TranslateTransform(X,top);
            using(var p=PlayArt.Round(0,0,Board,height,18))g.SetClip(p,CombineMode.Intersect);
            a.Sky(Board,height,time);
            if(hero)a.Hero(Board,height,time);
            if(page==Playing&&game==0){
                foreach(var d in round.Drops){
                    float dx=(float)d.X*Board,dy=(float)d.Y*(height-14);
                    if(!d.Ink){
                        a.Glow(dx,dy,26,PlayArt.A(Color.White,180));
                        for(int n=0;n<3;n++)a.Spark(dx+6*(float)Math.Sin(time*5+n*2+dx),dy-23-n*8,3.8f-.8f*n,PlayArt.A(Color.White,220-n*46));
                    }
                    a.Icon(d.Ink?"ink":"gem",dx,dy,d.Ink?34:36,(float)Math.Sin(time*3+d.X*7)*11);
                }
                float x=(float)round.Basket*Board;
                a.Oval(PlayArt.A(a.Accent,39),x,height-10,36,6);
                float catchDip=round.LastGood&&round.EventAge<.32?(float)Math.Sin(Math.PI*round.EventAge/.32):0;
                a.Icon("basket",x,(height-14)*(float)PlayRound.Rail+7+3*catchDip,84);
            }
            g.Restore(old);
        }
        private void Label(PlayArt a,string text,float y,float h=29,bool big=false)
        {
            a.Text(text,big?a.Ink:a.Dim,big?18:13,17,y,W-34,h,big,true,true);
        }
        private void DrawHome(PlayArt a)
        {
            a.Box(a.Light,15,57,346,39,13);
            for(int i=0;i<3;i++){
                int x=17+115*i;
                if(game==i||hover==i+20)a.Box(game==i?a.Soft:PlayArt.A(a.Soft,124),x,59,112,35,11);
                a.Icon(artNames[i],x+16,76,20);
                a.Text(NameOf(i),game==i?a.Ink:a.Dim,lang=="zh"?13:12,x+25,58,85,36,game==i);
            }
            DrawScene(a,106,205,true);
            a.Box(PlayArt.A(a.Paper,228),27,117,89,25,12);
            a.Text(L("最高 ","Best ","最高 ")+book.Best(actor,game),a.Ink,12,27,116,89,26,true);
            a.Box(PlayArt.A(a.Paper,221),279,117,69,25,12);
            Stars(a,313,129,book.Stars(actor,game),16);
            Label(a,game==0?L("接住掉下来的冰晶！","Catch the falling crystals!","氷の結晶をキャッチ！"):
                game==1?L("记得我的下午茶顺序吗？","Remember my tea order?","お茶の順番、覚えた？"):
                L("看谁的小爪子更快！","Who has the quickest paws?","どっちの肉球が速いかな？"),315,32,true);
            string hint=game==0?L("移动鼠标或按左右键控制小篮。接冰晶，躲墨团。","Move the mouse or use ← → to catch crystals. Avoid ink.","マウスか左右キーで籠を移動。結晶を集めて、墨を避けよう。"):
                game==1?L("记住亮起的茶点，按顺序点回来。每轮可重看一次。","Repeat the glowing treats in order. One replay per round.","光った順にお菓子をタップ。各ラウンドで一度だけ再生できます。"):
                L("点亮起的星星，别碰墨团。连中三颗有加分！","Tap the stars, skip the ink. Three in a row earn a bonus!","星をタップして、墨には注意。3 連続でボーナス！");
            Label(a,hint,345,44);
            Button(a,1,game==1?L("开始茶会   ·   5 轮","Start tea   ·   5 rounds","お茶会を始める   ·   全 5 回"):
                L("开始游戏   ·   30 秒","Play   ·   30 seconds","スタート   ·   30 秒"),17,397,342,43,true);
            Button(a,4,L("抽一张灵感签","Story spark","ひらめきくじ"),17,450,165,29);
            Button(a,5,L("我的星章","Star album","星の手帳"),193,450,166,29);
        }
        private void DrawRound(PlayArt a)
        {
            a.Box(a.Light,16,57,344,40,13);
            a.Text(L("得分 ","Score ","得点 ")+round.Score,a.Ink,14,25,58,101,34,true);
            a.Text(L("连击 ","Combo ","連続 ")+round.Combo,a.Accent,13,124,58,96,34,true);
            a.Text(game==1?round.Level+" / 5":(int)Math.Ceiling(round.TimeLeft)+" s",a.Ink,15,226,58,79,34,true);
            Button(a,2,paused?"▶":"Ⅱ",310,60,44,31);
            if(game!=1)a.Box(a.Accent,26,93,273*(float)(round.TimeLeft/30),3,1.5f);
            else for(int n=0;n<round.Sequence.Count;n++){
                float px=164+(n-(round.Sequence.Count-1)*.5f)*14;
                a.Oval(round.Progress>n?a.Accent:a.Soft,px,92,3,3);
            }
            DrawScene(a,Y,High,false);
            float hitX=X+Board*(float)round.LastX,hitY=Y+High*.84f;
            if(game!=0)for(int i=0;i<(game==1?4:9);i++){
                RectangleF cell=Field(i);float x=cell.X+cell.Width/2,y=cell.Y+cell.Height/2;
                bool teaGame=game==1,lit=teaGame&&round.Flash==i,hot=hover==30+i&&(!teaGame||!round.Showing);
                bool hit=round.LastHit==i&&round.EventAge<.22;
                bool wrong=hit&&!round.LastGood;
                if(teaGame){
                    float ease=lift[i];
                    a.Plate(x,y,i,lit,hot,wrong,1+ease*.034f);
                    a.Icon(tea[i],x,y-4-6*ease,65+10*ease,-7*ease);
                    if(i==0)for(int j=0;j<2;j++){
                        float u=x-11+j*12,v=y-28-5*ease;
                        using(var pen=new Pen(PlayArt.A(a.Accent,93),1.5f))
                            a.G.DrawBezier(pen,u,v,u-7,v-4,u+5+(float)Math.Sin(time*3+j)*3,v-8,u,v-12);
                    }
                }else{
                    double life=round.Life[i];
                    a.Orb(x,y,i,round.Cells[i]==1,hot,wrong,(float)life);
                    if(round.Cells[i]!=0){
                        float size=(float)(52*Math.Min(1,Math.Min(.54+life*3,.7+(1-life)*4)));
                        a.Icon(round.Cells[i]==1?"star":"ink",x,y-1,size,(float)Math.Sin(time*6+i)*8);
                    }else if(!hit)a.Spark(x,y,6,PlayArt.A(a.Paper,99));
                }
                if(round.LastHit==i){hitX=x;hitY=y;}
            }
            if(round.EventAge<.7){
                float f=(float)(round.EventAge/.7);
                if(round.LastGood)a.Burst(hitX,hitY,round.EventAge,8);
                float x=Math.Min(W-42,Math.Max(42,hitX)),y=hitY-25-23*f;
                a.Box(PlayArt.A(round.LastGood?a.Accent:PlayArt.C(0xAB515E),(int)(236*(1-f*f))),x-23,y-11,46,23,11);
                a.Text(round.LastGood?"+"+round.LastDelta:round.LastDelta==0?"…":round.LastDelta.ToString(),PlayArt.A(Color.White,(int)(255*(1-f*f))),13,x-23,y-12,46,23,true);
            }
            if(paused){
                a.Box(PlayArt.A(a.Ink,209),X,Y,Board,High,18);
                a.Text(L("暂停中","Paused","一時停止中"),Color.White,23,X,215,Board,48,true);
                a.Text(L("按空格继续","Space to resume","スペースで再開"),Color.White,14,X,262,Board,29);
                Button(a,3,L("结束这局","Leave round","終了"),17,431,152,43);
                Button(a,2,L("继续玩","Resume","再開"),183,431,176,43,true);
                return;
            }
            string tip=game==1?(round.Showing?L("看仔细啦，记住亮起的顺序","Watch the order…","光る順番を覚えてね"):
                L("轮到你了  ","Your turn  ","あなたの番  ")+round.Progress+" / "+round.Sequence.Count+"  ·  "+(round.RetryLeft?L("可再试一次","1 retry","やり直し可"):L("最后一次","Last try","最後の挑戦"))):
                game==0?L("鼠标移动或 ← → 接冰晶，躲墨团","Mouse or ← →   ·   Avoid ink","マウス・左右キーで移動。墨に注意"):
                L("点星星，或按对应数字键","Tap stars or use number keys","星をタップ、または数字キー");
            Label(a,tip,389,31);
            Button(a,3,L("回到选单","Menu","メニュー"),17,432,104,41);
            if(game==1)Button(a,6,L("重看一次","Replay","再生"),132,432,112,41,false,round.CanReplay);
            else Stars(a,W/2,454,round.Stars,23);
            Button(a,1,L("重新开始","Restart","やり直す"),255,432,104,41);
        }
        private string Reaction()
        {
            if(round.Stars==0)return L("再来一局？这次我陪你慢慢来。","One more? Let's take it slow.","もう一回？ 今度は一緒にゆっくり。");
            if(actor=="Claude")return L("最后一块小蛋糕，留给你啦。","I saved the last slice for you.","最後のひと切れはあなたに。");
            if(actor=="Gemini")return L("给你一颗星，藏进下个故事里！","Hide a star in your next story!","次の物語に星をひとつ隠そう！");
            if(actor=="GPT")return L("我的珍藏又多了一件，交给你保管。","A new treasure. Keep it safe for me.","新しい宝物、あなたに預けるわ。");
            return L("喵，把小爪印盖在这里。","My paw print, just for you.","肉球のはんこ、ぺたっ。");
        }
        private void DrawResult(PlayArt a)
        {
            DrawScene(a,63,181,false);
            float age=(float)(time-entered);
            a.Box(PlayArt.A(a.Ink,34),54,84,268,147,22);
            a.Tint(a.Paper,a.Light,54,80,268,147,22);
            a.Edge(a.Soft,60,86,256,135,18,1.4f);
            for(int side=-1;side<=1;side+=2){
                float x=188+side*106;
                a.Spark(x,151,11,a.Soft);a.Spark(x-side*19,131,6,a.Soft);a.Spark(x-side*13,172,5,a.Accent);
                a.Line(PlayArt.A(a.Accent,121),1.5f,x,111,x-side*33,111);
                a.Heart(x,111,4,a.Accent);
            }
            a.Text(record?L("刷新纪录！","Personal best!","記録更新！"):L("本局得分","Your score","今回の得点"),a.Accent,16,54,90,268,28,true);
            a.Text(round.Score.ToString(),a.Ink,40,54,115,268,61,true);
            a.Medal(188,195,round.Stars,age);
            Label(a,Reaction(),252,45,true);
            a.Box(a.Light,17,306,342,72,16);
            string[] stats={game==1?L("完成轮数","Rounds","クリア"):L("命中","Hits","ヒット"),L("最长连击","Top combo","最高連続"),L("最高分","Best","最高得点")};
            for(int i=0;i<3;i++){
                int x=17+i*114;
                string n=i==0?(game==1?round.Completed+" / 5":round.Hits.ToString()):(i==1?round.BestCombo:book.Best(actor,game)).ToString();
                if(i>0)a.Line(a.Soft,2,x,319,x,365);
                a.Text(stats[i],a.Dim,12,x,312,114,23);
                a.Text(n,a.Ink,18,x,335,114,34,true);
            }
            if(!saveOk)a.Text(L("暂未写入磁盘，本次记录仅在内存中","Record in memory only","記録はメモリ内のみ"),a.Accent,11,17,376,342,19);
            Button(a,1,L("再玩一次","Play again","もう一回"),17,397,342,43,true);
            Button(a,3,L("选别的游戏","More games","ゲームを選ぶ"),17,450,165,29);
            Button(a,5,L("我的星章","Star album","星の手帳"),193,450,166,29);
        }
        private void DrawSlipPage(PlayArt a)
        {
            var state=a.G.Save();
            float rise=(float)Math.Max(0,1-(time-entered)*3.4);
            a.G.TranslateTransform(0,14*rise*rise);
            a.Box(a.Light,18,65,340,309,21);
            a.Edge(a.Soft,27,75,322,289,15,2);
            a.Icon(actor=="Local"?"paw":artNames[game],188,130,75,-8+rise*12);
            a.Spark(127,110,10,a.Accent);a.Heart(245,145,10,PlayArt.C(0xF19793));
            a.Text(L("故事开头","Story starter","物語の書き出し")+"   ·   0"+(slip%5+1),a.Accent,13,34,175,308,27,true);
            for(int i=0;i<28;i++)a.Line(a.Soft,2,52+i*10,215,56+i*10,215);
            a.Text(Tale,a.Ink,lang=="zh"?18:16,46,221,284,134,true,true,true);
            a.G.Restore(state);a.Burst(188,124,time-entered,12);
            Button(a,4,L("再抽一张","Draw another","もう一枚"),17,397,342,43,true);
            Button(a,3,returnToGame?L("回到游戏","Back to game","ゲームに戻る"):L("玩一会儿","Play break","ミニゲーム"),17,450,165,29);
            Button(a,7,copied>time?L("已复制","Copied","コピー済み"):-copied>time?L("复制失败，重试","Retry copy","再試行"):L("复制开头","Copy text","コピー"),193,450,166,29);
        }
        private void DrawAlbum(PlayArt a)
        {
            int total=book.Total(actor);
            Label(a,L("已收集 ","Collected ","集めた星  ")+total+" / 9",57,40,true);
            for(int i=0;i<3;i++){
                int y=105+i*97;
                var theme=new PlayArt(a.G,i);
                a.Box(hover==20+i?theme.Soft:theme.Light,17,y,342,90,17);
                a.Icon(artNames[i],55,y+42,51,-8);
                a.Text(NameOf(i),theme.Ink,15,90,y+6,158,28,true,false);
                Stars(a,301,y+22,book.Stars(actor,i),24);
                a.Text(L("最高分 ","Best ","最高得点 ")+book.Best(actor,i)+"    ·    "+L("局数 ","Plays ","回数 ")+book.Plays(actor,i),theme.Accent,13,90,y+35,257,23,true,false);
                string goals=i==0?"60 / 160 / 280":i==1?L("1 / 3 / 5 轮","1 / 3 / 5 rounds","1 / 3 / 5 ラウンド"):"60 / 150 / 260";
                a.Text(L("星章目标   ","Goals   ","目標   ")+goals,theme.Dim,12,90,y+57,257,23,false,false);
            }
            Button(a,3,L("回到选单","Menu","メニュー"),17,397,342,43,true);
            Label(a,total>=3?L("已解锁流星雨！连摸桌宠三下试试。","Star shower unlocked! Pat three times.","流星群を解放！ 3 回なでてみて。"):
                  L("集满 3 枚星章，解锁摸头流星雨。","Earn 3 stars for a special triple pat.","星を 3 つ集めて流星群を解放。"),444,36);
        }
        private void DrawCard(Graphics g,float scale)
        {
            var st=g.Save();g.ScaleTransform(scale,scale);
            var a=new PlayArt(g,game);
            using(var paper=new SolidBrush(a.Paper))g.FillRectangle(paper,-1,-1,W+2,H+2);
            a.Edge(a.Soft,1,1,W-2,H-2,20,2);
            a.Box(a.Soft,15,12,34,34,12);
            a.Icon(actor=="Local"?"paw":artNames[Favorite(actor)],32,29,26,-8);
            string title=page==Slip?L("灵感签","Story spark","ひらめきくじ"):page==Album?L("我的星章","Star album","星の手帳"):
                page==Home?L("玩一会儿","Play break","ミニゲーム"):NameOf(game);
            a.Text(OwnerName+"  ·  "+title,a.Ink,16,58,10,268,36,true,false);
            a.Oval(hover==9?a.Soft:a.Light,343,29,16,16);
            a.Line(a.Dim,2,338,24,348,34);a.Line(a.Dim,2,338,34,348,24);
            if(page==Home)DrawHome(a);
            if(page==Playing)DrawRound(a);
            if(page==Result)DrawResult(a);
            if(page==Slip)DrawSlipPage(a);
            if(page==Album)DrawAlbum(a);
            g.Restore(st);
        }
        protected override void OnPaint(PaintEventArgs e){DrawCard(e.Graphics,factor);}
        private void Snapshot(string folder,string name)
        {
            using(var img=new Bitmap(W*2,H*2))
            using(var g=Graphics.FromImage(img)){
                DrawCard(g,2);
                if(folder!=null)img.Save(Path.Combine(folder,name+".png"),System.Drawing.Imaging.ImageFormat.Png);
            }
        }
        private void AssertPlay(bool success,string code)
        {
            if(!success)throw new InvalidOperationException("Play: "+code);
        }
        internal static void SelfTest(string folder)
        {
            if(folder!=null)Directory.CreateDirectory(folder);
            // Exact start/end instants of tiny confetti must be drawable in GDI+.
            using(var probe=new Surface(new Size(256,288))){
                foreach(string who in new[]{"GPT","Claude","Gemini","Local"})
                    for(int n=0;n<12;n++)foreach(double instant in new[]{.033*n,.033*n+.81,.064*n,.064*n+.92})
                        probe.Sprinkle(who,instant,true,true);
            }
            string temp=Path.Combine(Path.GetTempPath(),Guid.NewGuid().ToString("N")+".json");
            try{
                string[] actors={"GPT","Claude","Gemini"};
                var scores=new PlayBook(temp);
                for(int i=0;i<3;i++){
                    int responses=0;
                    using(var p=new PlayWindow(actors[i],"zh",scores,delegate(string s){ responses++; },new Rectangle(600,200,250,320))){
                        string name="桌面-"+p.NameOf(i);
                        p.AssertPlay(p.game==i,"choice");
                        p.Snapshot(folder,name+"-选单");
                        p.Press(p.Hit(80,415));
                        p.AssertPlay(p.page==Playing,"start");
                        p.round=new PlayRound(i,531);
                        p.Step(.29);p.OnDeactivate(EventArgs.Empty);p.Step(1);
                        p.AssertPlay(p.paused&&p.round.Elapsed==.29,"pause");
                        p.DrawSlip();p.AssertPlay(p.page==Slip,"running slip");
                        p.Press(p.Hit(60,466));
                        p.AssertPlay(p.page==Playing&&p.game==i&&p.paused,"retain round");
                        p.Press(p.Hit(260,452));
                        p.OnKeyDown(new KeyEventArgs(Keys.Space));p.OnKeyDown(new KeyEventArgs(Keys.Space));
                        p.AssertPlay(p.paused,"space repeat");
                        p.OnKeyUp(new KeyEventArgs(Keys.Space));
                        p.OnKeyDown(new KeyEventArgs(Keys.Space));p.OnKeyUp(new KeyEventArgs(Keys.Space));
                        bool snapped=false;
                        for(int tick=0;tick<1700&&p.page==Playing;tick++){
                            var r=p.round;
                            if(!snapped&&(i==1?r.Flash>=0:r.Elapsed>8.5&&(i==2?Array.IndexOf(r.Cells,1)>=0:r.Drops.Count>=3))){
                                p.Snapshot(folder,name);snapped=true;
                            }
                            if(i==0&&r.Drops.Count>0){
                                var d=r.Drops[0];r.Move(d.Ink?1-d.X:d.X);
                            }else if(i==1&&!r.Showing){
                                var rec=p.Field(r.Sequence[r.Progress]);
                                p.Press(p.Hit(rec.Left+40,rec.Top+40));
                            }else if(i==2){
                                for(int n=0;n<9;n++)if(r.Cells[n]==1&&r.Life[n]<.5){
                                    var rec=p.Field(n);p.Press(p.Hit(rec.Left+30,rec.Top+30));
                                }
                            }
                            p.Step(.04);
                        }
                        p.AssertPlay(snapped&&p.page==Result&&p.round.Stars==3&&p.saveOk&&responses>=3,"result "+i);
                        p.Step(1.1);p.Snapshot(folder,name+"-结算");
                        p.Press(p.Hit(260,465));p.Step(1);
                        p.AssertPlay(p.page==Album&&scores.Plays(actors[i],i)==1,"star album");
                        p.Snapshot(folder,i==0?"桌面-我的星章":name+"-星章");
                        p.Press(p.Hit(150,215));p.AssertPlay(p.page==Home&&p.game==1,"album choice");
                        p.Press(p.Hit(64,461));p.Step(1);
                        int before=p.slip;
                        p.Press(p.Hit(160,422));p.Step(1);
                        p.AssertPlay(p.page==Slip&&before!=p.slip&&p.Tale.Length>0,"story");
                        p.Snapshot(folder,name+"-灵感签");
                    }
                }
                foreach(string language in new[]{"ja","en"})using(var p=new PlayWindow("Claude",language,scores,delegate(string s){},new Rectangle(0,0,300,320))){
                    p.Snapshot(folder,"桌面-"+language);p.DrawSlip();p.Step(2);p.Snapshot(folder,"桌面-"+language+"-灵感签");
                }
                Console.WriteLine("PASS pet game cards: mouse, pause, stories, 3 wins, album, locales");
            }finally{if(File.Exists(temp))File.Delete(temp);}
        }
    }
}
