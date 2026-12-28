using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Threading;
using System.Windows.Forms;

namespace DeskWriter
{
    internal sealed partial class Companion : Form
    {
        private const string Website = "http://127.0.0.1:18746/";
        private readonly Sprites sprites;
        private Surface surface;
        private readonly Studio studio = new Studio(Studio.Port);
        private Status state = new Status();
        private readonly Stopwatch clock = Stopwatch.StartNew();
        private readonly System.Windows.Forms.Timer timer = new System.Windows.Forms.Timer { Interval = 15 };
        private readonly Motion motion = new Motion();
        private readonly string framesRoot;
        private Portal portal;
        private Peek peek;
        private bool curtained, quitting;
        private readonly bool hiddenCheck;
        private bool hidden, blocked;
        private int lastX;
        private long renderedAt, frozenAt;
        private readonly EventWaitHandle replay,transfer,recall;
        private bool followPointer;
        private long followUntil;
        private bool demoRequested, reverse, parkOnStart;
        private int rounds;
        private readonly NotifyIcon tray;
        private readonly PetMenu menu;
        private readonly Random random = new Random();
        private string clip = "", manual = "";
        private bool captured, moving, paused, polling, fixedSpot;
        private long start, until, pollDue, napDue;
        private int quietBreak;
        private long idleLoop=-1;
        private string variation="idle";
        private const int DefaultScale = 150;
        private int scalePercent = DefaultScale, previousFrame = -1;
        private Point anchor, origin;
        private Point? zoomFeet;

        internal Companion(string path, bool hiddenCheck = false, EventWaitHandle replayEvent = null, bool demo = false, bool park = false, EventWaitHandle transferEvent=null,EventWaitHandle recallEvent=null)
        {
            framesRoot = path;
            replay = replayEvent;transfer=transferEvent;recall=recallEvent;
            demoRequested = demo;
            parkOnStart = park;
            this.hiddenCheck = hiddenCheck;
            menu = new PetMenu(path);
            sprites = new Sprites(path);
            FormBorderStyle = FormBorderStyle.None;
            Text = T("写作室桌宠");
            StartPosition = FormStartPosition.Manual;
            AutoScaleMode = AutoScaleMode.None;
            ShowInTaskbar = false;
            TopMost = true;
            ClientSize = PetSize(DefaultScale);
            if (!hiddenCheck) SnapToCorner();
            else Location = new Point(0, 0);
            surface = new Surface(ClientSize);
            menu.Opening += delegate { RebuildMenu(); };
            tray = new NotifyIcon { Icon = SystemIcons.Application, ContextMenuStrip = menu,
                Text = this.Text + " · " + T("正在连接"), Visible = !hiddenCheck };
            tray.DoubleClick += delegate {
                if (blocked || quitting) return;
                bool restore = hidden || portal!=null || peek!=null;
                SetHidden(false);
                if (!restore) { SnapToCorner(); Preview("pet"); }
            };
            timer.Tick += Tick;
        }
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern bool IsWindowVisible(IntPtr hwnd);
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern bool GetPhysicalCursorPos(out Point point);
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern short GetAsyncKeyState(int key);
        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern int GetSystemMetrics(int index);
        private static Point PhysicalCursor()
        {
            Point p;
            return GetPhysicalCursorPos(out p) ? p : Cursor.Position;
        }
        private static bool PrimaryHeld()
        {
            // The browser still owns mouse capture. GetKeyState may contain
            // the previous input state in this non-activating window's queue.
            return GetAsyncKeyState(GetSystemMetrics(23)!=0 ? 2 : 1)<0;
        }

        private void CheckHidden(bool condition, string message)
        {
            if (Visible || IsWindowVisible(Handle) || tray.Visible || menu.Visible || timer.Enabled || polling)
                throw new InvalidOperationException("unexpected active window");
            if (!condition) throw new InvalidOperationException(message);
        }
        private ToolStripMenuItem FindMenu(string title)
        {
            ToolStripMenuItem item = menu.FindCommand(title);
            if (item != null) return item;
            throw new InvalidOperationException("missing menu item " + title);
        }
        // Create a real, hidden HWND. No Show, message loop, timer, request, or mouse input.
        internal static void TestWindow(string root, bool preview = false)
        {
            using(Companion cold=new Companion(root,true))
            {
                cold.surface.Paint(null);
                cold.surface.Present(cold.Handle,cold.Location);
                cold.ReceiveDrag(0,new Point(620,350),true);
                cold.CheckHidden(cold.clip=="" && !cold.surface.HasAlphaSilhouette(),"no placeholder on cold transfer");
                cold.Accept(new Status{Online=true,Actor="Claude"});
                cold.CheckHidden(cold.clip=="Claude/drag" && cold.surface.HasAlphaSilhouette(),"first frame is host");
                Point landed=cold.Location;
                cold.FollowDrag(100,new Point(640,390),false);
                cold.CheckHidden(!cold.moving && !cold.followPointer && cold.Location==landed,"release retains position");
                cold.TestMonitorSeams();
            }
            using(Companion parked=new Companion(root,true,null,false,true))
            {
                parked.surface.Paint(null);
                parked.surface.Present(parked.Handle,parked.Location);
                var home=parked.Location;
                parked.Accept(new Status { Online=true, Actor="Gemini" });
                parked.DrawPeek(parked.clock.ElapsedMilliseconds+1800);
                parked.CheckHidden(parked.peek!=null && parked.peek.Docked && parked.hidden && parked.surface.HasAlphaSilhouette(),"startup peek");
                parked.SetHidden(false);
                parked.DrawPeek(parked.clock.ElapsedMilliseconds+1800);
                parked.Accept(new Status { Online=true, Actor="Gemini" });
                parked.CheckHidden(parked.peek==null && !parked.hidden && parked.Location==home,"one-time peek");
            }
            using (Companion form = new Companion(root, true))
            {
                form.CheckHidden(form.Handle != IntPtr.Zero, "HWND");
                form.surface.Paint(null);
                form.surface.Present(form.Handle, form.Location);
                form.Accept(new Status { Online = true, Actor = "GPT" });
                form.CheckHidden(form.clip == "GPT/idle" && form.surface.HasAlphaSilhouette(), "idle");
                long initial=form.start;
                form.start=initial-7280;form.Render();
                form.CheckHidden(form.variation=="wonder"&&form.sprites.Count==36,"first idle accent");
                form.PauseMotion(true);form.Render();
                form.CheckHidden(form.variation=="wonder","accent pause");
                form.PauseMotion(false);form.start=initial-19300;form.Render();
                form.CheckHidden(form.variation=="savor"&&form.sprites.Count==36,"second idle accent");
                form.start=initial;form.Render();
                form.CheckHidden(form.variation=="idle","neutral standing");
                Console.WriteLine("PASS alternating standing gestures, pause and return");
                Point at=form.Location;
                var screen=Screen.FromRectangle(form.Bounds).WorkingArea;
                var center=new Point(screen.Left+screen.Width/2,screen.Top+screen.Height/2);
                form.ReceiveDrag(100,center,true);
                form.FollowDrag(180,new Point(center.X+50,center.Y),true);
                form.CheckHidden(form.followPointer && form.moving && form.Left==center.X+50-form.Width/2,"browser drag transfer");
                form.FollowDrag(250,center,false);
                form.CheckHidden(!form.followPointer && !form.moving,"browser drag release");
                form.StopPreview();form.Location=at;form.Render();
                form.RebuildMenu();
                form.CheckHidden(form.FindMenu("大小").DropDownItems.Count == 6 &&
                    form.FindMenu("返回写作室").Enabled && form.FindMenu("跟随写作进度").Checked, "menu");
                form.CheckHidden(form.ClientSize==PetSize(150) && form.FindMenu("大小").DropDownItems[4].Text=="150%" &&
                    ((ToolStripMenuItem)form.FindMenu("大小").DropDownItems[4]).Checked, "initial 150 percent");
                form.CheckHidden(form.menu.CheckCard(), "paint menu");
                Console.WriteLine("PASS default 150%, menu {0}x{1}, scaled hit targets",form.menu.Width,form.menu.Height);
                if (preview) form.menu.SaveCard();
                form.menu.ClickTile("玩一会儿");
                form.CheckHidden(form.games!=null && !form.games.Visible,"open games");
                var playing=form.games;
                form.Accept(new Status());
                form.Accept(new Status{Online=true, Actor="GPT", Language="ja"});
                form.CheckHidden(form.games==playing&&!playing.IsDisposed&&playing.Text.Contains("ミニゲーム"),"preserve round on reconnect and language change");
                form.Accept(new Status{Online=true, Actor="GPT"});
                form.PauseMotion(true);form.Pat();form.Pat();
                form.CheckHidden(form.pats==0,"paused pats");
                form.PauseMotion(false);
                form.ClosePlay();form.RebuildMenu();
                form.menu.ClickTile("灵感签");
                form.CheckHidden(form.games!=null && !form.games.Visible,"story slip");
                form.ClosePlay();form.RebuildMenu();
                form.Pat();form.Pat();form.Pat();
                form.CheckHidden(form.specialPat && form.clip=="GPT/cheer","three pats");
                form.StopPreview();
                form.TestLanguages(preview);
                form.menu.ClickTile("锁定位置");
                form.RebuildMenu();
                form.CheckHidden(form.fixedSpot && form.FindMenu("锁定位置").Checked, "position lock");
                form.TestSizeCycle();
                form.FindMenu("锁定位置").PerformClick();
                form.CheckHidden(!form.fixedSpot, "position unlock");
                form.menu.ClickTile("125%");
                form.CheckHidden(form.ClientSize == new Size(320, 360) && form.surface.HasAlphaSilhouette(), "zoom");
                form.menu.ClickTile("打招呼");
                form.CheckHidden(form.clip == "GPT/pet", "manual preview");
                form.Accept(new Status { Online = true, Actor = "GPT", State = "running", Stage = "draft", JobId = 1 });
                form.CheckDesk(false);
                form.CheckHidden(form.clip == "GPT/write" && form.surface.HasAlphaSilhouette(), "write");
                form.OpenPlay(false);
                form.Pat();form.Pat();form.Pat();form.PlayAnswer("cheer");form.Render();
                form.CheckHidden(form.games!=null&&form.clip=="GPT/write"&&form.until==0, "game reactions leave writing alone");
                form.ClosePlay();
                form.Accept(new Status { Online = true, Actor = "GPT", State = "running", Stage = "review", JobId = 1 });
                form.CheckHidden(form.clip == "GPT/read" && form.surface.HasAlphaSilhouette(), "read");
                form.Accept(new Status { Online = true, Actor = "GPT", State = "done", JobId = 1 });
                form.CheckDesk(true);
                form.CheckHidden(form.clip == "GPT/cheer", "celebration");
                form.until = 0;
                form.Render();
                form.CheckHidden(form.clip == "GPT/idle", "return to idle");
                form.FindMenu("变出书桌").PerformClick();
                form.CheckDesk(false);
                form.CheckHidden(form.clip == "GPT/write" && form.rounds == 1, "show desk");
                form.until = 0;
                form.Render();
                form.CheckDesk(true);
                form.CheckHidden(form.clip == "GPT/cheer", "preview complete");
                form.StartDemo(3, 1000);
                form.Render();
                for (int round = 3; round > 0; round--)
                {
                    form.CheckHidden(form.clip == "GPT/idle" && form.rounds == round, "demo idle");
                    form.until = 0;
                    form.Render();
                    form.CheckDesk(false);
                    form.CheckHidden(form.clip == "GPT/write" && form.until - form.start == 4000, "demo writing");
                    form.until = 0;
                    form.Render();
                    form.CheckDesk(true);
                    form.CheckHidden(form.clip == "GPT/cheer", "demo cheer");
                    form.until = 0;
                    form.Render();
                }
                form.CheckHidden(form.clip == "GPT/idle" && form.rounds == 0, "demo done");
                form.StartDemo(3, 0);
                form.Render();
                form.Accept(new Status { Online = true, Actor = "Claude", State = "running", Stage = "review", JobId = 2 });
                form.CheckDesk(false);
                form.CheckHidden(form.clip == "Claude/read" && form.rounds == 0 && form.surface.HasAlphaSilhouette(), "host change");
                form.TestInteractions();
                Peek.Check(root,preview);
            }
            Console.WriteLine("PASS hidden HWND, UpdateLayeredWindow, menu, lock, scale, preview, work, completion and demo x3");
        }
        private void TestMonitorSeams()
        {
            Rectangle main=new Rectangle(0,0,1920,1040);
            Rectangle left=new Rectangle(-1440,-225,1440,1100);
            Rectangle above=new Rectangle(240,-1080,1920,1080);
            Rectangle[] horizontal={left,main},vertical={above,main};
            foreach(int scale in new int[]{65,100,150,175})
            {
                Size size=PetSize(scale);
                for(int n=-280;n<=280;n++)
                {
                    Point a=new Point(n-size.Width/2,330-size.Height*42/100);
                    Point b=new Point(720-size.Width/2,n-size.Height*42/100);
                    CheckHidden(Across(horizontal,a,size)==a && Across(vertical,b,size)==b,
                        "continuous mixed-DPI seams");
                }
                Point gap=Across(horizontal,new Point(-790,960),size);
                CheckHidden(left.Contains(gap.X+size.Width/2,gap.Y+size.Height*42/100),"reachable at work-area gap");
            }
            Console.WriteLine("PASS blank startup, host on first frame, physical release, horizontal and vertical monitor seams");
        }
        private void TestLanguages(bool preview)
        {
            foreach (string language in new[] { "en", "ja" })
            {
                bool english=language=="en";
                Accept(new Status { Online=true, Actor="GPT", Language=language });
                RebuildMenu();
                CheckHidden(menu.CheckCard() && menu.HasLabel("暂停动作",english?"Pause":"一時停止") &&
                    menu.HasLabel("返回写作室",english?"Studio":"執筆室") &&
                    tray.Text==(english?"GPT · Resting":"GPT · 休憩中"), "localized menu and tray");
                if (preview) menu.SaveCard();
                menu.ClickTile("暂停动作");
                RebuildMenu();
                CheckHidden(paused && menu.HasLabel("继续动作",english?"Resume":"再開"),"localized pause");
                menu.ClickTile("继续动作");
                Accept(new Status());
                CheckHidden(!paused && tray.Text.EndsWith(english?"Reconnecting":"再接続中"),"offline language");
            }
            Accept(new Status { Online=true, Actor="GPT" });
            RebuildMenu();
            CheckHidden(menu.HasLabel("暂停动作","暂停动作") && tray.Text=="GPT · 休息中","legacy locale");
            Console.WriteLine("PASS localized native menu, tray, original command keys, offline and default language");
        }
        private void TestSizeCycle()
        {
            // Exercise the actual menu hit areas with a *hidden* HWND. In
            // particular, growing against a screen edge must not cause drift
            // when shrinking back, even with negative monitor coordinates.
            Rectangle area=Screen.FromHandle(Handle).WorkingArea;
            Location=new Point(area.Right-Width-2,area.Bottom-Height-2);
            Point home=Location;
            Point feet=new Point(Left+Width/2,Bottom);
            Point locked=Location;
            captured=true;
            anchor=new Point(-30000,-30000);
            OnMouseMove(new MouseEventArgs(MouseButtons.Left,0,10,10,0));
            captured=false;
            CheckHidden(fixedSpot && !moving && Location==locked,"locked mouse movement");
            foreach (int value in new int[] {65,80,100,125,150,175,150,125,100,80,65,175,65,100,DefaultScale})
            {
                menu.ClickTile(value+"%");
                Size size=PetSize(value);
                CheckHidden(ClientSize==size && scalePercent==value && surface.HasAlphaSilhouette(),
                    "layered window size "+value);
                CheckHidden(Location==Within(area,new Point(feet.X-size.Width/2,feet.Y-size.Height),size),
                    "foot anchor "+value);
                if(value==175)
                {
                    // Simulate the monitor notification only on this hidden
                    // window. No display resolution or system scale changes.
                    Rectangle before=Bounds;
                    IntPtr hint=System.Runtime.InteropServices.Marshal.AllocHGlobal(16);
                    try
                    {
                        int[] suggested={-1100,-200,-204,808};
                        System.Runtime.InteropServices.Marshal.Copy(suggested,0,hint,4);
                        Message dpi=Message.Create(Handle,0x02e0,new IntPtr(192|(192<<16)),hint);
                        WndProc(ref dpi);
                        CheckHidden(Bounds==before && ClientSize==size,"retained scale on DPI change");
                    }
                    finally { System.Runtime.InteropServices.Marshal.FreeHGlobal(hint); }
                }
                RebuildMenu();
                CheckHidden(fixedSpot && FindMenu("锁定位置").Checked && menu.CheckCard(),"menu after zoom");
                foreach(ToolStripMenuItem entry in FindMenu("大小").DropDownItems)
                    CheckHidden(entry.Checked==(entry.Text==value+"%"),"zoom selection");
            }
            CheckHidden(Location==home,"no resize drift");
            CheckHidden(Within(new Rectangle(-1920,-240,1920,1080),new Point(-100,700),PetSize(175))
                    ==new Point(-448,336),"negative virtual monitor");
            Console.WriteLine("PASS locked drag rejection, 65-175-65 zoom, menu, screen-edge anchor and negative coordinates");
        }
        private void TestInteractions()
        {
            Accept(new Status { Online = true, Actor = "GPT" });
            Rectangle home=Bounds;
            RebuildMenu();
            menu.ClickTile("隐藏桌宠");
            RebuildMenu();
            CheckHidden(hidden && portal==null && peek!=null && peek.ToEdge && menu.CheckCard(), "manual hide");
            long now=clock.ElapsedMilliseconds;
            DrawPeek(now+520);
            Peek partial=peek;
            int midway=peek.Position;
            menu.ClickTile("显示桌宠");
            CheckHidden(!hidden && peek==partial && !peek.ToEdge && peek.Position==midway,"in-place reversal");
            DrawPeek(clock.ElapsedMilliseconds+1600);
            CheckHidden(portal==null && peek==null && Bounds==home && !curtained && surface.HasAlphaSilhouette(), "manual show");
            Accept(new Status { Online=true, Actor="GPT", Disabled=true });
            RebuildMenu();
            CheckHidden(blocked && curtained && portal==null && !surface.HasAlphaSilhouette() && menu.CheckCard(), "server disable");
            Accept(new Status());
            CheckHidden(blocked, "no reveal on connection loss");
            Accept(new Status { Online=true, Actor="GPT" });
            CheckHidden(!blocked && !curtained && portal==null && surface.HasAlphaSilhouette(), "server re-enable");
            BeginDrag(10);
            DragFeedback(76);
            CheckHidden(clip == "GPT/drag", "pickup");
            EndDrag();
            CheckHidden(clip == "GPT/pet", "land greeting");
            RebuildMenu();
            menu.ClickTile("暂停动作");
            CheckHidden(paused, "pause");
            RebuildMenu();
            menu.ClickTile("继续动作");
            CheckHidden(!paused, "resume");
            Preview("rest");
            Thread.Sleep(460);
            Render();
            CheckHidden(clip=="GPT/rest" && motion.EyePosition.Y==162,"sleep");
            Preview("write");
            CheckHidden(clip=="GPT/idle" && !motion.Standing,"rise before desk");
            Thread.Sleep(460);
            Render();
            Render();
            CheckHidden(clip=="GPT/summon" && motion.Standing,"summon once upright");
            start -= 560;
            PauseMotion(true);
            long elapsed=frozenAt-start;
            Thread.Sleep(20);
            PauseMotion(false);
            CheckHidden(Math.Abs(clock.ElapsedMilliseconds-start-elapsed)<5,"resume same frame");
            PauseMotion(true);
            SetHidden(true);
            partial=peek;
            SetHidden(true);
            CheckHidden(peek==partial && peek.ToEdge,"duplicate hide");
            DrawPeek(clock.ElapsedMilliseconds+1800);
            CheckHidden(peek.Docked && surface.HasAlphaSilhouette() && !peek.Hit(new Point(2,2),ClientSize),
                "transparent edge window");
            Message transparent=Message.Create(Handle,0x84,IntPtr.Zero,
                new IntPtr(((peek.Location.Y+2)<<16)|((peek.Location.X+2)&0xffff)));
            WndProc(ref transparent);
            CheckHidden(transparent.Result==new IntPtr(-1),"transparent edge click-through");
            Accept(new Status { Online=true, Actor="Claude" });
            CheckHidden(peek.Docked && peek.Actor=="Claude","edge follows host");
            Accept(new Status { Online=true,Actor="GPT",Disabled=true });
            CheckHidden(blocked && curtained && !surface.HasAlphaSilhouette(),"fully disabled at edge");
            Accept(new Status { Online=true,Actor="GPT" });
            CheckHidden(!curtained && peek.Docked && peek.Actor=="GPT" && surface.HasAlphaSilhouette(),"re-enabled at edge");
            Point hit=new Point(-1,-1);
            for(int y=4;y<Height && hit.X<0;y+=8)
                for(int x=4;x<Width;x+=8)
                    if(peek.Hit(new Point(x,y),ClientSize)){hit=new Point(x,y);break;}
            CheckHidden(hit.X>=0,"clickable face");
            Message opaque=Message.Create(Handle,0x84,IntPtr.Zero,
                new IntPtr(((peek.Location.Y+hit.Y)<<16)|((peek.Location.X+hit.X)&0xffff)));
            WndProc(ref opaque);
            CheckHidden(opaque.Result==new IntPtr(1),"docked face is a client hit");
            OnMouseDown(new MouseEventArgs(MouseButtons.Left,1,hit.X,hit.Y,0));
            OnMouseUp(new MouseEventArgs(MouseButtons.Left,1,hit.X,hit.Y,0));
            DrawPeek(clock.ElapsedMilliseconds+1800);
            CheckHidden(peek==null && Bounds==home && !curtained && paused && surface.HasAlphaSilhouette(),"click restores while paused");
            SetHidden(true);
            DrawPeek(clock.ElapsedMilliseconds+1800);
            RebuildMenu();
            menu.ClickTile("退出桌宠");
            CheckHidden(peek!=null && !peek.ToEdge && quitting && portal==null,"exit first returns home");
            DrawPeek(clock.ElapsedMilliseconds+1800);
            CheckHidden(peek==null && Bounds==home && surface.HasAlphaSilhouette(),"restored before exit");
            Portal current=portal;
            BeginExit();
            SetHidden(false);
            CheckHidden(current!=null && portal==current && portal.Closing && quitting && portal.Position<=0,
                "single goodbye sequence");
            DrawPortal(clock.ElapsedMilliseconds+Portal.Duration+600);
            CheckHidden(curtained && portal==null && !surface.HasAlphaSilhouette(),"transparent exit");
            Console.WriteLine("PASS edge peek, click/menu return, full disable, reversal, pause, return before single farewell");
            Console.WriteLine("PASS offscreen cream menu, hide, disabled, reconnect, grab, drop, greeting, wake-to-desk and pause");
        }
        private void CheckDesk(bool closing)
        {
            if (!sprites.Available(state.Actor, "summon")) return;
            CheckHidden(clip == state.Actor + "/summon" && reverse == closing && sprites.Count == 36,
                "summon direction "+clip+" closing="+closing);
            // Accept() may already have painted a second frame. Sample both
            // endpoints explicitly, including the last standing/seated pose.
            previousFrame=-1;
            RenderAt(start);
            CheckHidden(previousFrame==(closing?35:0) && surface.HasAlphaSilhouette(),"first summon frame");
            Thread.Sleep((int)Math.Ceiling(motion.Duration)+10);
            start=clock.ElapsedMilliseconds-1460;
            RenderAt(start+1460);
            CheckHidden(previousFrame==(closing?0:35) && motion.Standing==closing,"last summon frame");
            start -= 90;
            Render();
        }

        protected override bool ShowWithoutActivation { get { return true; } }
        protected override void WndProc(ref Message m)
        {
            if(m.Msg==0x84 && peek!=null && peek.Docked)
            {
                long coordinates=m.LParam.ToInt64();
                // UpdateLayeredWindow moves the physical surface before
                // WinForms necessarily refreshes the cached Left and Top.
                Point point=new Point((short)coordinates-peek.Location.X,
                                      (short)(coordinates>>16)-peek.Location.Y);
                m.Result=new IntPtr(peek.Hit(point,ClientSize) ? 1 : -1); // HTCLIENT / HTTRANSPARENT
                return;
            }
            // Ignore the suggested scaled rectangle on a monitor switch.
            // This borderless bitmap already uses the author's chosen pixel size.
            if(m.Msg==0x02e0) { m.Result=IntPtr.Zero; return; } // WM_DPICHANGED
            base.WndProc(ref m);
        }
        protected override CreateParams CreateParams
        {
            get
            {
                CreateParams cp = base.CreateParams;
                cp.ExStyle |= 0x80000 | 0x08000000 | 0x80; // Layered, no activation, tool window
                return cp;
            }
        }
        protected override void OnShown(EventArgs e)
        {
            base.OnShown(e);
            napDue = clock.ElapsedMilliseconds + random.Next(65000, 120000);
            surface.Paint(null);
            surface.Present(Handle, Location);
            RebuildMenu();
            timer.Start();
            Tick(this, EventArgs.Empty);
        }
        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                timer.Stop();
                timer.Dispose();
                if (tray != null) { tray.Visible = false; tray.Dispose(); }
                ClosePlay();
                menu.Dispose();
                if (portal != null) portal.Dispose();
                if (peek != null) peek.Dispose();
                motion.Dispose();
                if (sprites != null) sprites.Dispose();
                if (surface != null) surface.Dispose();
            }
            base.Dispose(disposing);
        }
        private void SnapToCorner()
        {
            zoomFeet=null;
            Rectangle area = Screen.FromPoint(PhysicalCursor()).WorkingArea;
            Location = new Point(Math.Max(area.Left, area.Right - Width - 28),
                                 Math.Max(area.Top, area.Bottom - Height - 12));
            previousFrame = -1;
        }
        private Point Confine(Point point)
        {
            Screen[] screens=Screen.AllScreens;
            if(screens.Length==1)return Within(screens[0].WorkingArea,point,ClientSize);
            Rectangle[] work=new Rectangle[screens.Length];
            for(int i=0;i<screens.Length;i++)work[i]=screens[i].WorkingArea;
            return Across(work,point,ClientSize);
        }
        // Clamp to the virtual desktop's outside edges, not each individual
        // monitor. At a gap or a taskbar keep the face reachable by projecting
        // only the grip onto the nearest work area, never the entire window.
        private static Point Across(Rectangle[] areas,Point point,Size size)
        {
            if(areas.Length==0)return point;
            Rectangle desktop=areas[0];
            for(int i=1;i<areas.Length;i++)desktop=Rectangle.Union(desktop,areas[i]);
            Point pos=Within(desktop,point,size);
            Point face=new Point(pos.X+size.Width/2,pos.Y+size.Height*42/100);
            Point nearest=pos;
            long best=long.MaxValue;
            foreach(Rectangle a in areas)
            {
                if(a.Contains(face))return pos;
                int dx=Math.Max(a.Left,Math.Min(a.Right-1,face.X))-face.X;
                int dy=Math.Max(a.Top,Math.Min(a.Bottom-1,face.Y))-face.Y;
                long d=(long)dx*dx+(long)dy*dy;
                if(d<best){best=d;nearest=new Point(pos.X+dx,pos.Y+dy);}
            }
            return nearest;
        }
        private static Point Within(Rectangle area, Point point, Size size)
        {
            return new Point(Math.Max(area.Left, Math.Min(area.Right-size.Width,point.X)),
                             Math.Max(area.Top, Math.Min(area.Bottom-size.Height,point.Y)));
        }
        private static Size PetSize(int percent)
        {
            return new Size(Sprites.Width*percent/100,Sprites.Height*percent/100);
        }
        private void SetScale(int percent)
        {
            if (percent == scalePercent || peek!=null) return;
            Rectangle area=Screen.FromRectangle(Bounds).WorkingArea;
            Point feet=zoomFeet ?? new Point(Left+Width/2,Bottom);
            if(!area.Contains(feet.X,feet.Y-1))feet=new Point(Left+Width/2,Bottom);
            zoomFeet=feet;
            Size next=PetSize(percent);
            Point nextAt=Within(area,new Point(feet.X-next.Width/2,feet.Y-next.Height),next);
            Surface resized=new Surface(next);
            scalePercent = percent;
            Bounds=new Rectangle(nextAt,next);
            surface.Dispose();
            surface=resized;
            previousFrame = -1;
            if(portal!=null)DrawPortal(clock.ElapsedMilliseconds);
            else Render();
        }
        private string T(string original) { return MenuLanguage.Get(state.Language, original); }
        private string StatusLabel()
        {
            if (blocked) return T("桌宠已关闭") + " · " + T("请在写作室重新开启");
            if (hidden) return T("桌宠在屏幕边缘") + " · " + T("点击头像恢复");
            if (!state.Online) return T("写作室未启动") + " · " + T("自动重连中");
            string name = state.Actor == "Local" ? T("本地助手") : state.Actor;
            string activity = state.Motion == "write" ? "正在写字" : state.Motion == "read" ? "正在读稿" :
                state.State == "paused" ? "任务已暂停" : state.State == "waiting" ? "等待审阅" :
                state.State == "failed" ? "任务需要处理" : "休息中";
            return name + " · " + T(activity);
        }
        private ToolStripMenuItem Add(string title, Action action, bool selected)
        {
            ToolStripMenuItem item = new ToolStripMenuItem(title) { Checked = selected };
            if (action == null) item.Enabled = false;
            else item.Click += delegate { action(); };
            menu.Register(item);
            return item;
        }
        private void RebuildMenu()
        {
            menu.ResetCommands();
            Add("玩一会儿", delegate { OpenPlay(false); }, false);
            Add("灵感签", delegate { OpenPlay(true); }, false);
            Add("返回写作室", delegate {
                try { Process.Start(new ProcessStartInfo(Website) { UseShellExecute = true }); }
                catch { MessageBox.Show(T("请在浏览器打开") + " " + Website, T("写作室")); }
            }, false).Enabled = state.Online;
            Add("跟随写作进度", delegate { StopPreview(); PauseMotion(false); Render(); },
                !paused && clock.ElapsedMilliseconds >= until);
            Add("变出书桌", delegate { StartDemo(1, 0); Render(); }, rounds > 0).Enabled = !state.Busy;
            string[] ids = { "pet", "snack", "cheer", "rest", "write", "read" };
            string[] titles = { "打招呼", "吃点心", "庆祝一下", "打个盹", "看写字动作", "看读稿动作" };
            for (int i = 0; i < ids.Length; i++)
            {
                string id = ids[i];
                if (sprites.Available(state.Actor, id))
                    Add(titles[i], delegate { Preview(id); }, manual == id && clock.ElapsedMilliseconds < until)
                        .Enabled = !state.Busy || !AtDesk(id);
            }
            ToolStripMenuItem size = Add("大小", delegate { }, false);
            foreach (int step in new int[] { 65, 80, 100, 125, 150, 175 })
            {
                int value = step;
                ToolStripMenuItem option = new ToolStripMenuItem(step + "%") { Checked = scalePercent == step };
                option.Click += delegate { SetScale(value); };
                size.DropDownItems.Add(option);
            }
            Add("总在最前", delegate { TopMost = !TopMost; if(games!=null&&!games.IsDisposed)games.TopMost=TopMost; previousFrame = -1; }, TopMost);
            Add("锁定位置", delegate { fixedSpot = !fixedSpot; }, fixedSpot);
            Add("移回屏幕右下角", SnapToCorner, false);
            Add(paused ? "继续动作" : "暂停动作", delegate {
                PauseMotion(!paused);
            }, false);
            bool edge=hidden || peek!=null;
            Add(edge ? "显示桌宠" : "隐藏桌宠", delegate { SetHidden(!edge); }, false);
            Add("退出桌宠", BeginExit, false);
            menu.Arrange(state, StatusLabel(), edge, paused);
        }
        private void SetHidden(bool value)
        {
            if (quitting || blocked) return;
            hidden = value;
            if(value)ClosePlay();
            tray.Text = StatusLabel();
            if(portal!=null || curtained)return;
            long now=clock.ElapsedMilliseconds;
            if(peek!=null)
            {
                if(peek.ToEdge!=value)
                {
                    peek.Direct(value,now);
                    timer.Interval=15;
                }
                return;
            }
            if(!value)return;
            moving=captured=false;
            if(Capture)Capture=false;
            StopPreview();
            peek=new Peek(framesRoot,state.Actor,Bounds,Screen.FromRectangle(Bounds).WorkingArea,now,motion.Standing);
            timer.Interval=15;
            DrawPeek(now);
        }
        private void DrawPeek(long now)
        {
            if(peek==null || blocked)return;
            surface.Paint(peek.Step(now,motion,paused));
            surface.Present(Handle,peek.Location);
            if(peek.Docked)
            {
                timer.Interval=paused?250:90;
                return;
            }
            if(!peek.Returned)return;
            string actor=peek.Actor;
            peek.Dispose();peek=null;
            previousFrame=-1;
            clip=actor+"/idle";
            idleLoop=-1;
            sprites.Select(actor,"idle",true);
            start=paused?frozenAt:clock.ElapsedMilliseconds;
            timer.Interval=15;
            napDue=clock.ElapsedMilliseconds+random.Next(65000,120000);
            if(quitting)StartFarewell();
            else Render();
        }
        private void SetBlocked(bool value)
        {
            blocked=value;
            if(value)ClosePlay();
            if(menu.Visible)menu.Close();
            previousFrame=-1;
            // Disabling during a peek must not pop the character back into
            // the room. Keep the original position and manual visibility.
            curtained=value;
            if(blocked)
            {
                moving=captured=false;
                if(Capture)Capture=false;
                StopPreview();
                surface.Paint(null);
                surface.Present(Handle,Location);
                timer.Interval=250;
                if(!hiddenCheck)Hide();
            }
            else
            {
                timer.Interval=15;
                if(peek!=null)DrawPeek(clock.ElapsedMilliseconds);
                else Render();
                if(!hiddenCheck && !Visible)Show();
            }
        }
        private void BeginExit()
        {
            if (quitting) return;
            quitting=true;
            ClosePlay();
            if (menu.Visible) menu.Close();
            if(peek!=null && !blocked)
            {
                hidden=false;
                timer.Interval=15;
                peek.Direct(false,clock.ElapsedMilliseconds);
                return;
            }
            StartFarewell();
            if (curtained && portal==null && !hiddenCheck) Close();
        }
        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            // System shutdown is never delayed. User closes get a single
            // farewell, including when the tray and close button race.
            if(e.CloseReason==CloseReason.UserClosing && (!curtained || portal!=null) && (clip.Length!=0 || peek!=null))
            {
                e.Cancel=true;
                BeginExit();
            }
            base.OnFormClosing(e);
        }
        private void StartFarewell()
        {
            if(!quitting || portal!=null || curtained)return;
            moving=captured=false;
            if(Capture)Capture=false;
            StopPreview();
            if(clip.Length==0) {curtained=true;return;}
            long now=clock.ElapsedMilliseconds;
            portal=new Portal(framesRoot,clip.Split('/')[0],true,now,motion.Standing);
            if(!hiddenCheck && Visible)portal.TakeSheet(surface,Handle,Location,ClientSize);
            timer.Interval=15;
            DrawPortal(now);
        }
        private void DrawPortal(long now)
        {
            if(portal==null)return;
            surface.Paint(portal.Step(now,motion));
            surface.Present(Handle,Location);
            if(!portal.Done)return;
            curtained=true;
            portal.Dispose();
            portal=null;
            if(!hiddenCheck)Close();
        }
        private void PauseMotion(bool freeze)
        {
            if (paused == freeze) return;
            long now = clock.ElapsedMilliseconds;
            paused = freeze;
            if (freeze) { frozenAt = now; pats=0; lastPat=-10000; }
            else
            {
                long delay = now - frozenAt;
                start += delay;
                if (until > 0 && until != long.MaxValue) until += delay;
                motion.Resume(delay);
                previousFrame = -1;
            }
        }
        private void StopPreview()
        {
            rounds = 0;
            manual = "";
            until = 0;
        }
        private void StartDemo(int count, int delay)
        {
            if (portal!=null || peek!=null || quitting || blocked || hidden || state.Busy) return;
            PauseMotion(false);
            rounds = count;
            manual = "idle";
            until = clock.ElapsedMilliseconds + delay;
            napDue = until + 65000;
        }
        private void AdvancePreview(long now)
        {
            if (now < until || rounds == 0) return;
            if (manual == "idle") manual = "write";
            else if (manual == "write") manual = "cheer";
            else
            {
                if (--rounds == 0) { StopPreview(); return; }
                manual = "idle";
                until = now + 950;
                return;
            }
            until = long.MaxValue;
        }
        private void Preview(string name)
        {
            if (portal!=null || peek!=null || quitting || blocked || hidden || (state.Busy && AtDesk(name))) return;
            PauseMotion(false);
            rounds = 0;
            manual = name;
            until = long.MaxValue;
            if (clip == state.Actor + "/" + name)
            {
                start = clock.ElapsedMilliseconds;
                previousFrame = -1;
            }
            Render();
        }
        protected override void OnMouseDown(MouseEventArgs e)
        {
            base.OnMouseDown(e);
            if(peek!=null)
            {
                if(e.Button==MouseButtons.Left)SetHidden(false);
                return;
            }
            if (e.Button == MouseButtons.Left && portal==null && !quitting)
            {
                anchor = PhysicalCursor();
                origin = Location;
                captured = Capture = true;
            }
        }
        protected override void OnMouseMove(MouseEventArgs e)
        {
            base.OnMouseMove(e);
            if (!captured || fixedSpot) return;
            Point now = PhysicalCursor();
            int x = now.X - anchor.X, y = now.Y - anchor.Y;
            if (!moving && Math.Abs(x) + Math.Abs(y) < 5) return;
            if (!moving) BeginDrag(anchor.X);
            Location = Confine(new Point(origin.X + x, origin.Y + y));
            DragFeedback(now.X);
        }
        private void BeginDrag(int x)
        {
            zoomFeet=null;
            moving = true;
            lastX = x;
            motion.Grab(clock.ElapsedMilliseconds);
            if (!paused) Render();
        }
        private void DragFeedback(int x)
        {
            motion.Swing(x-lastX, clock.ElapsedMilliseconds);
            lastX = x;
        }
        private void EndDrag()
        {
            moving = false;
            motion.Land(clock.ElapsedMilliseconds);
            if (!paused) Preview("pet");
        }
        protected override void OnMouseCaptureChanged(EventArgs e)
        {
            base.OnMouseCaptureChanged(e);
            if (!Capture)
            {
                if (moving) EndDrag();
                captured = false;
            }
        }
        protected override void OnMouseUp(MouseEventArgs e)
        {
            base.OnMouseUp(e);
            if (e.Button == MouseButtons.Right) { if(!quitting)menu.Show(Cursor.Position); return; }
            if (e.Button != MouseButtons.Left || !captured) return;
            bool wasMoving = moving;
            captured = moving = Capture = false;
            if (!wasMoving) Pat();
            else EndDrag();
        }
        private void Accept(Status next)
        {
            polling = false;
            if (quitting) return;
            Status before = state;
            state = next;
            if (!state.Online) {
                state.Disabled = blocked; state.Language = before.Language;
                // A failed status poll does not constitute a host change.
                if(games!=null&&!games.IsDisposed)state.Actor=before.Actor;
            }
            if (state.Actor!=before.Actor) {
                ClosePlay();
                glitter=lastPat=-10000;pats=0;
                if(menu.Visible)menu.Close();
            }
            if (before.Language != state.Language)
            {
                Text = T("写作室桌宠");
                if(games!=null&&!games.IsDisposed)games.SetLanguage(state.Language);
                if (menu.Visible) menu.DisplayLanguage(state, StatusLabel(), hidden || peek!=null, paused);
            }
            if(peek!=null && !hiddenCheck)
            {
                Rectangle area=Screen.FromRectangle(new Rectangle(peek.Home,ClientSize)).WorkingArea;
                if(peek.Area!=area)
                {
                    peek.Anchor(new Rectangle(Within(area,peek.Home,ClientSize),ClientSize),area);
                    zoomFeet=null;
                    if(!blocked && !state.Disabled)DrawPeek(clock.ElapsedMilliseconds);
                }
            }
            if(peek!=null && state.Online && peek.Actor!=state.Actor)
            {
                peek.SetActor(state.Actor);
                if(!blocked && !state.Disabled)DrawPeek(clock.ElapsedMilliseconds);
            }
            if (state.Disabled != blocked)
            {
                SetBlocked(state.Disabled);
            }
            long now = clock.ElapsedMilliseconds;
            pollDue = now + (!state.Online ? 4000 : state.Busy ? 1050 : 1950);
            if (state.Actor != before.Actor || (state.Busy && !before.Busy))
            {
                StopPreview();
                napDue = now + random.Next(65000, 120000);
            }
            if (demoRequested && state.Online)
            {
                demoRequested = false;
                StartDemo(3, 1000);
            }
            if (!paused && state.Celebrate(before)) Preview("cheer");
            tray.Text = StatusLabel();
            Render();
            if(parkOnStart)
            {
                parkOnStart=false;
                if(!blocked && !captured && !menu.Visible)SetHidden(true);
            }
        }
        // A drag begun in the browser has pointer capture there. Follow the
        // live cursor only for this handoff, without moving or clicking it.
        private void ReceiveDrag(long now, Point cursor, bool pressed)
        {
            if(blocked||quitting)return;
            if(peek!=null){peek.Dispose();peek=null;}
            hidden=false;zoomFeet=null;previousFrame=-1;
            StopPreview();timer.Interval=15;
            Location=Confine(new Point(cursor.X-Width/2,cursor.Y-Height*42/100));
            followPointer=pressed;followUntil=now+45000;
            if(pressed)BeginDrag(cursor.X);
            Render();
        }
        private void FollowDrag(long now,Point cursor,bool pressed)
        {
            if(!followPointer)return;
            if(blocked||hidden||now>=followUntil||!pressed)
            {
                followPointer=false;
                EndDrag();
                return;
            }
            Location=Confine(new Point(cursor.X-Width/2,cursor.Y-Height*42/100));
            DragFeedback(cursor.X);
        }
        private void Tick(object sender, EventArgs e)
        {
            if(HandleAuxiliary(clock.ElapsedMilliseconds))return;
            long now = clock.ElapsedMilliseconds;
            if (quitting) { if(peek!=null)DrawPeek(now);else DrawPortal(now); return; }
            if(recall!=null && recall.WaitOne(0)){ BeginExit();return; }
            if(transfer!=null && transfer.WaitOne(0))
                ReceiveDrag(now,PhysicalCursor(),PrimaryHeld());
            else if(followPointer)FollowDrag(now,PhysicalCursor(),PrimaryHeld());
            if (replay != null && replay.WaitOne(0))
            {
                if (state.Online) StartDemo(3, 1000);
                else demoRequested = true;
            }
            if (!polling && now >= pollDue)
            {
                polling = true;
                ThreadPool.QueueUserWorkItem(delegate {
                    Status next = studio.Poll();
                    try
                    {
                        if (!IsDisposed && IsHandleCreated)
                            BeginInvoke((Action)delegate { Accept(next); });
                    }
                    catch (InvalidOperationException) { }
                });
            }
            if (portal!=null) { DrawPortal(now); return; }
            if (peek!=null)
            {
                if(!blocked && (!paused || !peek.Docked))DrawPeek(now);
                return;
            }
            if (blocked || hidden) return;
            if (now >= napDue)
            {
                if (Resting(now) && clip==state.Actor+"/idle" && variation=="idle" &&
                    now-start>=16500 && !captured && !menu.Visible) {
                    // Occasional longer breaks are independent of the small idle gestures.
                    int choice=(quietBreak+++(state.Actor=="Claude"?1:state.Actor=="Gemini"?2:0))%3;
                    string gesture=choice==0?"rest":choice==1?"snack":"pet";
                    napDue=now+random.Next(65000,120000);
                    if(sprites.Available(state.Actor,gesture))Preview(gesture);
                }else napDue=now+random.Next(10000,17000);
            }
            if (pollDue != 0) Render();
        }
        private bool Resting(long now)
        {
            return portrait==null && !state.Busy && !paused && !moving && !hidden && !blocked &&
                !quitting && until<=now && rounds==0 && (games==null||games.IsDisposed||!games.Visible);
        }
        // Same gait and phase across the three standing takes. Select a take only
        // on a new three-second boundary; never restart the animation clock here.
        private void VaryIdle(long now)
        {
            long cycle=Math.Max(0,now-start)/3000;
            if(cycle==idleLoop)return;
            idleLoop=cycle;
            string pose="idle";
            if(cycle>0 && Resting(now) && !captured && state.Actor!="Local"){
                int beat=(int)(cycle%17);
                bool curious=beat==2 || beat==11, content=beat==6 || beat==14;
                if(state.Actor=="Claude"){bool tmp=curious;curious=content;content=tmp;}
                if(curious)pose="wonder";
                if(content)pose="savor";
            }
            if(pose!=variation){
                sprites.Select(state.Actor,pose,true);
                if(sprites.Count!=36){pose="idle";sprites.Select(state.Actor,pose,true);}
                variation=pose;
            }
        }
        private static bool AtDesk(string action) { return action == "write" || action == "read"; }
        internal static long ReverseAt(long elapsed,int frames,int rate)
        {
            // The last frame is at (count-1)/fps. Including the final hold
            // would skip one frame whenever the desk changed direction.
            return Math.Max(0,(long)Math.Round((frames-1)*1000.0/rate)-elapsed);
        }
        private void Render()
        {
            RenderAt(paused ? frozenAt : clock.ElapsedMilliseconds);
        }
        private void RenderAt(long now)
        {
            // On cold browser handoff the first pointer tick precedes Poll().
            // Keep the surface clear until the deployment identity is known.
            if (pollDue==0 || portal!=null || peek!=null || quitting || blocked || hidden) return;
            string prefix = state.Actor + "/";
            if (paused && clip.StartsWith(prefix, StringComparison.Ordinal) && previousFrame >= 0) return;
            if (!paused) AdvancePreview(now);
            string target = moving && !paused ? "drag" : now < until ? manual : state.Motion;
            string action = target;
            bool needDesk = AtDesk(target);
            bool hadDesk = clip == prefix + "write" || clip == prefix + "read";
            if (clip == prefix + "summon" && target != "drag")
            {
                // Reverse a partial entrance/exit at its current frame if a job changes.
                long duration = sprites.Count * 1000L / Sprites.Rate("summon");
                if (reverse == needDesk)
                {
                    start = now - ReverseAt(now-start, sprites.Count, Sprites.Rate("summon"));
                    reverse = !needDesk;
                }
                if (now - start < duration) action = "summon";
            }
            else if (needDesk != hadDesk && target != "drag" && sprites.Available(state.Actor, "summon"))
            {
                // A sleeping or snacking pet stands up first. Do not run the
                // first half of the summon underneath a second sitting motion.
                if (needDesk && clip.StartsWith(prefix,StringComparison.Ordinal) && !motion.Standing)
                    action = "idle";
                else
                {
                    action = "summon";
                    reverse = !needDesk;
                }
            }
            string next = prefix + action;
            if (clip != next)
            {
                sprites.Select(state.Actor, action, true);
                variation="idle";idleLoop=-1;
                clip = next;
                start = now = paused ? frozenAt : clock.ElapsedMilliseconds;
                previousFrame = -1;
                if (sprites.Count == 0) tray.Text = T("缺少桌宠素材，请检查 frames 文件夹");
            }
            if(action=="idle")VaryIdle(now);
            int fps = Sprites.Rate(action);
            // Preview timing starts after the transition, never during it.
            if (until == long.MaxValue && action == manual)
                until = now + (rounds > 0 && action == "write" ? 4000 : Math.Max(500, (sprites.Count * 1000 + fps - 1) / fps));
            double position = Math.Max(0,now-start)*fps/1000.0;
            int frame = sprites.Count == 0 ? 0 : (int)(position % sprites.Count);
            int following = sprites.Count == 0 ? 0 : (frame+1)%sprites.Count;
            if (action == "summon" && sprites.Count > 0)
            {
                following = Math.Min(sprites.Count-1,frame+1);
                if (reverse) { frame = sprites.Count-1-frame; following = sprites.Count-1-following; }
            }
            if (previousFrame >= 0 && (paused || now-renderedAt < 12)) return;
            renderedAt = now;
            double fraction = position-Math.Floor(position);
            double desk = action == "summon" && sprites.Count>1 ?
                (frame + (following-frame)*fraction)/(sprites.Count-1.0) : 0;
            Bitmap pose = motion.Render(clip, sprites[frame], sprites[following], fraction, now, moving, desk, frame, following);
            surface.Paint(pose, motion.Angle, motion.Offset);
            if(!moving&&!paused&&now-glitter<1650)surface.Sprinkle(state.Actor,(now-glitter)/1000.0,specialPat,
                playbook!=null&&playbook.Total(state.Actor)>=3);
            surface.Present(Handle, Location);
            previousFrame = frame;
        }
    }
}
