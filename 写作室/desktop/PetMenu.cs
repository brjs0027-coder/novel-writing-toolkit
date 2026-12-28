using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Windows.Forms;
using System.Runtime.InteropServices;

namespace DeskWriter
{
    // These labels are for the rendered card and tray only. Command.Text
    // remains the language-independent lookup key for callbacks and hotkeys.
    internal static class MenuLanguage
    {
        private static readonly Dictionary<string,string[]> Labels = new Dictionary<string,string[]>
        {
            { "写作室桌宠", new[]{"Writing Room Pet","執筆室のマスコット"} },
            { "正在连接", new[]{"Connecting","接続中"} },
            { "本地助手", new[]{"Local pet","ローカル助手"} },
            { "写作室", new[]{"Studio","執筆室"} },
            { "变出书桌", new[]{"Show desk","机を出す"} },
            { "玩一会儿", new[]{"Play a game","ミニゲーム"} },
            { "灵感签", new[]{"Story spark","ひらめき"} },
            { "白龙拾晶", new[]{"Crystal catch","白竜の宝石拾い"} },
            { "大小姐的茶会", new[]{"Tea party","お嬢様のお茶会"} },
            { "猫爪追星", new[]{"Star paws","星を追う肉球"} },
            { "抽一张", new[]{"Draw a card","一枚引く"} },
            { "打招呼", new[]{"Wave","あいさつ"} },
            { "吃点心", new[]{"Snack","おやつ"} },
            { "庆祝", new[]{"Cheer","お祝い"} },
            { "打个盹", new[]{"Nap","昼寝"} },
            { "写字", new[]{"Write","執筆"} },
            { "读稿", new[]{"Read","校閲"} },
            { "跟随写作进度", new[]{"Follow progress","執筆に連動"} },
            { "继续动作", new[]{"Resume","再開"} },
            { "暂停动作", new[]{"Pause","一時停止"} },
            { "桌宠大小", new[]{"Pet size","サイズ"} },
            { "置顶", new[]{"On top","最前面"} },
            { "锁定", new[]{"Lock","固定"} },
            { "移回屏幕右下角", new[]{"Move to bottom right","画面の右下に戻す"} },
            { "显示桌宠", new[]{"Show pet","再表示"} },
            { "隐藏桌宠", new[]{"Hide pet","隠す"} },
            { "退出桌宠", new[]{"Quit pet","終了"} },
            { "桌宠已关闭", new[]{"Pet disabled","マスコットはオフ"} },
            { "请在写作室重新开启", new[]{"Enable in Studio","執筆室でオンに"} },
            { "桌宠在屏幕边缘", new[]{"At screen edge","画面の端に待機中"} },
            { "点击头像恢复", new[]{"Click face to return","顔を押すと戻ります"} },
            { "写作室未启动", new[]{"Studio offline","執筆室はオフライン"} },
            { "自动重连中", new[]{"Reconnecting","再接続中"} },
            { "等待写作室连接", new[]{"Waiting for Studio","執筆室に接続中"} },
            { "动作已暂停", new[]{"Animation paused","動きを一時停止中"} },
            { "正在写字", new[]{"Writing","執筆中"} },
            { "正在读稿", new[]{"Reading","校閲中"} },
            { "任务已暂停", new[]{"Task paused","タスク停止中"} },
            { "等待审阅", new[]{"Awaiting review","確認待ち"} },
            { "任务需要处理", new[]{"Needs attention","要確認"} },
            { "休息中", new[]{"Resting","休憩中"} },
            { "请在浏览器打开", new[]{"Open this address in your browser","ブラウザーで開いてください"} },
            { "缺少桌宠素材，请检查 frames 文件夹", new[]{"Pet artwork missing. Check the frames folder.","素材がありません。frames フォルダーを確認してください。"} }
        };
        internal static string Get(string language, string original)
        {
            string[] labels;
            if ((language != "en" && language != "ja") || !Labels.TryGetValue(original, out labels))
                return original;
            return labels[language == "ja" ? 1 : 0];
        }
    }

    // The tray and the floating character share a keyboard-accessible popup.
    internal sealed class PetMenu : ContextMenuStrip
    {
        private sealed class Tile
        {
            internal Rectangle Box;
            internal string Id, Label, Glyph;
            internal ToolStripMenuItem Command;
            internal Tile(Rectangle box, string id, string label, string glyph, ToolStripMenuItem command)
            { Box = box; Id = id; Label = label; Glyph = glyph; Command = command; }
        }

        private readonly List<Tile> cells = new List<Tile>();
        private readonly Font normal = new Font("Microsoft YaHei UI", 13f, GraphicsUnit.Pixel);
        private readonly Font bold = new Font("Microsoft YaHei UI", 13f, FontStyle.Bold, GraphicsUnit.Pixel);
        private readonly Font title = new Font("Microsoft YaHei UI", 15f, FontStyle.Bold, GraphicsUnit.Pixel);
        private readonly Font mini = new Font("Microsoft YaHei UI", 11f, GraphicsUnit.Pixel);
        private readonly string folder;
        private readonly List<ToolStripMenuItem> commands = new List<ToolStripMenuItem>();
        private Bitmap avatar;
        private string actor, caption, status, language = "zh";
        private string T(string text) { return MenuLanguage.Get(language, text); }
        private bool online, compact;
        private int hot = -1, held = -1;
        private readonly Color ink = Hex(0x543F44), muted = Hex(0x927876), rose = Hex(0xB95F70), cream = Hex(0xFFFCF6);
        private readonly Color line = Hex(0xF3DED5), mint = Hex(0x518873);
        private const int Wide = 308, Tall = 484;
        private static Color Hex(int rgb) { return Color.FromArgb(unchecked((int)0xff000000) | rgb); }

        internal PetMenu(string folder)
        {
            this.folder = folder;
            BackColor = cream;
            Padding = Margin = Padding.Empty;
            AutoSize = false;
            ShowCheckMargin = ShowImageMargin = false;
            DoubleBuffered = true;
            // One invisible layout slot keeps the native popup and its standard
            // outside-click handling. All interaction is drawn and hit-tested here.
            Items.Add(new ToolStripLabel { AutoSize = false, Size = new Size(1, 1), Margin = Padding.Empty });
            SetCardSize(Tall);
        }
        // The companion uses explicit pixel sizes while the menu follows
        // the screen under the pointer. Do not scale either bitmap twice.
        [DllImport("user32.dll")]
        private static extern IntPtr MonitorFromPoint(Point p,uint flags);
        [DllImport("shcore.dll")]
        private static extern int GetDpiForMonitor(IntPtr monitor,int kind,out uint x,out uint y);
        private float factor=1;
        private int cardHeight = Tall;
        private static float MenuScale(Point point, int height)
        {
            uint x=96,y;
            try {
                if(GetDpiForMonitor(MonitorFromPoint(point,2),0,out x,out y)!=0)x=96;
            } catch (DllNotFoundException) { x=96; }
              catch (EntryPointNotFoundException) { x=96; }
            Rectangle area = Screen.FromPoint(point).WorkingArea;
            float available = Math.Min((area.Height-16f)/height,(area.Width-16f)/Wide);
            return Math.Min(Math.Max(1.25f,x/96f),Math.Max(.25f,available));
        }
        private int Physical(int n) { return (int)Math.Round(n*factor); }
        private void SetCardSize(int height)
        {
            cardHeight=height;
            factor=MenuScale(Cursor.Position,height);
            Size = new Size(Physical(Wide),Physical(height));
            // WinForms can further limit a popup on a small work area.
            // Keep drawing and input in the same transform if it does.
            if (Width < Physical(Wide) || Height < Physical(height))
                factor=Math.Min(Width/(float)Wide,Height/(float)height);
            using (GraphicsPath path = Outline(new Rectangle(0, 0, Width, Height), Physical(19)))
            {
                Region old = Region;
                Region = new Region(path);
                if (old != null) old.Dispose();
            }
        }
        internal void ResetCommands()
        {
            foreach (ToolStripMenuItem command in commands) command.Dispose();
            commands.Clear();
            cells.Clear();
            hot = held = -1;
        }
        internal void Register(ToolStripMenuItem item) { commands.Add(item); }
        internal ToolStripMenuItem FindCommand(string name)
        {
            return commands.Find(delegate(ToolStripMenuItem c) { return c.Text == name; });
        }
        internal void DisplayLanguage(Status state, string detail, bool hidden, bool paused)
        {
            language = state.Language;
            caption = actor == "Local" ? T("本地助手") : actor;
            online = state.Online;
            status = state.Disabled ? T("请在写作室重新开启") : hidden ? T("点击头像恢复") :
                !online ? T("等待写作室连接") : paused ? T("动作已暂停") :
                detail.Substring(detail.LastIndexOf('·') + 1).Trim();
            Invalidate();
        }
        internal void Arrange(Status state, string detail, bool hidden, bool paused)
        {
            if (actor != state.Actor)
            {
                actor = state.Actor;
                if (avatar != null) avatar.Dispose();
                avatar = null;
                try
                {
                    using (MemoryStream bytes = new MemoryStream(File.ReadAllBytes(Path.Combine(folder, Studio.Actor(actor), "idle", "000.png")),false))
                    using (Bitmap src = new Bitmap(bytes))
                    {
                        const int s = Sprites.Scale;
                        if(actor=="GPT")Sprites.BalanceDragon(src);
                        // The local kitten sits lower than the standing characters.
                        Rectangle portrait=actor=="Local" ? new Rectangle(30*s,64*s,196*s,196*s)
                            : new Rectangle(49*s,23*s,158*s,158*s);
                        avatar=src.Clone(portrait,System.Drawing.Imaging.PixelFormat.Format32bppPArgb);
                    }
                }
                catch (Exception) { /* Missing artwork still leaves the menu usable. */ }
            }
            DisplayLanguage(state, detail, hidden, paused);
            compact = hidden || state.Disabled;
            SetCardSize(compact ? 132 : Tall);
            Add("room", 198, 23, 92, 32, "返回写作室", "写作室", "room");
            if (!compact)
            {
                Add("feature", 16, 74, 143, 49, "玩一会儿", "玩一会儿", "game");
                Add("feature", 165, 74, 127, 49, "灵感签", "灵感签", "ticket");
                Add("hero", 16, 130, 276, 34, "变出书桌", "变出书桌", "desk");
                string[] names = { "打招呼", "吃点心", "庆祝一下", "打个盹", "看写字动作", "看读稿动作" };
                string[] text = { "打招呼", "吃点心", "庆祝", "打个盹", "写字", "读稿" };
                string[] glyphs = { "heart", "cake", "star", "moon", "pen", "book" };
                for (int n = 0; n < names.Length; n++)
                    Add("small", 16 + n % 3 * 94, 170 + n / 3 * 42, 88, 36, names[n], text[n], glyphs[n]);
                Add("row", 16, 262, 142, 34, "跟随写作进度", "跟随写作进度", "sync");
                Add("row", 162, 262, 130, 34, paused ? "继续动作" : "暂停动作", paused ? "继续动作" : "暂停动作", paused ? "play" : "pause");
                ToolStripMenuItem resize = FindCommand("大小");
                for (int n = 0; n < resize.DropDownItems.Count; n++)
                {
                    ToolStripMenuItem option = (ToolStripMenuItem)resize.DropDownItems[n];
                    cells.Add(new Tile(new Rectangle(16+n*46,330,46,30), "percent", option.Text, "", option));
                }
                Add("toggle", 16, 371, 135, 32, "总在最前", "置顶", "pin");
                Add("toggle", 157, 371, 135, 32, "锁定位置", "锁定", "lock");
                Add("return", 16, 404, 276, 30, "移回屏幕右下角", "移回屏幕右下角", "corner");
            }
            int bottom = cardHeight - 41;
            if (!state.Disabled)
                Add("hide", 16, bottom, 142, 32, hidden ? "显示桌宠" : "隐藏桌宠", hidden ? "显示桌宠" : "隐藏桌宠", "eye");
            Add("exit", 162, bottom, 130, 32, "退出桌宠", "退出桌宠", "exit");
            Invalidate();
        }
        private void Add(string kind, int x, int y, int w, int h, string name, string text, string glyph)
        {
            ToolStripMenuItem cmd = FindCommand(name);
            if (cmd != null) cells.Add(new Tile(new Rectangle(x,y,w,h), kind, text, glyph, cmd));
        }
        private static GraphicsPath Outline(Rectangle rect, int radius)
        {
            GraphicsPath path = new GraphicsPath();
            int d = radius * 2;
            path.AddArc(rect.X, rect.Y, d, d, 180, 90);
            path.AddArc(rect.Right-d, rect.Y, d, d, 270, 90);
            path.AddArc(rect.Right-d, rect.Bottom-d, d, d, 0, 90);
            path.AddArc(rect.X, rect.Bottom-d, d, d, 90, 90);
            path.CloseFigure();
            return path;
        }
        private static void Fill(Graphics g, Color color, Rectangle box, int radius)
        {
            using (GraphicsPath path = Outline(box, radius))
            using (Brush b = new SolidBrush(color)) g.FillPath(b, path);
        }
        private static void Dot(Graphics g, Color color, int x, int y, int size)
        {
            using (Brush b = new SolidBrush(color)) g.FillEllipse(b, x,y,size,size);
        }
        private static void TextAt(Graphics g, string text, Rectangle box, Font font, Color color, bool middle)
        {
            using (StringFormat fmt = new StringFormat(StringFormat.GenericTypographic))
            using (SolidBrush brush = new SolidBrush(color))
            {
                fmt.Alignment = middle ? StringAlignment.Center : StringAlignment.Near;
                fmt.LineAlignment = StringAlignment.Center;
                fmt.FormatFlags = StringFormatFlags.NoWrap;
                fmt.Trimming = StringTrimming.EllipsisCharacter;
                g.DrawString(text,font,brush,box,fmt);
            }
        }
        private static void Icon(Graphics g, string key, Color c, int x, int y)
        {
            GraphicsState save = g.Save();
            g.TranslateTransform(x, y);
            using (Pen p = new Pen(c, 1.65f) { StartCap = LineCap.Round, EndCap = LineCap.Round, LineJoin = LineJoin.Round })
            {
                switch (key)
                {
                    case "room":
                        g.DrawLines(p,new Point[]{new Point(1,8),new Point(8,2),new Point(15,8)});
                        g.DrawLines(p,new Point[]{new Point(3,7),new Point(3,14),new Point(13,14),new Point(13,7)});
                        g.DrawLine(p,8,11,8,14); break;
                    case "heart":
                        g.DrawBezier(p,8,14,-7,4,5,-1,8,5); g.DrawBezier(p,8,5,11,-1,23,4,8,14); break;
                    case "cake":
                        g.DrawEllipse(p,5,1,4,4); g.DrawRectangle(p,2,6,12,8); g.DrawLine(p,2,10,14,10); break;
                    case "star":
                        g.DrawPolygon(p,new Point[]{new Point(8,1),new Point(10,6),new Point(15,8),new Point(10,10),new Point(8,15),new Point(6,10),new Point(1,8),new Point(6,6)}); break;
                    case "moon":
                        g.DrawBezier(p,6,2,-3,6,4,20,14,11); g.DrawBezier(p,14,11,9,12,4,7,6,2);
                        Dot(g,c,11,2,3); break;
                    case "pen":
                        g.DrawPolygon(p,new Point[]{new Point(2,14),new Point(3,10),new Point(11,2),new Point(14,5),new Point(6,13)});
                        g.DrawLine(p,9,4,12,7); break;
                    case "book":
                        g.DrawLines(p,new Point[]{new Point(1,3),new Point(8,5),new Point(15,3),new Point(15,13),new Point(8,15),new Point(1,13),new Point(1,3)});
                        g.DrawLine(p,8,5,8,14); break;
                    case "sync":
                        g.DrawArc(p,2,2,12,12,140,175); g.DrawLine(p,13,1,13,5); g.DrawLine(p,13,5,9,5);
                        g.DrawArc(p,2,2,12,12,-40,175); g.DrawLine(p,3,15,3,11); g.DrawLine(p,3,11,7,11); break;
                    case "pause": p.Width=3;g.DrawLine(p,5,3,5,13);g.DrawLine(p,11,3,11,13);break;
                    case "play": g.DrawPolygon(p,new Point[]{new Point(4,2),new Point(14,8),new Point(4,14)});break;
                    case "pin": g.DrawLines(p,new Point[]{new Point(2,14),new Point(7,9),new Point(4,6),new Point(8,6),new Point(12,2),new Point(14,4),new Point(10,8),new Point(10,12),new Point(7,9)});break;
                    case "lock":
                        g.DrawRectangle(p,3,7,10,7); g.DrawArc(p,5,1,6,10,180,180); g.DrawLine(p,8,10,8,11);break;
                    case "corner": g.DrawRectangle(p,1,2,14,11);g.DrawLine(p,8,7,12,11);g.DrawLine(p,8,11,12,11);g.DrawLine(p,12,7,12,11);break;
                    case "eye": g.DrawBezier(p,1,8,5,1,11,1,15,8);g.DrawBezier(p,1,8,5,15,11,15,15,8);g.DrawEllipse(p,6,6,4,4);break;
                    case "exit": g.DrawArc(p,2,2,12,12,-52,284); g.DrawLine(p,8,1,8,7);break;
                    case "desk": g.DrawRectangle(p,1,6,14,3);g.DrawLine(p,3,9,3,15);g.DrawLine(p,13,9,13,15);g.DrawLine(p,4,3,10,3);g.DrawLine(p,12,4,14,1);break;
                    case "size": g.DrawLine(p,2,14,14,2);g.DrawLine(p,2,9,2,14);g.DrawLine(p,2,14,7,14);g.DrawLine(p,9,2,14,2);g.DrawLine(p,14,2,14,7);break;
                }
            }
            g.Restore(save);
        }
        private Color GestureColor(string glyph)
        {
            // Available gestures differ across actors. Their tint belongs to
            // the icon itself, not to its (variable) index in the focus order.
            switch (glyph)
            {
                case "cake": return Hex(0xBD8360);
                case "star": return Hex(0xCA9042);
                case "moon": return Hex(0x8D7BB1);
                case "pen": return mint;
                case "book": return Hex(0x748AB0);
                default: return rose;
            }
        }

        private static void Shine(Graphics g,Color color,int x,int y,int r)
        {
            using(Brush b=new SolidBrush(color))
                g.FillPolygon(b, new Point[]{new Point(x,y-r),new Point(x+1,y-1),new Point(x+r,y),
                    new Point(x+1,y+1),new Point(x,y+r),new Point(x-1,y+1),new Point(x-r,y),new Point(x-1,y-1)});
        }
        private static void Crystal(Graphics g)
        {
            Point top=new Point(0,-11), left=new Point(-9,-3),right=new Point(9,-3),basePt=new Point(0,11);
            Point near=new Point(-3,-2),far=new Point(4,-2);
            using (Pen p=new Pen(Hex(0x4C81AA),1.4f){LineJoin=LineJoin.Round})
            using (Brush light=new SolidBrush(Hex(0xB9F0FF)))
            using (Brush mid=new SolidBrush(Hex(0x86D6F6)))
            using (Brush dark=new SolidBrush(Hex(0x769ED6)))
            {
                g.FillPolygon(light,new[]{top,left,basePt,right});
                g.FillPolygon(mid,new[]{left,near,basePt});
                g.FillPolygon(dark,new[]{right,basePt,far});
                g.FillPolygon(Brushes.White,new[]{top,near,far});
                g.DrawPolygon(p,new[]{top,left,basePt,right});
                p.Width=0.75f;
                g.DrawLines(p,new[]{left,near,far,right});
                g.DrawLines(p,new[]{basePt,near,top,far,basePt});
            }
            Shine(g,Hex(0x74B3D1),10,-9,4);
        }
        private static void Tea(Graphics g)
        {
            Color tea=Hex(0xB6693A);
            using (Pen p=new Pen(tea,1.45f){StartCap=LineCap.Round,EndCap=LineCap.Round})
            using (GraphicsPath cup=new GraphicsPath())
            using (Brush china=new SolidBrush(Hex(0xFFDEA5)))
            using (Brush brew=new SolidBrush(Hex(0xDB8549)))
            {
                g.DrawEllipse(p,4,-2,7,7);
                cup.AddBezier(-10,-2,-10,11,6,11,6,-2);
                cup.CloseFigure();
                g.FillPath(china,cup);g.DrawPath(p,cup);
                g.FillEllipse(brew,-10,-4,16,4);
                g.DrawEllipse(p,-10,-4,16,4);
                g.DrawLine(p,-10,9,8,9);
                p.Color=Hex(0xD98C65);p.Width=1.2f;
                g.DrawBezier(p,-4,-6,0,-8,-7,-9,-4,-12);
                g.DrawBezier(p,1,-6,5,-8,-1,-9,2,-11);
            }
            Shine(g,Hex(0xDF9542),10,-7,4);
        }
        private static void Paw(Graphics g,Color color)
        {
            using (Brush b=new SolidBrush(color))
            {
                g.FillEllipse(b,-11,-5,5,7);g.FillEllipse(b,6,-5,5,7);
                g.FillEllipse(b,-6,-10,5,7);g.FillEllipse(b,1,-10,5,7);
                using (GraphicsPath pad=new GraphicsPath())
                {
                    pad.AddBezier(-7,5,-2,-4,2,-4,7,5);
                    pad.AddBezier(7,5,10,13,2,8,0,9);
                    pad.AddBezier(0,9,-3,8,-10,13,-7,5);
                    g.FillPath(b,pad);
                }
            }
            Shine(g,Hex(0xE79F40),10,-10,4);
        }
        private static void Ticket(Graphics g)
        {
            g.RotateTransform(13);
            using (GraphicsPath tag=Outline(new Rectangle(-8,-9,15,20),3))
            using (Pen p=new Pen(Hex(0xC07952),1.3f){LineJoin=LineJoin.Round,StartCap=LineCap.Round,EndCap=LineCap.Round})
            using (Brush paper=new SolidBrush(Hex(0xFFF0BA)))
            {
                g.FillPath(paper,tag);g.DrawPath(p,tag);
                g.DrawEllipse(p,-2,-7,3,3);
                p.Color=Hex(0xCC5659);p.Width=1.6f;
                g.DrawBezier(p,0,-6,-2,-11,-1,-14,4,-13);
                Shine(g,Hex(0xD87952),0,3,5);
                Shine(g,Hex(0xEAAB54),10,-6,4);
            }
        }
        private void DrawFeature(Graphics g,Rectangle r,bool game,string label,bool enabled,bool hover)
        {
            bool dragon=actor=="GPT", tea=actor=="Claude", kitten=actor=="Local";
            string hint = !game ? "抽一张" : tea ? "大小姐的茶会" : actor=="Gemini" ? "猫爪追星" : "白龙拾晶";
            Color baseTone= !game ? Hex(0xFFF0CF) : dragon ? Hex(0xD5ECFF) :
                tea ? Hex(0xFFDFD4) : kitten ? Hex(0xF6E2D0) : Hex(0xE6E0FF);
            Color accent= !game ? Hex(0x93502B) : dragon ? Hex(0x2F5987) :
                tea ? Hex(0x993F2D) : kitten ? Hex(0x825132) : Hex(0x63499F);
            if(!enabled){baseTone=Hex(0xF3EDE6);accent=muted;}
            using(GraphicsPath card=Outline(r,12))
            using(Brush bg=new LinearGradientBrush(r,baseTone,cream,30f))
            using(Pen linePen=new Pen(Color.FromArgb(hover?176:48,accent),hover?1.55f:1f))
            {
                g.FillPath(bg,card);
                if(hover)using(Brush shade=new SolidBrush(Color.FromArgb(18,accent))) g.FillPath(shade,card);
                g.DrawPath(linePen,card);
            }
            int cy=r.Y+r.Height/2;
            Dot(g,Color.FromArgb(222,Color.White),r.X+8,cy-16,32);
            GraphicsState saved=g.Save();
            g.TranslateTransform(r.X+24,cy);
            if(!game)Ticket(g);
            else if(dragon)Crystal(g);
            else if(tea)Tea(g);
            else Paw(g,kitten?Hex(0xD79061):Hex(0x9E84DD));
            g.Restore(saved);
            int left=r.X+46;
            TextAt(g,label,new Rectangle(left,cy-19,r.Right-left-6,21),bold,accent,false);
            TextAt(g,T(hint),new Rectangle(left,cy+1,r.Right-left-6,18),mini,accent,false);
        }
        protected override void OnPaintBackground(PaintEventArgs e) { e.Graphics.Clear(cream); }
        protected override void OnPaint(PaintEventArgs e) { DrawCard(e.Graphics); }
        private void DrawCard(Graphics g)
        {
            GraphicsState card = g.Save();
            g.ScaleTransform(factor,factor);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            g.Clear(cream);
            using (GraphicsPath frame = Outline(new Rectangle(1,1,Wide-3,cardHeight-3),18))
            using (Pen edge = new Pen(line, 1.5f)) g.DrawPath(edge, frame);
            Dot(g, Hex(0xFAE1D4), 16, 14, 50);
            if (avatar != null)
            {
                GraphicsState save = g.Save();
                using (GraphicsPath circle = new GraphicsPath())
                {
                    circle.AddEllipse(17,15,48,48);
                    g.SetClip(circle);
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.DrawImage(avatar, 17, 15, 48, 48);
                }
                g.Restore(save);
            }
            Dot(g,cream,51,48,15);
            Dot(g,online ? Hex(0x80BCA3) : Hex(0xCBAE9C),54,51,9);
            TextAt(g, caption, new Rectangle(77,15,118,24), title, ink,false);
            TextAt(g, status, new Rectangle(77,39,121,21), mini, muted,false);
            if (!compact)
            {
                Icon(g,"size",muted,23,305);
                TextAt(g,T("桌宠大小"),new Rectangle(47,301,110,24),normal,muted,false);
                Fill(g,Hex(0xF8F0E7),new Rectangle(16,330,276,30),10);
            }
            using (Pen p = new Pen(line))
            {
                if (!compact) g.DrawLine(p,21,255,287,255);
                g.DrawLine(p,21,cardHeight-48,287,cardHeight-48);
            }
            for (int i=0; i<cells.Count; i++) DrawTile(g,cells[i],i);
            g.Restore(card);
        }
        private void DrawTile(Graphics g, Tile item,int i)
        {
            bool enabled = item.Command.Enabled, hover = i == hot && enabled;
            bool on = item.Command.Checked;
            Rectangle r = item.Box;
            int cy = r.Top + r.Height/2;
            string type = item.Id;
            string label = T(item.Label);
            Color accent = type == "row" && on ? mint : rose;
            Color fg = !enabled ? Hex(0xB59F97) : type == "exit" || type == "hero" || type == "room" || hover || on ? accent : ink;
            if (type == "feature")
            {
                DrawFeature(g,r,item.Glyph=="game",label,enabled,hover);
                return;
            }
            if (type == "hero")
            {
                Fill(g,hover ? Hex(0xFBD3C8) : Hex(0xFBE3D9), r, 10);
                Dot(g,cream,28,cy-12,24);
                Icon(g,"desk",fg,32,cy-8);
                TextAt(g,label,new Rectangle(59,cy-13,120,26),bold,fg,false);
                Icon(g,"star",Hex(0xEFAA7D),220,cy-12);
                Dot(g,Hex(0xEFAA7D),241,cy+3,4);
                Icon(g,"play",fg,263,cy-8);
                return;
            }
            if (type == "percent")
            {
                if (on || hover) Fill(g,on ? rose : Hex(0xFBE0D4),r,10);
                TextAt(g,item.Label,r,mini,on ? Color.White : fg,true);
                return;
            }
            if (type == "small" || type == "room" || hover || (type == "row" && on))
                Fill(g,hover ? Hex(0xFCE0D7) : type=="row" && on ? Hex(0xE6F2E9) :
                    type=="room" ? Hex(0xF9EBE3) : Hex(0xFAF2E9),r,10);
            int x = r.X + (type == "small" && label.Length == 2 ? 16 : type == "room" ? 13 : 10);
            Color iconColor = !enabled ? fg : type=="small" ? GestureColor(item.Glyph)
                : type=="exit" || type=="room" || on ? accent : muted;
            Icon(g,item.Glyph,iconColor,x,cy-8);
            TextAt(g,label,new Rectangle(x+23,cy-12,r.Width-30,24),normal,fg,false);
            if (type=="toggle")
            {
                Fill(g,on ? Hex(0xDC8491) : Hex(0xE4DAD3),new Rectangle(r.Right-39,cy-9,31,18),9);
                Dot(g,Color.White,r.Right-(on ? 24 : 36),cy-6,12);
            }
        }
        private int Hit(Point at)
        {
            at=new Point((int)Math.Floor(at.X/factor),(int)Math.Floor(at.Y/factor));
            for(int i = 0; i < cells.Count; i++)
                if (cells[i].Box.Contains(at) && cells[i].Command.Enabled) return i;
            return -1;
        }
        private void Highlight(int index)
        {
            if (hot == index) return;
            hot = index;
            Cursor = hot < 0 ? Cursors.Default : Cursors.Hand;
            Invalidate();
        }
        protected override void OnMouseMove(MouseEventArgs e) { Highlight(Hit(e.Location)); }
        protected override void OnMouseLeave(EventArgs e) { Highlight(-1); }
        protected override void OnMouseDown(MouseEventArgs e) { if (e.Button == MouseButtons.Left) held = Hit(e.Location); }
        protected override void OnMouseUp(MouseEventArgs e)
        {
            int n = held;
            held = -1;
            if (e.Button == MouseButtons.Left && n != -1 && n == Hit(e.Location)) Activate(n);
        }
        private void Activate(int n)
        {
            ToolStripMenuItem action = cells[n].Command;
            if (Visible) Close(ToolStripDropDownCloseReason.ItemClicked);
            action.PerformClick();
        }
        protected override bool ProcessCmdKey(ref Message msg, Keys keyData)
        {
            if (keyData == Keys.Enter || keyData == Keys.Space) { if (hot >= 0) Activate(hot); return true; }
            if (keyData == Keys.Up || keyData == Keys.Left || keyData == Keys.Down || keyData == Keys.Right || keyData == Keys.Tab || keyData == (Keys.Shift | Keys.Tab))
            {
                int step = keyData == Keys.Up || keyData == Keys.Left || keyData == (Keys.Shift | Keys.Tab) ? -1 : 1;
                int n = hot < 0 && step < 0 ? 0 : hot;
                for(int k=0; k<cells.Count; k++)
                {
                    n = (n+step+cells.Count)%cells.Count;
                    if (cells[n].Command.Enabled) { Highlight(n); break; }
                }
                return true;
            }
            return base.ProcessCmdKey(ref msg,keyData);
        }
        internal void SaveCard()
        {
            using (Bitmap b = new Bitmap(Width,Height))
            using (Graphics g = Graphics.FromImage(b))
            {
                DrawCard(g);
                string filename = language == "zh" ? "menu-check.png" : "menu-check-"+language+".png";
                string path = Path.GetFullPath(Path.Combine(folder,"..","..","..","outputs",filename));
                b.Save(path,System.Drawing.Imaging.ImageFormat.Png);
            }
        }
        internal bool HasLabel(string key,string label)
        {
            return cells.Exists(delegate(Tile t) { return t.Command.Text == key && T(t.Label) == label; });
        }
        internal bool CheckCard()
        {
            using (Bitmap b = new Bitmap(Width, Height))
            using (Graphics g = Graphics.FromImage(b))
            {
                hot = 1;
                DrawCard(g);
                hot = -1;
                for(int i=0;i<cells.Count;i++){
                    Rectangle r=cells[i].Box;
                    Point c=new Point(Physical(r.X+r.Width/2),Physical(r.Y+r.Height/2));
                    if(!new Rectangle(0,0,Wide,cardHeight).Contains(r) || !ClientRectangle.Contains(c) ||
                       Hit(c)!=(cells[i].Command.Enabled ? i : -1))return false;
                    for (int j=0;j<i;j++) if (r.IntersectsWith(cells[j].Box)) return false;
                }
                return b.GetPixel(11,57).A == 255 && cells.Count > 1 && Hit(new Point(0,0)) == -1;
            }
        }
        internal void ClickTile(string name)
        {
            Tile entry = cells.Find(delegate(Tile t) { return t.Command.Text == name; });
            if (entry == null) throw new InvalidOperationException("missing command " + name);
            Point p = new Point(Physical(entry.Box.Left+8), Physical(entry.Box.Top+9));
            MouseEventArgs e = new MouseEventArgs(MouseButtons.Left,1,p.X,p.Y,0);
            OnMouseDown(e);
            OnMouseUp(e);
        }
        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                ResetCommands();
                normal.Dispose(); mini.Dispose(); title.Dispose(); bold.Dispose();
                if (avatar != null) { avatar.Dispose(); avatar = null; }
            }
            base.Dispose(disposing);
        }
    }
}
