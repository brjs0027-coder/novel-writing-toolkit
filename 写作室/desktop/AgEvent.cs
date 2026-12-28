using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using System.Web.Script.Serialization;

namespace DeskWriter
{
    // A short-lived, non-interactive callback. Never start the pet UI, open
    // a transcript, call a model, change a permission or append a log.
    internal static class AgEvent
    {
        const int MaxInput = 2 * 1024 * 1024;
        static readonly Encoding Utf8 = new UTF8Encoding(false, true);

        internal static void Run(string[] args)
        {
            try
            {
                if (args.Length == 2 && args[0] == "--agy-event" &&
                    Path.IsPathRooted(args[1]) && !args[1].StartsWith(@"\\"))
                    Observe(Path.GetFullPath(args[1]));
            }
            catch (Exception) { /* fail open, including malformed or busy inputs */ }
            try
            {
                using (Stream output = Console.OpenStandardOutput())
                {
                    byte[] empty = { 123, 125, 10 };
                    output.Write(empty, 0, empty.Length);
                }
            }
            catch (Exception) { }
        }

        static Dictionary<string, object> Json(string raw)
        {
            var js = new JavaScriptSerializer { MaxJsonLength = MaxInput, RecursionLimit = 16 };
            return js.DeserializeObject(raw) as Dictionary<string, object>;
        }

        static string Field(Dictionary<string, object> doc, string key)
        {
            object value;
            return doc != null && doc.TryGetValue(key, out value) ? value as string ?? "" : "";
        }

        static Dictionary<string, object> ReadFile(string path, int limit)
        {
            if ((File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0) return null;
            using (var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read | FileShare.Delete))
            {
                if (file.Length > limit) return null;
                using (var sr = new StreamReader(file, Utf8))
                    return Json(sr.ReadToEnd());
            }
        }

        static Dictionary<string, object> Input()
        {
            using (var source = Console.OpenStandardInput())
            using (var buffer = new MemoryStream())
            {
                var block = new byte[8192];
                int count;
                while ((count = source.Read(block, 0, block.Length)) != 0)
                {
                    if (buffer.Length + count > MaxInput) return null;
                    buffer.Write(block, 0, count);
                }
                return Json(Utf8.GetString(buffer.GetBuffer(), 0, (int)buffer.Length));
            }
        }

        static string Classify(string prompt)
        {
            // Only inspect a brief prefix of the current instruction in memory.
            // The first task verb wins if the request contains several stages.
            string text = prompt.Substring(0, Math.Min(512, prompt.Length));
            string[] review = { "批改", "批注", "校对", "检查", "审阅", "审读", "审查", "审稿",
                "查错", "纠错", "阅读", "复盘", "分析", "评估", "点评", "看看", "对比", "review",
                "proofread", "check", "critique", "audit", "inspect", "analy", "read " };
            string[] writing = { "续写", "改写", "写一", "写作", "撰写", "创作", "修改", "润色",
                "翻译", "扩写", "重写", "write", "draft", "revise", "translate", "rewrite", "edit " };
            return First(text, review) < First(text, writing) ? "read" : "write";
        }

        static int First(string text, string[] terms)
        {
            int at = Int32.MaxValue;
            foreach (string term in terms)
            {
                int i = text.IndexOf(term, StringComparison.OrdinalIgnoreCase);
                if (i >= 0 && i < at) at = i;
            }
            return at;
        }


        static void Observe(string data)
        {
            string state = Path.Combine(data, "agy-event.json");
            string host = Path.Combine(data, "host.json");
            if (!File.Exists(state) || Field(ReadFile(host, 8192), "host") != "antigravity") return;
            var payload = Input();
            if (payload == null) return;
            string root = Field(payload, "rootConversationId");
            if (root.Length != 0 && root != Field(payload, "conversationId")) return;
            var previous = ReadFile(state, 128);
            if (previous == null || previous.Count != 2 || !previous.ContainsKey("until")) return;
            string prev = Field(previous, "action");
            if (prev != "write" && prev != "read" && prev != "done") return;
            long now = (DateTime.UtcNow.Ticks - 621355968000000000L) / TimeSpan.TicksPerSecond;
            long until;
            string action;
            switch (Field(payload, "hookEventName"))
            {
                case "PreInvocation":
                    action = Classify(Field(payload, "lastUserInput"));
                    until = now + 180;
                    break;
                case "Stop":
                    if (prev == "done" || !Object.Equals(payload["fullyIdle"], true)) return;
                    string reason = Field(payload, "terminationReason");
                    bool success = (reason == "NO_TOOL_CALL" || reason == "TERMINAL_STEP_TYPE" ||
                                    reason == "INJECTED_RESPONSE") && Field(payload, "error") == "";
                    action = "done";
                    until = success ? now + 5 : 0;
                    break;
                default:
                    return;
            }
            var value = new JavaScriptSerializer().Serialize(new { action = action, until = until });
            string tmp = Path.Combine(data, ".ag-" + Guid.NewGuid().ToString("N") + ".tmp");
            try
            {
                using (var stream = new FileStream(tmp, FileMode.CreateNew, FileAccess.Write))
                using (var writer = new StreamWriter(stream, Utf8)) writer.Write(value);
                // Replace only. If the user disconnected while this callback was
                // in flight, the missing opt-in file must never be recreated.
                if (Field(ReadFile(host, 8192), "host") == "antigravity")
                    File.Replace(tmp, state, null);
            }
            finally { File.Delete(tmp); }
        }
    }
}

