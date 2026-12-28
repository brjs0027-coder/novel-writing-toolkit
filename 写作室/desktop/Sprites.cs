using System;
using System.IO;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.ComponentModel;
using System.Runtime.InteropServices;

namespace DeskWriter
{
    internal sealed class Sprites : IDisposable
    {
        internal static readonly string[] Primary = { "idle", "write", "read", "pet", "rest", "cheer" };
        internal static readonly string[] Optional = { "snack", "drag", "summon" };
        internal static int Rate(string motion) { return motion == "summon" ? 24 : 12; }
        // Window layout and gesture distances stay in logical pixels. Render
        // at the source resolution and perform one final filter to the window.
        internal const int Width = 256, Height = 288, Scale = 2;
        internal const int SourceWidth = Width*Scale, SourceHeight = Height*Scale;
        private readonly string root;
        private readonly List<Bitmap> frames = new List<Bitmap>();
        private readonly List<string> files = new List<string>();
        private string current;
        // Match the browser's per-material white balance at decode time.
        // No source asset is overwritten; non-dragon frames never enter this pass.
        internal static void BalanceDragon(Bitmap source)
        {
            Rectangle area=new Rectangle(0,0,source.Width,source.Height);
            BitmapData bits=source.LockBits(area,ImageLockMode.ReadWrite,PixelFormat.Format32bppArgb);
            try
            {
                byte[] line=new byte[source.Width*4];
                for(int y=0;y<source.Height;y++)
                {
                    IntPtr row=IntPtr.Add(bits.Scan0,y*bits.Stride);
                    Marshal.Copy(row,line,0,line.Length);
                    for(int i=0;i<line.Length;i+=4)
                    {
                        int r=line[i+2],g=line[i+1],b=line[i];
                        if(line[i+3]==0 || g<45 || r<=g || b-g< -5)continue;
                        double amount=Math.Min(1,Math.Min(Math.Min((g-45)/50.0,(b-g+5)/8.0),
                            Math.Min((75-(Math.Max(r,b)-g))/20.0,(r-g)/9.0)));
                        if(amount<=0)continue;
                        double v=(3*r+3*g+2*b)/8.0+.12*(r-g);
                        double mid=Math.Min(1,Math.Max(0,(v-130)/82));
                        double light=Math.Min(1,Math.Max(0,(v-205)/46));
                        double ivory=Math.Min(255,v+21*mid-19*light);
                        line[i+2]=(byte)Math.Round(r+amount*(ivory-r));
                        line[i+1]=(byte)Math.Round(g+amount*(ivory-9+4*mid+4*light-g));
                        line[i]=(byte)Math.Round(b+amount*(ivory+12-6*mid-7*light-b));
                    }
                    Marshal.Copy(line,0,row,line.Length);
                }
            }
            finally{source.UnlockBits(bits);}
        }
        internal int Count { get { return frames.Count; } }
        internal int BrokenFrames { get; private set; }
        internal Sprites(string root) { this.root = root; }
        internal bool Available(string actor, string action)
        {
            return File.Exists(Path.Combine(root, Studio.Actor(actor), action, "000.png"));
        }
        internal static int MaxFrames(string action)
        {
            return action == "write" || action == "read" ? 50 : 36;
        }
        private void Load(string actor, string action)
        {
            string path = Path.Combine(root, Studio.Actor(actor), action);
            if (!Directory.Exists(path)) return;
            for (int i = 0; i < MaxFrames(action); i++)
            {
                string file = Path.Combine(path, i.ToString("D3") + ".png");
                if (!File.Exists(file)) continue;
                files.Add(file);
                frames.Add(null);
            }
        }
        internal void Select(string actor, string action, bool fallback)
        {
            string name = actor + "/" + action;
            if (current == name) return;
            Dispose();
            current = name;
            Load(actor, action);
            if (fallback && Count == 0 && (action == "drag" || action == "snack" || action == "cheer"))
                Load(actor, "pet");
            if (fallback && Count == 0 && action != "idle") Load(actor, "idle");
        }
        // Decode only the two neighboring frames on the first tick. Decoding an
        // entire four second clip here would stall the drag and menu handlers.
        internal Bitmap this[int index]
        {
            get
            {
                if (Count == 0) return null;
                int key = index % Count;
                if (frames[key] != null) return frames[key];
                try
                {
                    using (MemoryStream bytes = new MemoryStream(File.ReadAllBytes(files[key]),false))
                    using (Bitmap source = new Bitmap(bytes))
                    {
                        if (source.Width != SourceWidth || source.Height != SourceHeight ||
                            !Image.IsAlphaPixelFormat(source.PixelFormat))
                            throw new InvalidDataException();
                        if(current.StartsWith("GPT/",StringComparison.Ordinal))BalanceDragon(source);
                        return frames[key] = source.Clone(new Rectangle(0,0,SourceWidth,SourceHeight),PixelFormat.Format32bppPArgb);
                    }
                }
                catch (Exception)
                {
                    BrokenFrames++;
                    return frames[key] = key > 0 && frames[key-1] != null ?
                        new Bitmap(frames[key-1]) : new Bitmap(SourceWidth,SourceHeight);
                }
            }
        }
        public void Dispose()
        {
            current = null;
            foreach (Bitmap frame in frames) if (frame != null) frame.Dispose();
            frames.Clear();
            files.Clear();
        }
    }

    // Negative height -> top-down 32-bit DIB. Alpha stays premultiplied all
    // the way from GDI+ into UpdateLayeredWindow, avoiding a matte around hair.
    internal sealed partial class Surface : IDisposable
    {
        [StructLayout(LayoutKind.Sequential)]
        private struct BitmapInfo
        {
            internal uint Size;
            internal int Width, Height;
            internal ushort Planes, BitCount;
            internal uint Compression, ImageSize;
            internal int XResolution, YResolution;
            internal uint ColorsUsed, ColorsImportant;
        }
        [StructLayout(LayoutKind.Sequential, Pack = 1)]
        private struct Blend
        {
            internal byte Operation, Flags, Opacity, Alpha;
        }
        [DllImport("gdi32.dll", SetLastError = true)] private static extern IntPtr CreateCompatibleDC(IntPtr dc);
        [DllImport("gdi32.dll", SetLastError = true)] private static extern bool DeleteDC(IntPtr dc);
        [DllImport("gdi32.dll", SetLastError = true)] private static extern IntPtr CreateDIBSection(IntPtr dc,
            ref BitmapInfo info, uint usage, out IntPtr data, IntPtr section, uint offset);
        [DllImport("gdi32.dll", SetLastError = true)] private static extern IntPtr SelectObject(IntPtr dc, IntPtr bitmap);
        [DllImport("gdi32.dll", SetLastError = true)] private static extern bool DeleteObject(IntPtr handle);
        [DllImport("user32.dll", SetLastError = true)] private static extern bool UpdateLayeredWindow(IntPtr hwnd,
            IntPtr desktop, ref Point destination, ref Size size, IntPtr source, ref Point origin,
            int key, ref Blend blend, int flags);

        private IntPtr dc, dib, previous;
        private Bitmap buffer;
        private readonly Size size;
        internal Surface(Size size)
        {
            this.size = size;
            try
            {
                BitmapInfo info = new BitmapInfo { Size = (uint)Marshal.SizeOf(typeof(BitmapInfo)),
                    Width = size.Width, Height = -size.Height, Planes = 1, BitCount = 32 };
                dc = CreateCompatibleDC(IntPtr.Zero);
                if (dc == IntPtr.Zero) throw new Win32Exception();
                IntPtr data;
                dib = CreateDIBSection(dc, ref info, 0, out data, IntPtr.Zero, 0);
                if (dib == IntPtr.Zero || data == IntPtr.Zero) throw new Win32Exception();
                previous = SelectObject(dc, dib);
                if (previous == IntPtr.Zero || previous == new IntPtr(-1)) throw new Win32Exception();
                buffer = new Bitmap(size.Width, size.Height, size.Width * 4, PixelFormat.Format32bppPArgb, data);
            }
            catch { Dispose(); throw; }
        }
        internal void Paint(Bitmap frame, float angle = 0, float lift = 0)
        {
            using (Graphics g = Graphics.FromImage(buffer))
            {
                g.CompositingMode = CompositingMode.SourceCopy;
                g.Clear(Color.Transparent);
                if (frame == null) return;
                bool transformed = Math.Abs(angle) > .04f || Math.Abs(lift) > .05f;
                if (transformed)
                {
                    float pivot = size.Height * .24f;
                    g.TranslateTransform(size.Width/2f, pivot+lift*size.Height/Sprites.Height);
                    g.RotateTransform(angle);
                    g.TranslateTransform(-size.Width/2f, -pivot);
                }
                if (!transformed && size == frame.Size) g.DrawImageUnscaled(frame, 0, 0);
                else
                {
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.PixelOffsetMode = PixelOffsetMode.Half;
                    using (ImageAttributes edges = new ImageAttributes())
                    {
                        edges.SetWrapMode(WrapMode.TileFlipXY);
                        g.DrawImage(frame, new Rectangle(Point.Empty,size),0,0,frame.Width,frame.Height,GraphicsUnit.Pixel,edges);
                    }
                }
            }
        }
        internal bool HasAlphaSilhouette()
        {
            bool clear = false, solid = false;
            for (int y = 0; y < size.Height; y += 8)
                for (int x = 0; x < size.Width; x += 8)
                {
                    int a = buffer.GetPixel(x, y).A;
                    if (a < 10) clear = true;
                    if (a > 185) solid = true;
                    if (clear && solid) return true;
                }
            return false;
        }
        internal void Present(IntPtr window, Point location, byte opacity = 255)
        {
            Point origin = Point.Empty;
            Size actual = size;
            Blend blend = new Blend { Opacity = opacity, Alpha = 1 };
            if (!UpdateLayeredWindow(window, IntPtr.Zero, ref location, ref actual, dc,
                ref origin, 0, ref blend, 2)) throw new Win32Exception();
        }
        public void Dispose()
        {
            if (buffer != null) { buffer.Dispose(); buffer = null; }
            if (previous != IntPtr.Zero && previous != new IntPtr(-1)) SelectObject(dc, previous);
            if (dib != IntPtr.Zero) { DeleteObject(dib); dib = IntPtr.Zero; }
            if (dc != IntPtr.Zero) { DeleteDC(dc); dc = IntPtr.Zero; }
            previous = IntPtr.Zero;
        }
    }
}
