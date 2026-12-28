using System;
using System.Drawing;
using System.Threading;
using System.Windows.Forms;

namespace DeskWriter
{
    // Photo windows have their own instance IDs. They never read studio jobs or change the deployment.
    internal sealed partial class Companion
    {
        private EventWaitHandle rescue, dismiss;
        private string portrait;
        internal void AllowRescue(EventWaitHandle request) { rescue=request; }
        internal void SetPortrait(string actor,EventWaitHandle request,EventWaitHandle stop)
        {
            if(actor!="Claude" && actor!="Gemini" && actor!="GPT")throw new ArgumentException("actor");
            portrait=actor;
            rescue=request;dismiss=stop;
            state=new Status{Actor=actor,Online=true,State="idle"};
            pollDue=long.MaxValue;
            Text="拍照 · "+actor;
            tray.Text=Text+" · 右键可退出";
            PlacePortrait();
        }
        private void PlacePortrait()
        {
            Rectangle r=Screen.FromPoint(Cursor.Position).WorkingArea;
            int center=portrait=="Claude"?25:portrait=="Gemini"?50:75;
            Location=Within(r,new Point(r.Left+r.Width*center/100-Width/2,r.Top+r.Height*56/100-Height/2),ClientSize);
        }
        private bool HandleAuxiliary(long now)
        {
            if(quitting)return false;
            if(portrait!=null)
            {
                // Keep a relaxed standing pose for photos. Right-click reactions remain available.
                napDue=long.MaxValue;
                if(dismiss!=null && dismiss.WaitOne(0)){BeginExit();return true;}
            }
            if(rescue==null||!rescue.WaitOne(0)||blocked)return false;
            if(menu.Visible)menu.Close();
            if(peek!=null){peek.Dispose();peek=null;}
            if(Capture)Capture=false;
            hidden=followPointer=captured=moving=false;
            StopPreview(); PauseMotion(false); zoomFeet=null; previousFrame=-1;
            if(portrait==null)SnapToCorner();else PlacePortrait();
            timer.Interval=15;
            tray.Text=portrait==null?StatusLabel():Text;
            if(pollDue!=0)Render();
            return false;
        }
        internal static int PhotoWindow(string path,string actor)
        {
            if(actor!="Claude" && actor!="Gemini" && actor!="GPT")return 2;
            string id=@"Local\WritersRoom.Photo.v1."+actor;
            bool first;
            using(EventWaitHandle summon=new EventWaitHandle(false,EventResetMode.AutoReset,id+".show"))
            using(EventWaitHandle end=new EventWaitHandle(false,EventResetMode.AutoReset,id+".close"))
            using(Mutex instance=new Mutex(true,id,out first))
            {
                if(!first){summon.Set();return 0;}
                try
                {
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    using(Companion form=new Companion(path))
                    {
                        form.SetPortrait(actor,summon,end);
                        Application.Run(form);
                    }
                    return 0;
                }
                finally{instance.ReleaseMutex();}
            }
        }
        internal static void EndPhotos()
        {
            foreach(string actor in new[]{"Claude","Gemini","GPT"})
            {
                try { using(var ev=EventWaitHandle.OpenExisting(@"Local\WritersRoom.Photo.v1."+actor+".close"))ev.Set(); }
                catch(WaitHandleCannotBeOpenedException){}
            }
        }
    }
}
