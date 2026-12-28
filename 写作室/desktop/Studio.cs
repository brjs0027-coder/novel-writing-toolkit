using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Text;
using System.Text.RegularExpressions;
using System.Web.Script.Serialization;

namespace DeskWriter
{
    internal sealed class Status
    {
        internal string Actor = "Local", State = "idle", Stage = "";
        private string language = "zh";
        internal string Language
        {
            get { return language; }
            set { language = value == "en" || value == "ja" ? value : "zh"; }
        }
        internal int JobId;
        internal bool Online, Disabled;
        internal bool Busy { get { return State == "running" || State == "pausing"; } }
        internal string Motion
        {
            get
            {
                if (!Online || !Busy) return "idle";
                return Stage == "draft" || Stage == "line" || Stage == "polish" || Stage == "translate" ? "write" : "read";
            }
        }
        internal bool Celebrate(Status last)
        {
            return Online && last.Online && Actor == last.Actor && State == "done" &&
                JobId > 0 && (JobId > last.JobId || (JobId == last.JobId && last.State != "done"));
        }
    }

    // Polling never opens a manuscript. The legacy path is only used on old servers.
    internal sealed class Studio
    {
        internal const int Port = 18746;
        private readonly string site;
        private string key;
        private bool legacy;
        private readonly JavaScriptSerializer json = new JavaScriptSerializer {
            MaxJsonLength = 4 * 1024 * 1024, RecursionLimit = 14
        };
        internal Studio(int port) { site = "http://127.0.0.1:" + port; }

        private object Fetch(string op, string value)
        {
            HttpWebRequest r = (HttpWebRequest)WebRequest.Create(site + "/api/" + op);
            r.Proxy = null;
            r.AllowAutoRedirect = false;
            r.KeepAlive = false;
            r.Timeout = 2200;
            r.ReadWriteTimeout = 2200;
            r.Method = "POST";
            r.ContentType = "application/json";
            r.Headers["Origin"] = site;
            if (op != "connect") r.Headers["X-Key"] = key;
            byte[] bytes = Encoding.UTF8.GetBytes(value);
            r.ContentLength = bytes.Length;
            if (bytes.Length != 0)
                using (Stream s = r.GetRequestStream()) s.Write(bytes, 0, bytes.Length);
            using (HttpWebResponse result = (HttpWebResponse)r.GetResponse())
            {
                int limit = op == "home" ? 4 * 1024 * 1024 : 8192;
                if (result.StatusCode != HttpStatusCode.OK ||
                    !result.ContentType.StartsWith("application/json", StringComparison.OrdinalIgnoreCase) ||
                    result.ContentLength < 1 || result.ContentLength > limit)
                    throw new InvalidDataException();
                using (StreamReader sr = new StreamReader(result.GetResponseStream(), Encoding.UTF8))
                    return json.DeserializeObject(sr.ReadToEnd());
            }
        }
        private static Dictionary<string, object> Map(object value) { return (Dictionary<string, object>)value; }
        private static string Get(Dictionary<string, object> row, string name)
        {
            object value;
            return row.TryGetValue(name, out value) ? Convert.ToString(value) : "";
        }
        internal static string Actor(string choice)
        {
            if (choice == "GPT" || choice == "Claude" || choice == "Gemini") return choice;
            return "Local";
        }
        internal static string LegacyActor(string host, string model)
        {
            if (host == "codex" || host == "openai") return "GPT";
            if (host == "claude") return "Claude";
            if (host == "gemini") return "Gemini";
            if (host != "ollama" && host != "antigravity") return "Local";
            string name = model.Substring(model.LastIndexOf('/') + 1).Split(':')[0].ToLowerInvariant();
            if (Regex.IsMatch(name, @"^(?:openai[-_.])?(?:gpt|chatgpt|codex)(?=$|[-_.0-9])")) return "GPT";
            if (Regex.IsMatch(name, @"^(?:anthropic[-_.])?claude(?=$|[-_.0-9])")) return "Claude";
            if (Regex.IsMatch(name, @"^(?:google[-_.])?gemini(?=$|[-_.0-9])")) return "Gemini";
            return host == "antigravity" ? "Gemini" : "Local";
        }
        private static Status ReadState(string actor, Dictionary<string, object> row)
        {
            return new Status { Online = true, Actor = Actor(actor), Stage = Get(row, "stage"),
                Language = Get(row, "language"),
                Disabled = String.Equals(Get(row, "disabled"), "true", StringComparison.OrdinalIgnoreCase),
                State = Get(row, "state"), JobId = Convert.ToInt32(row["id"]) };
        }
        private Status LegacyStatus()
        {
            Dictionary<string, object> home = Map(Fetch("home", "{}"));
            if (!Convert.ToBoolean(home["local"])) throw new InvalidDataException();
            Dictionary<string, object> host = Map(home["host"]);
            string actor = LegacyActor(Get(host, "host"), Get(host, "model"));
            int candidate = 0;
            foreach (object entry in (object[])home["books"])
            {
                Dictionary<string, object> item = Map(entry);
                string state = Get(item, "job");
                if (state == "running" || state == "pausing")
                {
                    candidate = Convert.ToInt32(item["id"]);
                    break;
                }
                if (candidate == 0 && state.Length != 0) candidate = Convert.ToInt32(item["id"]);
            }
            if (candidate > 0)
            {
                object[] pulse = (object[])Fetch("pulse", "{\"b\":" + candidate + "}");
                object[] jobs = (object[])pulse[1];
                if (jobs.Length > 0) return ReadState(actor, Map(jobs[0]));
            }
            return new Status { Actor = actor, Online = true };
        }
        internal Status Poll()
        {
            try
            {
                if (String.IsNullOrEmpty(key))
                {
                    // /connect returns before reading a body. Send zero bytes to avoid
                    // a TCP reset if the HTTP/1.0 server closes with unread data.
                    key = Get(Map(Fetch("connect", "")), "key");
                    if (!Regex.IsMatch(key, @"^[a-zA-Z0-9_-]{20,128}$")) throw new InvalidDataException();
                }
                if (!legacy)
                {
                    try
                    {
                        Dictionary<string, object> pet = Map(Fetch("pet", "{}"));
                        return ReadState(Get(pet, "actor"), pet);
                    }
                    catch (WebException ex)
                    {
                        using (HttpWebResponse error = ex.Response as HttpWebResponse)
                        {
                            if (error == null || error.StatusCode != HttpStatusCode.BadRequest) throw;
                            legacy = true;
                        }
                    }
                }
                return LegacyStatus();
            }
            catch (WebException ex)
            {
                // The next timer tick retries with a fresh session.
                if (ex.Response != null) ex.Response.Close();
            }
            catch (Exception) { /* Keep an unavailable local service out of the UI thread. */ }
            // A new process gets a fresh loopback key, so never cache failures.
            key = null;
            legacy = false;
            return new Status();
        }
    }
}
